"""One-time online download. The API itself only loads local files."""
import hashlib
from pathlib import Path
from faster_whisper.utils import download_model

REVISION = "0a363e9161cbc7ed1431c9597a8ceaf0c4f78fcf"
MODEL_SHA256 = "e76620f83d5f5b69efd3d87e3dc180c1bd21df9fbebacfd4335e5e1efcc018da"


def model_complete(target):
    if not all((target/name).is_file() for name in ("config.json", "tokenizer.json", "vocabulary.json", "preprocessor_config.json", "model.bin")):
        return False
    with (target/"model.bin").open("rb") as weights:
        return hashlib.file_digest(weights, "sha256").hexdigest() == MODEL_SHA256


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "models" / "whisper-large-v3-turbo"
    if not model_complete(target):
        download_model("turbo", output_dir=str(target), revision=REVISION)
    if not model_complete(target): raise RuntimeError("Incomplete model or checksum mismatch; retry download")
    print(f"Multilingual Whisper large-v3-turbo ready at {target}")
