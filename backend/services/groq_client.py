import json
import logging
import os
import re

from groq import Groq

logger = logging.getLogger("voca.groq")

DEFAULT_MODEL = "openai/gpt-oss-120b"
DEFAULT_FALLBACK_MODEL = "openai/gpt-oss-20b"
MAX_SENTENCES = 3

_client = None


class GenerationError(Exception):
    pass


def _get_client() -> Groq:
    global _client
    if _client is None:
        # Raises GroqError when GROQ_API_KEY is missing; callers turn that into a clean error.
        _client = Groq(max_retries=1)
    return _client


def _models() -> list[str]:
    """Primary model, then a fallback in case Groq retires or overloads the primary."""
    models = [
        os.getenv("GROQ_MODEL") or DEFAULT_MODEL,
        os.getenv("GROQ_FALLBACK_MODEL") or DEFAULT_FALLBACK_MODEL,
    ]
    return list(dict.fromkeys(models))


def _open_stream(prompt: str, model: str):
    options = {}
    if model.startswith("openai/gpt-oss"):
        # Reasoning models: keep thinking short and out of the output.
        options = {"reasoning_effort": "low", "include_reasoning": False}
    return _get_client().chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.8,
        max_completion_tokens=1024,
        timeout=15,
        stream=True,
        **options,
    )


def _parse_line(line: str) -> str | None:
    """'1. "Hello."' -> 'Hello.'; None when the line is not a numbered sentence."""
    match = re.match(r"^\s*[1-9][.)]\s*(.+)$", line)
    if not match:
        return None
    return _plain_dashes(match.group(1).strip().strip('"“”').strip()) or None


def _plain_dashes(sentence: str) -> str:
    """Models like em dashes even when told not to. 'Home \u2014 now.' -> 'Home, now.'"""
    sentence = re.sub(r"(?<=\d)\s*[\u2012-\u2015]\s*(?=\d)", " to ", sentence)
    sentence = re.sub(r"\s*(?:[\u2012-\u2015]|--+|\s-(?=\s))\s*", ", ", sentence)
    sentence = re.sub(r"([,.!?;:]),", r"\1", sentence)
    return re.sub(r",\s*([.!?])", r"\1", sentence).strip(" ,")


def _normalize(sentence: str) -> str:
    return re.sub(r"[^\w\s]", "", sentence.replace("’", "'")).casefold().strip()


def _iter_lines(stream):
    buffer = ""
    for chunk in stream:
        if not chunk.choices:
            continue
        buffer += chunk.choices[0].delta.content or ""
        while "\n" in buffer:
            line, buffer = buffer.split("\n", 1)
            yield line
    if buffer:
        yield buffer


def iter_sentences(prompt: str, excluded: list[str] | None = None):
    """
    Yield up to three sentences, each as soon as the model finishes its line.

    Rejected sentences and duplicates are dropped here, so the no-repeat promise
    does not depend on the model following instructions. If a model fails or gives
    nothing usable, the next one is tried. Raises GenerationError if none works.
    """
    seen = {_normalize(s) for s in excluded or []}
    count = 0

    for model in _models():
        try:
            for line in _iter_lines(_open_stream(prompt, model)):
                sentence = _parse_line(line)
                if not sentence or _normalize(sentence) in seen:
                    continue
                seen.add(_normalize(sentence))
                count += 1
                yield sentence
                if count == MAX_SENTENCES:
                    return
        except Exception as e:
            logger.warning("Generation with %s failed: %s", model, e)
        if count:
            return

    raise GenerationError("No model returned a usable sentence")


def generate_sentences(prompt: str, excluded: list[str] | None = None) -> list[str]:
    return list(iter_sentences(prompt, excluded))


def stream_sentences(prompt: str, excluded: list[str] | None = None):
    """Server-sent events: one `partial` per sentence, then the full list, then [DONE]."""
    sentences = []
    try:
        for sentence in iter_sentences(prompt, excluded):
            sentences.append(sentence)
            yield _event({"index": len(sentences) - 1, "partial": sentence})
        yield _event({"sentences": sentences})
    except GenerationError:
        yield _event({"error": "generation_failed"})
    yield "data: [DONE]\n\n"


def _event(data: dict) -> str:
    return f"data: {json.dumps(data)}\n\n"
