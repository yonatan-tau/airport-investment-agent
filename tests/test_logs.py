# test_logs.py - code checks for the structured chat log and the cost summary. No model is called.
# Run: .venv\Scripts\python -m pytest tests -v

import json
from datetime import date

import pytest

from airport import logs


def read_events(chat_log):
    return [json.loads(line) for line in chat_log.path.read_text(encoding="utf-8").splitlines()]


def test_every_event_is_one_json_line_with_the_same_envelope(tmp_path):
    log = logs.ChatLog(folder=tmp_path)
    log.event("user_message", text="Compare LAX and SNA")
    log.event("tool_call", tool="compare_airports", args={"codes": ["LAX", "SNA"]},
              status="ok", latency_ms=4)
    log.event("agent_message", text="LAX is larger...", by="model")
    log.event("error", where="turn", message="all models failed")

    events = read_events(log)
    assert [e["event"] for e in events] == ["user_message", "tool_call", "agent_message", "error"]
    for e in events:
        assert set(e) == {"ts", "chat_id", "event", "details"}
        assert e["chat_id"] == log.chat_id
    assert events[1]["details"]["args"] == {"codes": ["LAX", "SNA"]}


def test_values_json_cannot_store_are_written_as_text(tmp_path):
    log = logs.ChatLog(folder=tmp_path)
    log.event("tool_call", tool="x", data_as_of=date(2026, 8, 1))
    assert read_events(log)[0]["details"]["data_as_of"] == "2026-08-01"


def test_summary_totals_and_estimated_cost(tmp_path):
    log = logs.ChatLog(folder=tmp_path)
    for latency, tokens_in, tokens_out, thinking in [(1000, 1_000_000, 0, 0),
                                                      (2000, 0, 100_000, 100_000)]:
        log.event("model_call", step=1, model="gemini-3.5-flash-lite", fallbacks=[],
                  latency_ms=latency, input_tokens=tokens_in, output_tokens=tokens_out,
                  thinking_tokens=thinking, tool_calls=[])
    log.event("model_call", step=2, model="gemini-unpriced", fallbacks=["gemini-3.5-flash-lite: 429"],
              latency_ms=3000, input_tokens=5, output_tokens=5, thinking_tokens=0, tool_calls=[])

    s = log.summary()
    assert s["model_calls"] == 3
    assert s["total_latency_ms"] == 6000 and s["avg_latency_ms"] == 2000
    assert s["input_tokens"] == 1_000_005 and s["output_tokens"] == 100_005
    # 1M input * $0.30 + 200k output (incl. thinking) * $2.50/1M = 0.30 + 0.50
    assert s["estimated_cost_usd"] == pytest.approx(0.80)
    assert s["priced_calls"] == 2
    assert "cost covers 2 of 3 calls" in log.write_summary()
    assert read_events(log)[-1]["event"] == "summary"


def test_primary_model_is_priced_with_thinking_as_output(tmp_path):
    # gemini-3.5-flash (the first chat model) at $1.50 in / $9.00 out per 1M tokens.
    log = logs.ChatLog(folder=tmp_path)
    log.event("model_call", step=1, model="gemini-3.5-flash", fallbacks=[], latency_ms=1000,
              input_tokens=1_000_000, output_tokens=100_000, thinking_tokens=100_000, tool_calls=[])
    s = log.summary()
    # 1M input * $1.50 + (100k output + 100k thinking) * $9.00/1M = 1.50 + 1.80
    assert s["estimated_cost_usd"] == pytest.approx(3.30)
    assert s["priced_calls"] == 1
    text = log.write_summary()
    assert "paid-tier list prices" in text and "free tier" not in text
    assert "cost covers" not in text   # every call was priced


def test_empty_chat_summary_does_not_divide_by_zero(tmp_path):
    s = logs.ChatLog(folder=tmp_path).summary()
    assert s["model_calls"] == 0 and s["avg_latency_ms"] == 0
