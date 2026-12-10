# test_llm.py - code checks for the model fallback, retries and the "busy" message.
# No model is called: llm.client is replaced by a fake that fails or answers on demand.
# Run: .venv\Scripts\python -m pytest tests -v

import pytest
from google.genai import errors

from airport import llm


def api_error(code):
    return errors.APIError(code, {"error": {"message": "test", "status": "TEST"}})


class FakeModels:
    """Stands in for client.models. `outcomes` maps a model name to a list of what its
    calls do, in order: an exception to raise, or a value to return."""

    def __init__(self, outcomes):
        self.outcomes = {model: list(items) for model, items in outcomes.items()}
        self.calls = []   # model names, in the order they were called

    def generate_content(self, model, contents, config):
        self.calls.append(model)
        outcome = self.outcomes[model].pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


@pytest.fixture
def fake(monkeypatch):
    """Install a fake client; returns a function to set the outcomes."""
    def install(outcomes):
        models = FakeModels(outcomes)
        # client.models is a read-only property, so the whole client is replaced
        monkeypatch.setattr(llm, "client", type("FakeClient", (), {"models": models})())
        monkeypatch.setattr(llm.time, "sleep", lambda s: None)   # no real waiting in tests
        return models
    return install


def test_first_model_answers(fake):
    models = fake({"m1": ["answer"], "m2": ["unused"]})
    assert llm.generate([], None, models=["m1", "m2"]) == ("answer", "m1", [])
    assert models.calls == ["m1"]


def test_falls_back_to_next_model_without_waiting(fake):
    models = fake({"m1": [api_error(503)], "m2": ["answer"]})
    response, model, failures = llm.generate([], None, models=["m1", "m2"])
    assert (response, model) == ("answer", "m2")
    assert failures == ["m1: 503"]
    assert models.calls == ["m1", "m2"]


def test_retry_waits_retry_the_same_model(fake):
    models = fake({"m1": [api_error(429), "answer"]})
    response, model, failures = llm.generate([], None, models=["m1"], retry_waits=(10,))
    assert (response, model) == ("answer", "m1")
    assert failures == ["m1: 429 (retried after 10s)"]
    assert models.calls == ["m1", "m1"]


def test_network_error_counts_as_a_failure_not_a_crash(fake):
    fake({"m1": [ConnectionResetError("reset")], "m2": ["answer"]})
    response, model, failures = llm.generate([], None, models=["m1", "m2"])
    assert (response, model) == ("answer", "m2")
    assert failures == ["m1: ConnectionResetError"]


def test_all_models_overloaded_gives_the_busy_message(fake):
    fake({"m1": [api_error(503)], "m2": [api_error(429)]})
    response, model, failures = llm.generate([], None, models=["m1", "m2"])
    assert (response, model) == (None, None)
    assert llm.failure_message(failures) == llm.BUSY_MESSAGE
    assert llm.BUSY_MESSAGE == "The model is busy right now. Please try again in a minute."


@pytest.mark.parametrize("failures", [
    ["m1: 400"],                         # a bad request will not pass by waiting
    ["m1: 503", "m2: ConnectionError"],  # not ALL failures are overloads
    [],
])
def test_other_failures_give_the_generic_message(failures):
    assert llm.failure_message(failures) == llm.ERROR_MESSAGE


# ---------- describe_parts (fix #2 diagnosis, log only) ----------

def test_describe_parts_shows_each_part():
    from types import SimpleNamespace
    from google.genai import types
    parts = [types.Part(text="Let's write the response cleanly.", thought_signature=b"x"),
             types.Part(text="HVN ranks first."),
             types.Part(text="hidden", thought=True)]
    response = SimpleNamespace(candidates=[SimpleNamespace(content=types.Content(role="model", parts=parts))])
    described = llm.describe_parts(response)
    assert [d["chars"] for d in described] == [33, 16, 6]
    assert [d["thought"] for d in described] == [False, False, True]
    assert [d["signature"] for d in described] == [True, False, False]
    assert described[1]["start"] == "HVN ranks first."


def test_describe_parts_never_raises():
    from types import SimpleNamespace
    assert llm.describe_parts(SimpleNamespace(candidates=None)) == []
    assert llm.describe_parts(SimpleNamespace(candidates=[])) == []
    assert llm.describe_parts(None) == []


# ---------- answer_text (decision 30, fix #2) ----------

def _response(*parts):
    from google.genai import types
    return types.GenerateContentResponse(
        candidates=[types.Candidate(content=types.Content(role="model", parts=list(parts)))])


def test_answer_text_one_part_is_kept_as_is():
    from google.genai import types
    assert llm.answer_text(_response(types.Part(text="HVN ranks first."))) == ("HVN ranks first.", 0)


def test_answer_text_keeps_the_last_part_only():
    """As in 'eval run 2026-12-10 before fix 2': notes first, then the answer."""
    from google.genai import types
    notes = "Let's review the required sections and formatting rules:\n\n1. Direct answer"
    r = _response(types.Part(text=notes), types.Part(text="Tweed New Haven Airport (HVN) ranks first."))
    assert r.text.startswith("Let's review")                  # what the reply showed before the fix
    assert llm.answer_text(r) == ("Tweed New Haven Airport (HVN) ranks first.", len(notes))


def test_answer_text_ignores_thoughts_and_empty_parts():
    from google.genai import types
    r = _response(types.Part(text="hidden thinking", thought=True), types.Part(text="Answer."),
                  types.Part(text="  "))
    # one real text part: response.text as before the fix (thought skipped, the blank part harmless)
    assert llm.answer_text(r) == ("Answer.  ", 0)


def test_answer_text_without_candidates_uses_text():
    from types import SimpleNamespace
    assert llm.answer_text(SimpleNamespace(text="BDL scores 43.4.", candidates=None)) == ("BDL scores 43.4.", 0)


# ---------- No API key (decision 36): the client is created lazily ----------

def test_no_key_gives_the_clear_message_and_no_client(monkeypatch):
    monkeypatch.setattr(llm, "client", None)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    response, model, failures = llm.generate([], None, models=["m1"])
    assert (response, model, failures) == (None, None, [llm.NO_KEY_FAILURE])
    assert llm.failure_message(failures) == llm.NO_KEY_MESSAGE
    assert llm.client is None                      # nothing was created


def test_client_is_created_on_first_use(monkeypatch):
    monkeypatch.setattr(llm, "client", None)
    monkeypatch.setenv("GEMINI_API_KEY", "dummy-not-a-real-key")
    created = llm.get_client()                     # no network call: creating a client is local
    assert created is not None and llm.get_client() is created
