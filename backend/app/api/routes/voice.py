"""Audio transcription only. This endpoint never submits a chat message."""
import asyncio
import array
import shutil
import subprocess
import sys
import os
from functools import lru_cache
from pathlib import Path

from faster_whisper import WhisperModel
import numpy as np
from starlette.concurrency import run_in_threadpool
from typing import Literal

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

from app.core.config import settings

router = APIRouter()
MAX_AUDIO_BYTES = 8 * 1024 * 1024
inference_lock = asyncio.Lock()
MIME_EXTENSIONS = {
    "audio/webm": "webm", "video/webm": "webm", "audio/ogg": "ogg",
    "audio/mp4": "mp4", "video/mp4": "mp4", "audio/x-m4a": "m4a",
    "audio/wav": "wav", "audio/x-wav": "wav", "audio/mpeg": "mp3", "audio/flac": "flac",
}


class TranscriptionResponse(BaseModel):
    text: str
    model: str
    language: str | None = None


def fail(status: int, code: str) -> HTTPException:
    # Internal paths and engine errors must never be returned to the browser.
    return HTTPException(status_code=status, detail={"code": code})


def matches_container(data: bytes, extension: str) -> bool:
    if extension == "webm": return data.startswith(b"\x1a\x45\xdf\xa3")
    if extension == "ogg": return data.startswith(b"OggS")
    if extension == "wav": return data.startswith(b"RIFF") and data[8:12] == b"WAVE"
    if extension in {"mp4", "m4a"}: return data[4:8] == b"ftyp"
    if extension == "flac": return data.startswith(b"fLaC")
    if extension == "mp3": return data.startswith(b"ID3") or (len(data) > 1 and data[0] == 255 and data[1] & 224 == 224)
    return False


async def contains_audible_audio(content: bytes) -> bool:
    """Decode locally to reject silence. Energy does not prove speech is present."""
    decoder = find_ffmpeg()
    if not decoder: raise fail(503, "voice_decoder_missing")
    try:
        result = await run_in_threadpool(_decode_pcm, decoder, content)
    except subprocess.TimeoutExpired:
        raise asyncio.TimeoutError from None
    if result.returncode or len(result.stdout) < 2: raise fail(400, "audio_rejected")
    pcm = result.stdout
    samples = array.array("h", pcm[:len(pcm)//2*2])
    if sys.byteorder != "little": samples.byteswap()
    audible = 0
    for offset in range(0, len(samples), 320):
        frame = samples[offset:offset+320]
        if len(frame) < 320: continue
        mean_square = sum(value * value for value in frame) / len(frame)
        if mean_square > (0.008 * 32768) ** 2:
            audible += 1
            if audible >= 13: return True
    return False


def _decode_pcm(decoder: str, content: bytes) -> subprocess.CompletedProcess[bytes]:
    """Run FFmpeg outside the event loop; Windows selector loops cannot spawn subprocesses."""
    return subprocess.run(
        [decoder, "-hide_banner", "-loglevel", "error", "-i", "pipe:0",
         "-t", "61", "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "pipe:1"],
        input=content, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        timeout=15, check=False,
        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
    )


def find_ffmpeg() -> str | None:
    """Find FFmpeg from PATH or a standard WinGet installation on Windows."""
    decoder = shutil.which("ffmpeg")
    if decoder or sys.platform != "win32":
        return decoder
    local_app_data = os.environ.get("LOCALAPPDATA")
    if not local_app_data:
        return None
    winget = Path(local_app_data) / "Microsoft" / "WinGet"
    link = winget / "Links" / "ffmpeg.exe"
    if link.is_file():
        return str(link)
    packages = winget / "Packages"
    if packages.is_dir():
        for candidate in packages.glob("Gyan.FFmpeg.Essentials_*/*/bin/ffmpeg.exe"):
            if candidate.is_file():
                return str(candidate)
    return None


def local_model_path() -> Path:
    path = Path(settings.whisper_model_path)
    return path if path.is_absolute() else Path(__file__).resolve().parents[3] / path


@lru_cache(maxsize=1)
def get_local_model():
    path = local_model_path()
    if not all((path / name).is_file() for name in ("model.bin", "config.json", "tokenizer.json")):
        raise fail(503, "voice_model_missing")
    # A directory path plus local_files_only prevents runtime downloads or API calls.
    return WhisperModel(str(path), device="cpu", compute_type="int8", cpu_threads=4,
                        num_workers=1, local_files_only=True)


def audio_for_model(content: bytes) -> np.ndarray:
    """Decode with FFmpeg and bypass PyAV version-specific file decoding."""
    decoder = find_ffmpeg()
    if not decoder:
        raise fail(503, "voice_decoder_missing")
    try:
        result = _decode_pcm(decoder, content)
    except subprocess.TimeoutExpired:
        raise fail(400, "audio_rejected") from None
    if result.returncode or len(result.stdout) < 2:
        raise fail(400, "audio_rejected")
    return np.frombuffer(result.stdout, dtype="<i2").astype(np.float32) / 32768.0


def transcribe_local(content: bytes, language: str) -> TranscriptionResponse:
    model = get_local_model()
    segments, info = model.transcribe(
        audio_for_model(content), language=None if language == "auto" else language,
        task="transcribe", beam_size=5, temperature=0.0,
        condition_on_previous_text=False, vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 500},
    )
    reliable = []
    for segment in segments:
        if segment.no_speech_prob > 0.8 or segment.avg_logprob < -1.0 or segment.compression_ratio > 2.4:
            continue
        if segment.text.strip(): reliable.append(segment.text.strip())
    text = " ".join(reliable)
    if not text: raise fail(422, "no_speech")
    return TranscriptionResponse(text=text, model=f"{local_model_path().name}-local", language=info.language)


@router.post("/transcribe", response_model=TranscriptionResponse)
async def transcribe(
    audio: UploadFile = File(...),
    language: Literal["auto", "ar", "fr", "en"] = Form("auto"),
    preview: bool = Form(False),
) -> TranscriptionResponse:
    try:
        content_type = (audio.content_type or "").split(";", 1)[0].strip().lower()
        extension = MIME_EXTENSIONS.get(content_type)
        if not extension: raise fail(415, "audio_format_unsupported")
        content = bytearray()
        while chunk := await audio.read(65536):
            content.extend(chunk)
            if len(content) > MAX_AUDIO_BYTES: raise fail(413, "audio_too_large")
        if len(content) < 128: raise fail(400, "audio_empty")
        if not matches_container(content, extension): raise fail(415, "audio_format_unsupported")
        try:
            audible = await contains_audible_audio(bytes(content))
        except asyncio.TimeoutError:
            raise fail(400, "audio_rejected") from None
        if not audible: raise fail(422, "no_speech")
        # Skip previews under load. Final recordings wait for the current inference;
        # model execution stays off the ASGI event loop and only one runs at a time.
        if preview and inference_lock.locked(): raise fail(429, "voice_busy")
        try:
            await asyncio.wait_for(inference_lock.acquire(), timeout=120)
        except asyncio.TimeoutError:
            raise fail(429, "voice_busy") from None
        try:
            return await run_in_threadpool(transcribe_local, bytes(content), language)
        except HTTPException:
            raise
        except Exception:
            raise fail(503, "voice_local_failed") from None
        finally:
            inference_lock.release()
    finally:
        await audio.close()
