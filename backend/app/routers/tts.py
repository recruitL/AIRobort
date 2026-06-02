from fastapi import APIRouter, HTTPException

from app.schemas import TtsRequest, TtsResponse
from app.services.tts.base import TTSConfigurationError, TTSSynthesisError
from app.services.tts.service import synthesize_speech

router = APIRouter(prefix="/tts", tags=["tts"])


@router.post("/speak", response_model=TtsResponse)
def tts_speak_endpoint(body: TtsRequest) -> TtsResponse:
    try:
        audio_url = synthesize_speech(body.text, body.voice)
    except TTSConfigurationError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except TTSSynthesisError as exc:
        raise HTTPException(status_code=501, detail=str(exc)) from exc

    return TtsResponse(audio_url=audio_url)
