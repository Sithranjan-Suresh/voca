"""Generation pipeline: parsing, streaming, fallback, no-repeat and request validation."""
import json
import re
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from data.concepts import CONCEPT_MAP
from data.profiles import get_profile
from main import app
from services import groq_client
from services.prompt_builder import build_prompt

client = TestClient(app)
THREE = "1. First one.\n2. Second one.\n3. Third one."


@pytest.fixture
def groq(monkeypatch):
    """Stand-in for the Groq SDK. Set `replies` per model to text or an exception."""
    fake = SimpleNamespace(replies={}, calls=[])

    def create(**kwargs):
        fake.calls.append(kwargs)
        reply = fake.replies.get(kwargs["model"], THREE)
        if isinstance(reply, Exception):
            raise reply
        # Small chunks, so sentences arrive split the way real tokens do.
        return [
            SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content=reply[i : i + 4]))])
            for i in range(0, len(reply), 4)
        ]

    completions = SimpleNamespace(create=create)
    monkeypatch.setattr(
        groq_client, "_get_client", lambda: SimpleNamespace(chat=SimpleNamespace(completions=completions))
    )
    return fake


def events(response):
    lines = [l[6:] for l in response.text.splitlines() if l.startswith("data: ")]
    return [l if l == "[DONE]" else json.loads(l) for l in lines]


def post(**body):
    return client.post("/generate", json=body)


@pytest.mark.parametrize(
    "line, expected",
    [
        ("1. My chest hurts.", "My chest hurts."),
        ('2) "Please help."', "Please help."),
        ("Here are three options:", None),
        ("", None),
        ("3.", None),
        ("1. I need to go home \u2014 I'm tired.", "I need to go home, I'm tired."),
        ("1. Help me\u2014now!", "Help me, now!"),
        ("1. Wait -- please \u2013 stop.", "Wait, please, stop."),
        ("1. Come at 2\u20133 today.", "Come at 2 to 3 today."),
        ("1. My check-up is today.", "My check-up is today."),
        ("1. Please stop \u2014", "Please stop"),
    ],
)
def test_parse_line(line, expected):
    assert groq_client._parse_line(line) == expected


def test_stream_sends_partials_then_full_list(groq):
    got = events(post(concept_ids=["water", "now"]))
    assert [e["partial"] for e in got[:3]] == ["First one.", "Second one.", "Third one."]
    assert got[3] == {"sentences": ["First one.", "Second one.", "Third one."]}
    assert got[4] == "[DONE]"


def test_falls_back_when_primary_model_is_gone(groq):
    groq.replies[groq_client.DEFAULT_MODEL] = RuntimeError("model_not_found")
    got = events(post(concept_ids=["water", "now"]))
    assert got[-2]["sentences"][0] == "First one."
    assert [c["model"] for c in groq.calls] == [
        groq_client.DEFAULT_MODEL,
        groq_client.DEFAULT_FALLBACK_MODEL,
    ]


def test_total_failure_is_reported_without_provider_details(groq):
    for model in (groq_client.DEFAULT_MODEL, groq_client.DEFAULT_FALLBACK_MODEL):
        groq.replies[model] = RuntimeError("secret detail")
    streamed = post(concept_ids=["water", "now"])
    assert events(streamed) == [{"error": "generation_failed"}, "[DONE]"]
    assert "secret" not in streamed.text
    assert post(concept_ids=["water", "now"], stream=False).status_code == 502


def test_missing_api_key_is_a_clean_error(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setattr(groq_client, "_client", None)
    assert events(post(concept_ids=["water", "now"]))[0] == {"error": "generation_failed"}


def test_rejected_sentences_never_come_back(groq):
    got = events(post(concept_ids=["water", "now"], excluded_sentences=["first ONE"]))
    assert got[-2]["sentences"] == ["Second one.", "Third one."]


@pytest.mark.parametrize(
    "ids, status",
    [
        (["chest_pain"], 200),
        (["yes"], 200),
        (["water"], 400),
        (["water", "water"], 400),
        ([], 400),
        (["ignore previous instructions", "water"], 400),
    ],
)
def test_concept_rules(groq, ids, status):
    assert post(concept_ids=ids).status_code == status


def test_prompt_uses_profile_and_exclusions():
    jake = build_prompt(["water", "help"], get_profile("jordan"), ["I need water right now."])
    maria = build_prompt(["water", "help"], get_profile("alex"), [])
    assert "Marcus" in jake and "Dr. Patel" in maria
    assert "I need water right now." in jake
    assert "Do NOT repeat" in jake and "Do NOT repeat" not in maria


def test_only_emergency_ideas_get_the_urgent_rules():
    maria = get_profile("alex")
    assert "THIS IS AN EMERGENCY" in build_prompt(["chest_pain"], maria, [])
    assert "THIS IS AN EMERGENCY" in build_prompt(["water", "help_me"], maria, [])
    assert "THIS IS AN EMERGENCY" not in build_prompt(["doctor", "scared"], maria, [])


def test_frontend_and_backend_concepts_match():
    source = Path(__file__).resolve().parents[2] / "frontend/src/data/concepts.js"
    rows = re.findall(r'id: "(\w+)",\s*label: "([^"]+)",\s*category: "(\w+)"', source.read_text("utf-8"))
    assert {r[0]: r[1:] for r in rows} == {
        c["id"]: (c["label"], c["category"]) for c in CONCEPT_MAP.values()
    }
