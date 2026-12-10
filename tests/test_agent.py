# test_agent.py - code checks for the agent loop (agent.py) and the chat (chat.py). No model is
# called: llm.generate is replaced by a fake that returns scripted responses or failures.
# Run: .venv\Scripts\python -m pytest tests -v

from types import SimpleNamespace

import pytest

from airport import agent, chat, llm, logs, tools


def answer(text):
    """A fake model response with a final text answer."""
    return SimpleNamespace(text=text, function_calls=None, usage_metadata=None, candidates=None)


def asks_for(name, **args):
    """A fake model response that asks for one tool."""
    content = llm.model_message("")   # stands in for the model's own message in the history
    return SimpleNamespace(text=None, function_calls=[SimpleNamespace(name=name, args=args)],
                           usage_metadata=None, candidates=[SimpleNamespace(content=content)])


@pytest.fixture
def fake_model(monkeypatch):
    """Install a fake llm.generate; each call returns the next scripted (response, model, failures)."""
    def install(*outcomes):
        queue = list(outcomes)
        calls = []

        def generate(history, config, models=None, retry_waits=()):
            calls.append(len(history))
            return queue.pop(0)
        monkeypatch.setattr(llm, "generate", generate)
        return calls
    return install


def test_tool_then_answer(fake_model, tmp_path):
    fake_model((asks_for("get_airport_score", airport="BDL"), "m1", []),
               (answer("BDL scores 43.4."), "m1", []))
    log = logs.ChatLog(tmp_path)
    history = []
    out = chat.user_turn(history, "and BDL?", log)
    table = tools.run_tool("get_airport_score", {"airport": "BDL"})["key_table"]
    assert out == {"reply": "BDL scores 43.4.\n\n" + table, "ok": True,
                   "tool_calls": [("get_airport_score", {"airport": "BDL"}, "ok")]}
    # user message, model's tool request, tool result, final answer
    assert len(history) == 4
    events = [line for line in log.path.read_text(encoding="utf-8").splitlines()]
    assert sum('"event": "tool_call"' in e for e in events) == 1
    assert sum('"event": "model_call"' in e for e in events) == 2


def test_working_notes_part_is_dropped(fake_model, tmp_path):
    """Decision 30 (fix #2): notes as a first text part, the answer as a second one, as in
    'eval run 2026-12-10 before fix 2'. Only the answer is shown, logged and kept in the history."""
    from google.genai import types
    notes = "Let's double-check all rules for the answer shape:\n1. Direct answer."
    content = types.Content(role="model", parts=[types.Part(text=notes), types.Part(text="BDL scores 43.4.")])
    two_parts = types.GenerateContentResponse(candidates=[types.Candidate(content=content)])
    fake_model((two_parts, "m1", []))
    log = logs.ChatLog(tmp_path)
    history = []
    out = chat.user_turn(history, "and BDL?", log)
    assert out["reply"] == "BDL scores 43.4."
    assert history[-1].parts[0].text == "BDL scores 43.4."
    assert f'"dropped_notes_chars": {len(notes)}' in log.path.read_text(encoding="utf-8")


def test_loop_stops_at_max_steps(fake_model):
    fake_model(*[(asks_for("get_airport_score", airport="BOS"), "m1", [])] * agent.MAX_STEPS)
    history = []
    out = chat.user_turn(history, "loop forever")
    assert not out["ok"] and out["reply"] == chat.MAX_STEPS_MESSAGE
    assert history == []                           # the failed turn is undone


def test_busy_model_shows_the_busy_message(fake_model):
    fake_model((None, None, ["gemini-a: 429", "gemini-b: 503"]))
    history = [llm.user_message("earlier"), llm.model_message("earlier answer")]
    out = chat.user_turn(history, "Which airports in New England?")
    assert not out["ok"] and out["reply"] == llm.BUSY_MESSAGE
    assert len(history) == 2                       # only the failed turn is removed


def test_other_failures_show_the_error_message(fake_model):
    fake_model((None, None, ["gemini-a: 400", "gemini-b: ConnectError"]))
    assert chat.user_turn([], "hi")["reply"] == llm.ERROR_MESSAGE


def test_ctrl_c_ends_the_chat_with_a_summary(fake_model, monkeypatch, tmp_path, capsys):
    fake_model((answer("Hello."), "m1", []))
    typed = iter(["hello"])

    def read(prompt):
        try:
            return next(typed)
        except StopIteration:
            raise KeyboardInterrupt
    chat.main(read=read, log_folder=tmp_path)      # must not raise
    printed = capsys.readouterr().out
    assert "chat ended with Ctrl+C" in printed and "chat summary" in printed
    log_text = next(tmp_path.glob("*.jsonl")).read_text(encoding="utf-8")
    assert '"event": "summary"' in log_text and '"wall_seconds"' in log_text


def test_no_key_ends_the_chat_with_the_clear_message(fake_model, tmp_path, capsys):
    """Decision 36: without GEMINI_API_KEY the CLI shows how to set it and ends, no traceback."""
    fake_model((None, None, [llm.NO_KEY_FAILURE]))
    typed = iter(["Which airports in New England?", "this must not be read"])
    chat.main(read=lambda prompt: next(typed), log_folder=tmp_path)   # must not raise
    printed = capsys.readouterr().out
    assert llm.NO_KEY_MESSAGE in printed and "chat summary" in printed
    assert next(typed) == "this must not be read"   # the loop stopped after the first question


# ---------- The key numbers table is always inserted (decision 28) ----------

def test_key_table_goes_after_the_direct_answer_once(fake_model):
    model_text = "SFO scores 61.3.\n\n### Why\nFull planes.\n\n### Assumptions and limits\nCY2025 vs CY2019."
    fake_model((asks_for("get_airport_score", airport="SFO"), "m1", []), (answer(model_text), "m1", []))
    history = []
    reply = chat.user_turn(history, "SFO unmet demand?")["reply"]
    table = tools.run_tool("get_airport_score", {"airport": "SFO"})["key_table"]
    assert reply == "SFO scores 61.3.\n\n" + table + "\n\n### Why\nFull planes.\n\n### Assumptions and limits\nCY2025 vs CY2019."
    assert reply.count(table) == 1
    assert history[-1] == llm.model_message(reply)   # follow-ups see the table too


def test_key_table_inserted_even_when_the_model_wrote_its_own(fake_model):
    model_text = "SFO scores 61.3.\n\n| Metric | SFO |\n|---|---|\n| Score | 61.3 |\n\n### Why\nFull planes."
    fake_model((asks_for("get_airport_score", airport="SFO"), "m1", []), (answer(model_text), "m1", []))
    reply = chat.user_turn([], "SFO?")["reply"]
    table = tools.run_tool("get_airport_score", {"airport": "SFO"})["key_table"]
    assert reply.count(table) == 1 and reply.index(table) < reply.index("| Metric | SFO |")


def test_no_tool_no_table(fake_model):
    fake_model((answer("I cannot book flights."), "m1", []))
    assert chat.user_turn([], "Book me a flight.")["reply"] == "I cannot book flights."


@pytest.mark.parametrize("text, expected", [
    ("Direct answer.", "Direct answer.\n\nT"),                         # no blank line: at the end
    ("## Title\n\nDirect answer.\n\nWhy.", "## Title\n\nDirect answer.\n\nT\n\nWhy."),   # skip a heading
    ("A.\n\nB.", "A.\n\nT\n\nB."),
])
def test_insert_key_tables_position(text, expected):
    assert chat.insert_key_tables(text, ["T"]) == expected
    assert chat.insert_key_tables(text, []) == text
