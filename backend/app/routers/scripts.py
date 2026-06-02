from fastapi import APIRouter, HTTPException

from app.schemas import (
    AdvanceSessionResponse,
    ParseScriptRequest,
    ParseScriptResponse,
    StartSessionRequest,
    StartSessionResponse,
)
from app.services.script_parser import ScriptParseError, parse_script
from app.services.script_session import (
    SessionError,
    SessionFinishedError,
    SessionNotFoundError,
    advance_session,
    start_session,
)

router = APIRouter(prefix="/scripts", tags=["scripts"])


@router.post("/parse", response_model=ParseScriptResponse)
def parse_script_endpoint(body: ParseScriptRequest) -> ParseScriptResponse:
    try:
        result = parse_script(body.raw_text)
    except ScriptParseError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return ParseScriptResponse(**result.model_dump())


@router.post("/session/start", response_model=StartSessionResponse)
def start_session_endpoint(body: StartSessionRequest) -> StartSessionResponse:
    try:
        return start_session(body.script, body.user_role)
    except SessionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/session/{session_id}/advance", response_model=AdvanceSessionResponse)
def advance_session_endpoint(session_id: str) -> AdvanceSessionResponse:
    try:
        return advance_session(session_id)
    except SessionNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except SessionFinishedError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
