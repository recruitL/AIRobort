import tempfile
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.schemas import PronunciationScoreResponse
from app.services.pronunciation import (
    AzureAssessmentError,
    AzureCredentialsError,
    FFmpegConversionError,
    FFmpegNotFoundError,
    PronunciationConfigurationError,
    score_pronunciation,
)

router = APIRouter(prefix="/pronunciation", tags=["pronunciation"])


@router.post("/score", response_model=PronunciationScoreResponse)
async def pronunciation_score_endpoint(
    audio: UploadFile = File(...),
    reference_text: str = Form(...),
) -> PronunciationScoreResponse:
    cleaned_reference = reference_text.strip()
    if not cleaned_reference:
        raise HTTPException(status_code=400, detail="reference_text must not be empty.")

    if audio.filename is None or not audio.filename.strip():
        raise HTTPException(status_code=400, detail="audio file is required.")

    suffix = Path(audio.filename).suffix.lower() or ".bin"
    temp_paths: list[Path] = []

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            temp_file.write(await audio.read())
            uploaded_path = Path(temp_file.name)
            temp_paths.append(uploaded_path)

        result = score_pronunciation(str(uploaded_path), cleaned_reference)
        return PronunciationScoreResponse(**result)
    except PronunciationConfigurationError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except AzureCredentialsError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except FFmpegNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except FFmpegConversionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except AzureAssessmentError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    finally:
        for path in temp_paths:
            path.unlink(missing_ok=True)
