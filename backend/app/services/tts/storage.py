import shutil
import tempfile
import time
import uuid
from pathlib import Path


def generate_audio_filename() -> str:
    timestamp = int(time.time() * 1000)
    unique = uuid.uuid4().hex[:8]
    return f"tts_{timestamp}_{unique}.mp3"


def write_file_atomically(source_path: Path, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = _create_temp_path(output_path.parent)

    try:
        shutil.copyfile(source_path, temp_path)
        temp_path.replace(output_path)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise


def write_bytes_atomically(content: bytes, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = _create_temp_path(output_path.parent)

    try:
        temp_path.write_bytes(content)
        temp_path.replace(output_path)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise


def _create_temp_path(directory: Path) -> Path:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3", dir=directory) as temp_file:
        return Path(temp_file.name)
