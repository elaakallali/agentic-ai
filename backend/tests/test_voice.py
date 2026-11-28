import asyncio
import io
import shutil
import sys
import wave
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.main import app
from app.api.routes import voice

client = TestClient(app)
real_audio_check = voice.contains_audible_audio
clear_model_cache = voice.get_local_model.cache_clear
WAV = b'RIFF' + b'\x00'*4 + b'WAVE' + b'\x00'*200


@pytest.fixture(autouse=True)
def local_configuration(monkeypatch):
    async def audible(_): return True
    monkeypatch.setattr(voice, 'contains_audible_audio', audible)
    monkeypatch.setattr(voice, 'audio_for_model', lambda content: io.BytesIO(content))
    monkeypatch.setattr(voice, 'inference_lock', asyncio.Lock())
    clear_model_cache()
    yield
    clear_model_cache()


def segment(text='real words', **kwargs):
    return SimpleNamespace(text=text, no_speech_prob=kwargs.get('no_speech_prob', .01),
                           avg_logprob=kwargs.get('avg_logprob', -.2),
                           compression_ratio=kwargs.get('compression_ratio', 1.1))


def fake_model(monkeypatch, segments=None):
    calls = []
    class Model:
        def transcribe(self, audio, **kwargs):
            calls.append((audio.read(), kwargs))
            return iter(segments if segments is not None else [segment()]), SimpleNamespace(language='ar')
    monkeypatch.setattr(voice, 'get_local_model', lambda: Model())
    return calls


def post_audio(language='auto', data=WAV, mime='audio/wav', preview=False):
    return client.post('/api/v1/voice/transcribe', files={'audio': ('test.wav', io.BytesIO(data), mime)},
                       data={'language': language, 'preview': str(preview).lower()})


def test_local_transcription_preserves_text_and_mixed_language_detection(monkeypatch):
    calls = fake_model(monkeypatch, [segment('نحب terrain à Sousse de 3000 m²')])
    response = post_audio()
    assert response.status_code == 200
    assert response.json() == {'text': 'نحب terrain à Sousse de 3000 m²', 'model': 'whisper-base-local', 'language': 'ar'}
    audio, options = calls[0]
    assert audio == WAV
    assert options['language'] is None
    assert options['task'] == 'transcribe'
    assert options['vad_filter'] is True
    assert options['condition_on_previous_text'] is False
    assert 'initial_prompt' not in options


@pytest.mark.parametrize('language', ['ar', 'en', 'fr'])
def test_language_hint_preserved(monkeypatch, language):
    calls = fake_model(monkeypatch)
    assert post_audio(language).status_code == 200
    assert calls[0][1]['language'] == language


@pytest.mark.parametrize('metadata', [{'no_speech_prob': .98}, {'avg_logprob': -1.4}, {'compression_ratio': 3.1}])
def test_uncertain_segments_not_returned(monkeypatch, metadata):
    fake_model(monkeypatch, [segment('invented', **metadata)])
    assert post_audio().json()['detail']['code'] == 'no_speech'


def test_only_reliable_segments_are_returned(monkeypatch):
    fake_model(monkeypatch, [segment('real words'), segment('invented', avg_logprob=-2)])
    assert post_audio().json()['text'] == 'real words'


def test_empty_audio_is_rejected():
    assert post_audio(data=b'').status_code == 400


def test_mismatched_audio_header_is_rejected():
    assert post_audio(data=b'x'*256).status_code == 415


def test_upload_limit_is_enforced(monkeypatch):
    monkeypatch.setattr(voice, 'MAX_AUDIO_BYTES', 100)
    assert post_audio().status_code == 413


def test_invalid_language_is_rejected():
    assert post_audio('ar-TN').status_code == 422


def test_engine_failure_is_sanitized(monkeypatch):
    def broken(*args): raise RuntimeError('internal model path and private data')
    monkeypatch.setattr(voice, 'transcribe_local', broken)
    response = post_audio()
    assert response.status_code == 503
    assert response.json()['detail']['code'] == 'voice_local_failed'
    assert 'private' not in response.text
    assert not voice.inference_lock.locked()


def test_missing_model_never_falls_back_to_a_download(monkeypatch, tmp_path):
    monkeypatch.setattr(voice.settings, 'whisper_model_path', str(tmp_path))
    def forbidden(*args, **kwargs): pytest.fail('must not load or download absent model')
    monkeypatch.setattr(voice, 'WhisperModel', forbidden)
    assert post_audio().json()['detail']['code'] == 'voice_model_missing'


def test_loader_uses_local_files_and_caches_one_cpu_model(monkeypatch, tmp_path):
    for name in ['model.bin', 'config.json', 'tokenizer.json']: (tmp_path/name).touch()
    monkeypatch.setattr(voice.settings, 'whisper_model_path', str(tmp_path))
    calls = []
    def load(path, **kwargs): calls.append((path, kwargs)); return object()
    monkeypatch.setattr(voice, 'WhisperModel', load)
    assert voice.get_local_model() is voice.get_local_model()
    assert len(calls) == 1
    assert calls[0] == (str(tmp_path), dict(device='cpu', compute_type='int8', cpu_threads=4, num_workers=1, local_files_only=True))


def test_busy_model_skips_preview_without_inference(monkeypatch):
    class Busy:
        def locked(self): return True
    monkeypatch.setattr(voice, 'inference_lock', Busy())
    def forbidden(*args): pytest.fail('busy preview must not run')
    monkeypatch.setattr(voice, 'transcribe_local', forbidden)
    response = post_audio(preview=True)
    assert response.status_code == 429
    assert response.json()['detail']['code'] == 'voice_busy'


def test_actual_silence_is_rejected_before_model(monkeypatch):
    if not voice.find_ffmpeg(): pytest.skip('FFmpeg required for decoding')
    monkeypatch.setattr(voice, 'contains_audible_audio', real_audio_check)
    calls = fake_model(monkeypatch)
    audio = io.BytesIO()
    with wave.open(audio, 'wb') as wav:
        wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(16000)
        wav.writeframes(b'\x00' * 16000 * 2 * 5)
    assert post_audio(data=audio.getvalue()).json()['detail']['code'] == 'no_speech'
    assert not calls


def test_ffmpeg_is_found_in_winget_when_path_is_stale(monkeypatch, tmp_path):
    executable = tmp_path / 'Microsoft' / 'WinGet' / 'Links' / 'ffmpeg.exe'
    executable.parent.mkdir(parents=True)
    executable.touch()
    monkeypatch.setattr(voice.shutil, 'which', lambda _: None)
    monkeypatch.setenv('LOCALAPPDATA', str(tmp_path))
    assert voice.find_ffmpeg() == str(executable)


def test_local_frontend_origins_allowed():
    for origin in ['http://localhost:5173', 'http://127.0.0.1:5173']:
        response = client.options('/api/v1/voice/transcribe', headers={'Origin': origin, 'Access-Control-Request-Method': 'POST'})
        assert response.headers['access-control-allow-origin'] == origin


def test_inference_is_serialized_while_health_stays_responsive(monkeypatch):
    import threading
    import time
    import httpx
    started = threading.Event()
    stats = {'active': 0, 'peak': 0, 'calls': 0}
    def slow_transcribe(*args):
        stats['active'] += 1
        stats['peak'] = max(stats['peak'], stats['active'])
        stats['calls'] += 1
        started.set()
        time.sleep(.15)
        stats['active'] -= 1
        return voice.TranscriptionResponse(text='real words', model='whisper-large-v3-turbo-local', language='en')
    monkeypatch.setattr(voice, 'transcribe_local', slow_transcribe)
    async def scenario():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url='http://test') as api:
            async def post(preview=False):
                return await api.post('/api/v1/voice/transcribe', files={'audio': ('test.wav', WAV, 'audio/wav')}, data={'preview': str(preview).lower()})
            first = asyncio.create_task(post())
            for _ in range(100):
                if started.is_set(): break
                await asyncio.sleep(.005)
            assert started.is_set()
            assert (await api.get('/api/v1/health')).status_code == 200
            assert (await post(preview=True)).status_code == 429
            second = asyncio.create_task(post())
            assert all(response.status_code == 200 for response in await asyncio.gather(first, second))
    asyncio.run(scenario())
    assert stats['peak'] == 1
    assert stats['calls'] == 2
