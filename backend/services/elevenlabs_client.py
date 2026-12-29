import os

import httpx

# Default voices the free ElevenLabs plan can use through the API.
# ElevenLabs retires its default voices from December 31, 2026, so each one can be
# replaced from the environment. If a voice stops working, the app uses browser speech.
DEFAULT_VOICES = {
    "jordan": "bIHbv24MWmeRgasZH58o",  # Will: young, friendly (Jake)
    "alex": "EXAVITQu4vr4xnSDxMaL",  # Sarah: soft, clear (Maria)
}
VOICE_ENV = {
    "jordan": "ELEVENLABS_VOICE_JAKE",
    "alex": "ELEVENLABS_VOICE_MARIA",
}

ELEVENLABS_API = "https://api.elevenlabs.io/v1/text-to-speech"


class TTSError(Exception):
    pass


def voice_for(profile_id: str) -> str:
    if profile_id not in DEFAULT_VOICES:
        profile_id = "jordan"
    return os.getenv(VOICE_ENV[profile_id]) or DEFAULT_VOICES[profile_id]


def synthesize(text: str, profile_id: str) -> bytes:
    """Returns raw MP3 bytes from ElevenLabs. Raises TTSError on failure."""
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        raise TTSError("ELEVENLABS_API_KEY not set")

    try:
        response = httpx.post(
            f"{ELEVENLABS_API}/{voice_for(profile_id)}",
            headers={"xi-api-key": api_key, "Accept": "audio/mpeg"},
            json={
                "text": text,
                "model_id": os.getenv("ELEVENLABS_MODEL") or "eleven_flash_v2",
                "voice_settings": {"stability": 0.5, "similarity_boost": 0.75},
            },
            timeout=12,
        )
        response.raise_for_status()
        return response.content
    except httpx.HTTPStatusError as e:
        raise TTSError(f"ElevenLabs API error {e.response.status_code}: {e.response.text}") from e
    except httpx.HTTPError as e:
        raise TTSError(f"ElevenLabs request failed: {e}") from e
