# logs.py - structured logs, one JSON-lines file per chat.
#
# Every event is ONE line of JSON in logs/<chat_id>.jsonl, e.g.
#   {"ts": "...", "chat_id": "...", "event": "tool_call", "details": {...}}
#
# Adapted from ..\medipoint-agent\medipoint\logs.py. The PII/OTP masking was removed:
# this agent has no users, phone numbers or codes, only public aviation data.
# The log never contains the API key (it lives only in .env and inside llm.py's client).

import json
import secrets
from datetime import datetime
from pathlib import Path

# ---------- Cost: an ESTIMATE ----------
# USD per 1 million tokens, list price. We run on the FREE tier, so this is
# "what it WOULD cost", not what we pay. Thinking tokens are billed as output.
# A model missing from this table is counted, but not priced (the summary says so).
# Source: Google's Gemini API pricing page (aistudio.google.com/docs/pricing), Standard, paid tier,
# read 2026-12-10. gemini-3.6-flash: the price "through December 31, 2026" (it doubles on 2027-01-01).
# gemini-3.5-flash (the primary chat model) could not be confirmed on that page, so it is left
# UNPRICED rather than guessed: the summary then says how many calls were not priced.
PRICES_PER_1M_USD = {
    "gemini-3.5-flash-lite": {"input": 0.30, "output": 2.50},
    "gemini-3.6-flash": {"input": 0.75, "output": 3.75},
}
CHATS_PER_DAY = 200   # placeholder volume for cost estimates: a team of analysts, not the public

# <project>/logs, wherever the program is started from (in .gitignore: never committed)
LOG_DIR = Path(__file__).resolve().parent.parent / "logs"


class ChatLog:
    """One chat = one file. Also adds up the model calls for the end-of-chat summary."""

    def __init__(self, folder=LOG_DIR):
        now = datetime.now()
        self.chat_id = f"{now:%Y%m%d-%H%M%S}-{secrets.token_hex(2)}"
        self.path = Path(folder) / f"{self.chat_id}.jsonl"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.model_calls = []   # one dict per model_call event, for summary()

    def event(self, event_type, **details):
        """Write one event. Types used: user_message, agent_message, model_call, tool_call,
        error, summary. The envelope (time, chat id, type) is written by the code."""
        if event_type == "model_call":
            self.model_calls.append(details)
        record = {
            "ts": datetime.now().isoformat(timespec="milliseconds"),
            "chat_id": self.chat_id,
            "event": event_type,
            "details": details,
        }
        # Append + one line per event: a crash keeps everything written so far.
        # default=str: a value JSON cannot store (e.g. a date) is written as text, not a crash.
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")

    def summary(self):
        """Totals for this chat (response time, tokens, cost)."""
        calls = self.model_calls
        total_ms = sum(c.get("latency_ms", 0) for c in calls)
        cost = 0.0
        priced = 0
        for c in calls:
            price = PRICES_PER_1M_USD.get(c.get("model"))
            if price is None:
                continue
            priced += 1
            output = c.get("output_tokens", 0) + c.get("thinking_tokens", 0)
            cost += (c.get("input_tokens", 0) * price["input"] + output * price["output"]) / 1_000_000
        return {
            "model_calls": len(calls),
            "total_latency_ms": total_ms,
            "avg_latency_ms": round(total_ms / len(calls)) if calls else 0,
            "input_tokens": sum(c.get("input_tokens", 0) for c in calls),
            "output_tokens": sum(c.get("output_tokens", 0) for c in calls),
            "thinking_tokens": sum(c.get("thinking_tokens", 0) for c in calls),
            "estimated_cost_usd": round(cost, 6),
            "priced_calls": priced,
        }

    def write_summary(self, wall_seconds=None):
        """Log the summary event and return it as printable text.
        wall_seconds: the whole chat's clock time, if the caller measured it (model time is part of it)."""
        s = self.summary()
        if wall_seconds is not None:
            s["wall_seconds"] = round(wall_seconds, 1)
        self.event("summary", **s)
        lines = [
            f"[POD] chat summary ({self.path})",
            f"   model calls: {s['model_calls']} | latency total {s['total_latency_ms'] / 1000:.1f}s, "
            f"average {s['avg_latency_ms'] / 1000:.1f}s",
            f"   tokens: {s['input_tokens']} in, {s['output_tokens']} out, {s['thinking_tokens']} thinking",
            f"   ESTIMATED cost (list price; we run on the free tier): ${s['estimated_cost_usd']:.5f} "
            f"per this chat, ~${s['estimated_cost_usd'] * CHATS_PER_DAY:.2f}/day at {CHATS_PER_DAY:,} chats",
        ]
        if wall_seconds is not None:
            lines.insert(1, f"   chat time: {s['wall_seconds']:.1f}s (including the analyst's typing)")
        if s["priced_calls"] < s["model_calls"]:
            lines.append(f"   (cost covers {s['priced_calls']} of {s['model_calls']} calls: "
                         "no price for the other models)")
        return "\n".join(lines)
