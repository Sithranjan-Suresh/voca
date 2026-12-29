import logging
import os
import time

from fastapi import APIRouter
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field

from services.elevenlabs_client import TTSError, synthesize

logger = logging.getLogger("voca.tts")
router = APIRouter()

# After a failure, report HD voice as unavailable for a while instead of advertising it.
RETRY_AFTER_SECONDS = 600
_last_failure: float | None = None


@router.get("/tts/status")
def tts_status():
    """200 if ElevenLabs is configured and has not just failed, 503 otherwise."""
    recently_failed = (
        _last_failure is not None and time.monotonic() - _last_failure < RETRY_AFTER_SECONDS
    )
    if os.getenv("ELEVENLABS_API_KEY") and not recently_failed:
        return {"status": "available", "provider": "elevenlabs"}
    return JSONResponse(status_code=503, content={"status": "unavailable"})


class TTSRequest(BaseModel):
    text: str = Field(max_length=500)
    profile_id: str = "jordan"


@router.post("/tts")
def tts(req: TTSRequest):
    global _last_failure

    text = req.text.strip()
    if not text:
        return JSONResponse(status_code=400, content={"error": "text is required"})

    try:
        audio = synthesize(text, req.profile_id)
    except TTSError as e:
        logger.warning("HD voice failed: %s", e)
        _last_failure = time.monotonic()
        return JSONResponse(status_code=502, content={"error": "tts_unavailable"})

    _last_failure = None
    return Response(content=audio, media_type="audio/mpeg", headers={"Cache-Control": "no-store"})
