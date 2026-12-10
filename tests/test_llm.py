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
