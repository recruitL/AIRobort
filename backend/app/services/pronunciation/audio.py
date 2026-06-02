import shutil
import subprocess
from pathlib import Path

from app.services.pronunciation.base import FFmpegConversionError, FFmpegNotFoundError


def convert_to_wav(input_path: str, output_path: str) -> None:
    ffmpeg_path = shutil.which("ffmpeg")
    if ffmpeg_path is None:
        raise FFmpegNotFoundError("ffmpeg is not installed or not available in PATH.")

    result = subprocess.run(
        [
            ffmpeg_path,
            "-y",
            "-i",
            input_path,
            "-ac",
            "1",
            "-ar",
            "16000",
            output_path,
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        message = result.stderr.strip() or "ffmpeg failed to convert audio to wav."
        raise FFmpegConversionError(message)


def prepare_audio_for_assessment(source_path: Path) -> tuple[Path, bool]:
    suffix = source_path.suffix.lower()
    if suffix == ".m4a":
        wav_path = source_path.with_suffix(".wav")
        convert_to_wav(str(source_path), str(wav_path))
        return wav_path, True
    return source_path, False
