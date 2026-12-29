"""HD voice endpoint: success, failure and the status the app uses to pick a voice."""
import pytest
from fastapi.testclient import TestClient

from main import app
from routes import tts
from services.elevenlabs_client import DEFAULT_VOICES, TTSError, voice_for

client = TestClient(app)


@pytest.fixture(autouse=True)
def configured(monkeypatch):
    monkeypatch.setenv("ELEVENLABS_API_KEY", "test")
    monkeypatch.setattr(tts, "_last_failure", None)


def test_returns_audio(monkeypatch):
    monkeypatch.setattr(tts, "synthesize", lambda text, profile: b"mp3")
    response = client.post("/tts", json={"text": "Hello", "profile_id": "alex"})
    assert response.content == b"mp3"
    assert response.headers["content-type"] == "audio/mpeg"


def test_failure_marks_hd_voice_unavailable(monkeypatch):
    def fail(text, profile):
        raise TTSError("402 secret detail")

    monkeypatch.setattr(tts, "synthesize", fail)
    assert client.get("/tts/status").status_code == 200
    response = client.post("/tts", json={"text": "Hello"})
    assert response.status_code == 502
    assert "secret" not in response.text
    assert client.get("/tts/status").status_code == 503


def test_rejects_empty_and_oversized_text():
    assert client.post("/tts", json={"text": "  "}).status_code == 400
    assert client.post("/tts", json={"text": "a" * 501}).status_code == 422


def test_voices_differ_and_can_be_overridden(monkeypatch):
    assert voice_for("jordan") != voice_for("alex")
    assert voice_for("nobody") == DEFAULT_VOICES["jordan"]
    monkeypatch.setenv("ELEVENLABS_VOICE_MARIA", "custom")
    assert voice_for("alex") == "custom"
