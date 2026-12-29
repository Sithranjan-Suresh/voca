from fastapi import APIRouter
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel

from data.concepts import CONCEPT_MAP
from data.profiles import get_profile
from services.groq_client import GenerationError, generate_sentences, stream_sentences
from services.prompt_builder import build_prompt

router = APIRouter()

# One tap is enough in these categories; everything else needs two.
SINGLE_TAP_CATEGORIES = {"Emergency", "Basics"}
MAX_EXCLUDED = 30
MAX_SENTENCE_LENGTH = 300


class GenerateRequest(BaseModel):
    profile_id: str = "jordan"
    concept_ids: list[str]
    excluded_sentences: list[str] = []
    stream: bool = True


def _error(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": code, "message": message})


@router.post("/generate")
def generate(req: GenerateRequest):
    concept_ids = list(dict.fromkeys(req.concept_ids))
    # Only known concepts reach the prompt, so the endpoint can't be used as a free LLM proxy.
    if any(c not in CONCEPT_MAP for c in concept_ids):
        return _error(400, "unknown_concept", "One of the selected ideas is not recognized.")

    single_tap = any(CONCEPT_MAP[c]["category"] in SINGLE_TAP_CATEGORIES for c in concept_ids)
    if len(concept_ids) < (1 if single_tap else 2):
        return _error(
            400, "too_few_concepts", "Please select at least 2 ideas before generating."
        )

    excluded = [s[:MAX_SENTENCE_LENGTH] for s in req.excluded_sentences[-MAX_EXCLUDED:]]
    prompt = build_prompt(concept_ids, get_profile(req.profile_id), excluded)

    if req.stream:
        return StreamingResponse(
            stream_sentences(prompt, excluded),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    try:
        return {"sentences": generate_sentences(prompt, excluded)}
    except GenerationError:
        return _error(502, "generation_failed", "Could not generate a sentence. Please try again.")
