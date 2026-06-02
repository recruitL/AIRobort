import asyncio
import tempfile
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.schemas import FreeTalkTextRequest, FreeTalkTextResponse
from app.services.llm.service import (
    FreeTalkServiceError,
    LLMConfigurationError,
    LLMResponseError,
    generate_free_talk_response,
)
from app.services.stt.base import STTConfigurationError, STTEmptyTranscriptError, STTTranscriptionError, STTTranscriptionError
from app.services.stt.service import transcribe_audio

router = APIRouter(prefix="/free-talk", tags=["free-talk"])


def _handle_free_talk_errors(exc: Exception) -> HTTPException:
    if isinstance(exc, LLMConfigurationError | STTConfigurationError):
        return HTTPException(status_code=500, detail=str(exc))
    if isinstance(exc, STTEmptyTranscriptError):
        return HTTPException(status_code=400, detail=str(exc))
    if isinstance(exc, LLMResponseError | STTTranscriptionError):
        return HTTPException(status_code=502, detail=str(exc))
    if isinstance(exc, FreeTalkServiceError):
        return HTTPException(status_code=502, detail=str(exc))
    raise exc


@router.post("/text", response_model=FreeTalkTextResponse)
def free_talk_text_endpoint(body: FreeTalkTextRequest) -> FreeTalkTextResponse:
    try:
        result = generate_free_talk_response(body.text.strip(), body.scenario)
    except Exception as exc:
        raise _handle_free_talk_errors(exc) from exc

    return FreeTalkTextResponse(**result)


@router.post("/turn", response_model=FreeTalkTextResponse)
async def free_talk_turn_endpoint(
    audio: UploadFile = File(...),
    scenario: str = Form(default="daily_conversation"),
) -> FreeTalkTextResponse:
    if audio.filename is None or not audio.filename.strip():
        raise HTTPException(status_code=400, detail="audio file is required.")

    cleaned_scenario = scenario.strip() or "daily_conversation"
    suffix = Path(audio.filename).suffix.lower() or ".bin"
    temp_paths: list[Path] = []

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            temp_file.write(await audio.read())
            uploaded_path = Path(temp_file.name)
            temp_paths.append(uploaded_path)

        transcript = await asyncio.to_thread(transcribe_audio, str(uploaded_path))
        result = await asyncio.to_thread(
            generate_free_talk_response,
            transcript,
            cleaned_scenario,
        )
        return FreeTalkTextResponse(**result)
    except Exception as exc:
        raise _handle_free_talk_errors(exc) from exc
    finally:
        for path in temp_paths:
            path.unlink(missing_ok=True)
