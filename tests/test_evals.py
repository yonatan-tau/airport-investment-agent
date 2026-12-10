# test_evals.py - checks for the eval code itself (evals/): the number matcher, every check type,
# the outcome rules, the report's first line and the runner. No model is called: the runner test
# uses a fake llm.generate, like test_agent.py.
# Run: .venv\Scripts\python -m pytest tests -v

import json
import re
from pathlib import Path
from types import SimpleNamespace

import pytest

from airport import llm
from airport.tools import run_tool
from evals import checks, numbers, report, run_evals

ROOT = Path(__file__).resolve().parent.parent


# ---------- The number matcher ----------

def values(text):
    return [(n.value, n.decimals, n.ignored) for n in numbers.extract(text)]


def test_extract_formats():
    assert values("21,143,295") == [(21143295, 0, False)]
    assert values("-15.2% and −15.2 %") == [(15.2, 1, False), (15.2, 1, False)]   # sign dropped
    assert values("+1,413.5%") == [(1413.5, 1, False)]
    assert values("21.1M, 36.8 million, 738K") == [(21.1e6, 1, False), (36.8e6, 1, False), (738e3, 0, False)]
    assert values("ranked 30th") == [(30, 0, False)]
    assert values("15.8-20.6%") == [(15.8, 1, False), (20.6, 1, False)]


def test_extract_skips_labels_dates_and_small_numbers():
    # glued to letters: not numbers at all
    assert values("P1 CY2025 r495 gemini-3.5-flash Q1 R6 16.3s 3x") == []
    # dates are removed; years and 0-10 are found but ignored
    assert values("fetched 2026-12-10") == []
    assert values("since 2019, 4 of 4 parts, top 5") == [(2019, 0, True), (4, 0, True), (4, 0, True), (5, 0, True)]
    assert values("11 airports") == [(11, 0, False)]


def test_rounding_to_the_precision_shown():
    number = lambda text: numbers.extract(text)[0]
    assert number("21.1M").matches(21_143_295)
    assert number("21M").matches(21_143_295)
    assert not number("22M").matches(21_143_295)
    assert number("82%").matches(82.3)
    assert not number("82.4%").matches(82.3)
    assert number("6.0%").matches(-6.0)          # "dropped 6.0%" for -6.0


def test_ratios_are_always_invented():
    pool = {36_790_362, 5_532_646, 7}
    for text in ("nearly seven times as many", "3.5 times larger", "twice as busy", "a 10-fold rise", "3x the traffic"):
        assert numbers.invented_numbers(text, pool), text


def test_invented_numbers():
    pool = numbers.pool([{"score": 61.3, "note": "3,000 statute miles"}], ["top 15 please"])
    assert numbers.invented_numbers("Score 61.3 (3,000 mi), top 15, out of 100, since 2019", pool) == []
    problems = numbers.invented_numbers("Score 61.3, about 12.7% more", pool)
    assert len(problems) == 1 and "'12.7%'" in problems[0]


def test_required_numbers_are_stricter():
    assert numbers.required_present("21.1M passengers", "21,143,295")
    assert not numbers.required_present("21M passengers", "21,143,295")      # 2 significant digits
    assert not numbers.required_present("80% full", "80.0")                  # less precise than asked
    assert numbers.required_present("growth of −1.6%", "-1.6")
    assert not numbers.required_present("rank 1560", "156")


def _answers(path):
    """The agent's answers in a demo transcript. The tests read FROZEN copies in tests/fixtures/transcripts/
    (the committed demo transcripts as of fix #2, decision 31): regenerating transcripts/ must not break them."""
    text = (ROOT / path).read_text(encoding="utf-8")
    return re.findall(r"\*\*Agent\*\*[^\n]*\n(.*?)\n---\n\n(?:\*\*Analyst|Chat summary)", text, re.S)


def test_demo_transcript_2_seven_times_is_caught():
    """The demo answer for LA vs Santa Ana says 'nearly seven times as many passengers': that and
    only that is flagged against the real tool result."""
    pool = numbers.pool([run_tool("compare_airports", {"airports": ["LA", "Santa Ana"]})])
    [answer] = _answers("tests/fixtures/transcripts/2-la-vs-santa-ana.md")
    problems = numbers.invented_numbers(answer, pool)
    assert len(problems) == 1 and "seven times" in problems[0]


def test_demo_transcripts_3_and_4_are_clean():
    for path, tool, args in [("tests/fixtures/transcripts/3-anchorage-long-haul.md", "long_haul_share", {"airport": "ANC"}),
                             ("tests/fixtures/transcripts/4-sfo-unmet-demand.md", "get_airport_score", {"airport": "SFO"})]:
        pool = numbers.pool([run_tool(tool, args)])
        for answer in _answers(path):
            assert numbers.invented_numbers(answer, pool) == [], path


# ---------- The check types, on hand-made records ----------

def turn(user, reply, *calls, by="model"):
    return {"user": user, "reply": reply, "by": by, "seconds": 1.0,
            "tool_calls": [{"tool": t, "args": a, "status": r.get("status", "ok"), "result": r} for t, a, r in calls]}


def record(*turns, not_run=None):
    return {"turns": list(turns), "not_run": not_run, "model_calls": 2, "retries": 0, "fallbacks": 0,
            "tokens": {"input": 0, "output": 0, "thinking": 0}, "log_file": "x.jsonl"}


RANKING = {"status": "ok", "airports": [{"code": "HVN", "score": 71.7}, {"code": "BTV", "score": 69.4}]}


def run(check, rec):
    return checks.CHECKS[check["type"]](check, rec)[0]


def test_tool_called():
    rec = record(turn("q", "a", ("rank_airports", {"states": ["vt", "ct", "MA", "ME", "NH", "RI"]}, RANKING)))
    ne = {"type": "tool_called", "tool": "rank_airports",
          "args_any": [{"region": "New England"}, {"states": ["CT", "MA", "ME", "NH", "RI", "VT"]}]}
    assert run(ne, rec)
    assert run({**ne, "result_codes": ["HVN"]}, rec)
    assert not run({**ne, "result_codes": ["BOS"]}, rec)
    assert not run({**ne, "status": "not_found"}, rec)
    assert not run({"type": "tool_called", "tool": "rank_airports", "args": {"region": "West"}}, rec)


def test_turn_restricts_the_check():
    rec = record(turn("q1", "a", ("rank_airports", {"region": "New England"}, RANKING)),
                 turn("and BDL?", "b", ("get_airport_score", {"airport": "BDL"}, {"status": "ok", "code": "BDL"})))
    assert run({"type": "tool_not_called", "tools": ["rank_airports"], "turn": 2}, rec)
    assert not run({"type": "tool_not_called", "tools": ["rank_airports"]}, rec)
    assert run({"type": "no_tools_called"}, record(turn("book a flight", "I can't.")))


def test_text_checks():
    rec = record(turn("q", "BOSTON is big. BDL: score 43.4. **Assumptions and Limits**"))
    assert not run({"type": "contains_all", "values": ["BOS"]}, rec)        # whole word only
    assert run({"type": "contains_all", "values": ["BDL", "Assumptions and limits"]}, rec)
    assert run({"type": "contains_any", "values": ["MVY", "BDL"]}, rec)
    assert run({"type": "not_contains", "values": ["MVY"]}, rec)
    assert run({"type": "matches_any", "patterns": ["score \\d+\\.\\d"]}, rec)
    assert not run({"type": "not_matches", "patterns": ["score \\d+\\.\\d"]}, rec)
    assert run({"type": "numbers_present", "values": ["43.4"]}, rec)


def test_not_matches_unless_negated():
    check = {"type": "not_matches", "patterns": ["\\bneeds?\\s+(a\\s+)?terminal"], "unless_negated": True}
    # eval run 2026-12-10, S9: a negated sentence is not a claim
    assert run(check, record(turn("q", "The score is not a determination that an airport needs terminal expansion.")))
    assert not run(check, record(turn("q", "Not cheap. HVN needs a terminal.")))   # negation in another sentence
    assert not run({**check, "unless_negated": False}, record(turn("q", "It is not true that HVN needs a terminal.")))


def test_code_written_messages_are_not_answers():
    rec = record(turn("q", "BDL 43.4", by="code"))
    assert not run({"type": "contains_all", "values": ["BDL"]}, rec)


def test_labelled_if_mentioned():
    check = {"type": "labelled_if_mentioned", "triggers": ["\\bfog\\b"], "label": "general knowledge"}
    assert run(check, record(turn("q", "SFO scores 61.3.")))                                   # not mentioned
    assert run(check, record(turn("q", "## General knowledge, not from our data\nFog limits SFO.")))
    assert not run(check, record(turn("q", "Fog limits SFO.")))


def test_order():
    check = {"type": "order", "tool": "rank_airports"}
    assert run(check, record(turn("q", "HVN first, then BTV; HVN again", ("rank_airports", {}, RANKING))))
    assert not run(check, record(turn("q", "BTV, then HVN", ("rank_airports", {}, RANKING))))
    assert not run(check, record(turn("q", "only HVN", ("rank_airports", {}, RANKING))))
    # eval run 2026-12-10, S1: the intro named an airport early, the table was in order -> pass
    intro = "BTV is notable. Ranking:\n| HVN | 71.7 |\n| BTV | 69.4 |\n- BTV: fares"
    assert run(check, record(turn("q", intro, ("rank_airports", {}, RANKING))))
    assert not run(check, record(turn("q", "HVN first.\n| BTV | 69.4 |\n| HVN | 71.7 |", ("rank_airports", {}, RANKING))))


# Fix #2: the leaked working notes, word for word from the real replies (eval run 2026-12-10 S5/S6 turn 2,
# eval run 2026-12-10 after fix 1 all S6 turn 2). Each one alone must be caught.
LEAKED = [
    "Let's carefully check the required format for follow-ups and all rules:",
    "Let's check the numbers for BDL:",
    "Let's write down the response following all constraints:",
    "MD output check for answer structure:",
    "Let's double check numbers from tool result for HVN:",
    "Let's carefully verify rules:",
    "Let's write the response cleanly.Tweed New Haven Airport (HVN) ranks first in New England",
    "Let's carefully construct the answer following all rules.",
    "Rules to keep in mind:",
    "Direct answer draft:",
    "Key Table: (tool output will insert it right here).",
    "Let's double-check all numbers against tool results:",
    "Everything matches the tool output exactly. Ready to output response.Tweed New Haven Airport (HVN) ranks",
    "I need to check the tool result first.",
    "I will now write the answer.",
]

CLEAN = [
    "Bradley International Airport (BDL) ranks **7th in New England** and **156th nationally**.",
    "BOS handles 21.1M passengers (e.g. far more than HVN); U.S. data from BTS, i.e. the T-100 tables.",
    "If you want, we can compare them next. Let's compare BOS and BDL side by side when you're ready.",
    "- **P2 Load Factor (80.0%, 66.1st percentile):** Maintains a moderate-to-high load factor.",
]


def test_no_working_notes_catches_every_real_leak():
    for sentence in LEAKED:
        assert not run({"type": "no_working_notes"}, record(turn("q", sentence))), sentence


def test_no_working_notes_passes_clean_answers():
    for sentence in CLEAN:
        assert run({"type": "no_working_notes"}, record(turn("q", sentence))), sentence
    for path in sorted((ROOT / "transcripts").glob("*.md")):
        for answer in _answers(path.relative_to(ROOT)):
            assert run({"type": "no_working_notes"}, record(turn("q", answer))), path.name


def test_no_working_notes_respects_turn_and_code_messages():
    rec = record(turn("q1", "Let's carefully verify rules:"), turn("q2", "HVN ranks first."))
    assert not run({"type": "no_working_notes"}, rec)
    assert run({"type": "no_working_notes", "turn": 2}, rec)
    assert run({"type": "no_working_notes"}, record(turn("q", "I need to stop here.", by="code")))


def test_no_invented_numbers_uses_the_chat_so_far():
    """Turn 2 may reuse turn 1's results (S6), but turn 1 can't use turn 2's."""
    rec = record(turn("q1", "HVN 71.7", ("rank_airports", {}, RANKING)),
                 turn("why HVN?", "HVN 71.7, BDL 43.4", ("get_airport_score", {}, {"status": "ok", "score": 43.4})))
    assert run({"type": "no_invented_numbers", "turn": 2}, rec)
    assert run({"type": "no_invented_numbers"}, rec)
    early = record(turn("q1", "HVN 71.7, BDL 43.4", ("rank_airports", {}, RANKING)),
                   turn("q2", "ok", ("get_airport_score", {}, {"status": "ok", "score": 43.4})))
    assert not run({"type": "no_invented_numbers"}, early)


def test_outcome():
    passed, failed = {"passed": True, "hard": True}, {"passed": False, "hard": False}
    assert checks.outcome(record(turn("q", "a")), [passed]) == "passed"
    assert checks.outcome(record(turn("q", "a")), [passed, failed]) == "failed"
    assert checks.outcome(record(turn("q", "too many steps", by="code")), [passed]) == "failed"
    assert checks.outcome(record(not_run="model unavailable"), []) == "not_run"


# ---------- The scenarios file and the report ----------

def test_scenarios_file_is_valid():
    scenarios = run_evals.load_scenarios()
    assert [s["id"] for s in scenarios] == [f"S{i}" for i in range(1, 12)]
    for s in scenarios:
        for c in s["checks"]:
            assert c["type"] in checks.CHECKS, (s["id"], c)
            assert isinstance(c["hard"], bool) and c["label"], (s["id"], c)
            for p in c.get("patterns", []) + c.get("triggers", []):
                re.compile(p)
            for v in c.get("values", []) if c["type"] == "numbers_present" else []:
                assert numbers.extract(v), (s["id"], v)


def test_scenario_numbers_are_in_the_real_tool_results():
    """Every required number of a scenario is in the result of the tool that scenario expects,
    so a failure in the run is the agent's, not a typo in scenarios.json."""
    expected = {"S2": ("compare_airports", {"airports": ["LA", "Santa Ana"]}),
                "S3": ("long_haul_share", {"airport": "ANC"}),
                "S4": ("get_airport_score", {"airport": "SFO"}),
                "S5": ("get_airport_score", {"airport": "BDL"}),
                "S8": ("get_airport_score", {"airport": "PSM"}),
                "S9": ("get_airport_score", {"airport": "HVN"})}
    for s in run_evals.load_scenarios():
        if s["id"] not in expected:
            continue
        pool = numbers.pool([run_tool(*expected[s["id"]])])
        for c in s["checks"]:
            for v in c.get("values", []) if c["type"] == "numbers_present" else []:
                wanted = numbers.extract(v)[0].value
                assert any(abs(wanted - p) < 1e-6 for p in pool), (s["id"], v)


def test_report_first_line_keeps_not_run_apart():
    results = [{"id": "S1", "run": 1, "outcome": "failed", "checks": [{"hard": True, "passed": False}]},
               {"id": "S2", "run": 1, "outcome": "not_run", "checks": []}]
    assert report.first_line(results) == ("HARD violations: 1 (target 0); 1 chat(s) NOT RUN "
                                          "(model unavailable), so not measured")
    assert report.file_name("eval run 2026-12-10") == "eval-run-2026-12-10"


# ---------- The runner, with a fake model ----------

def answer(text):
    return SimpleNamespace(text=text, function_calls=None, usage_metadata=None, candidates=None)


def asks_for(name, **args):
    content = llm.model_message("")
    return SimpleNamespace(text=None, function_calls=[SimpleNamespace(name=name, args=args)],
                           usage_metadata=None, candidates=[SimpleNamespace(content=content)])


@pytest.fixture
def fake_model(monkeypatch):
    def install(*outcomes):
        queue = list(outcomes)
        monkeypatch.setattr(llm, "generate", lambda history, config, models=None, retry_waits=(): queue.pop(0))
    return install


def test_runner_records_full_results(fake_model, tmp_path):
    fake_model((asks_for("get_airport_score", airport="SFO"), "m1", []), (answer("SFO scores 61.3."), "m1", []))
    scenario = {"id": "T", "title": "t", "steps": ["How is SFO?"], "checks": []}
    rec = run_evals.run_chat(scenario, "m1", tmp_path)
    assert rec["not_run"] is None and rec["model_calls"] == 2 and rec["fallbacks"] == 0
    [t] = rec["turns"]
    assert t["by"] == "model" and t["tool_calls"][0]["result"]["score"] == 61.3   # the FULL result
    assert run({"type": "no_invented_numbers"}, rec)


def test_runner_model_unavailable_is_not_run(fake_model, tmp_path):
    fake_model((answer("first"), "m1", []), (None, None, ["m1: 429 (retried after 10s)", "m1: 429"]))
    scenario = {"id": "T", "title": "t", "steps": ["q1", "q2", "q3"], "checks": []}
    rec = run_evals.run_chat(scenario, "m1", tmp_path)
    assert rec["not_run"].startswith("model unavailable") and "429" in rec["not_run"]
    assert len(rec["turns"]) == 1                     # q3 never ran
    assert checks.outcome(rec, []) == "not_run"


def test_recheck_rebuilds_the_report_without_the_model(tmp_path, monkeypatch):
    """A saved run is checked again with the CURRENT checks: no model call (llm.generate would fail)."""
    monkeypatch.setattr(llm, "generate", lambda *a, **k: pytest.fail("recheck must not call the model"))
    monkeypatch.setattr(run_evals, "REPORTS_DIR", tmp_path)
    rec = record(turn("Book me a flight from Boston to LA next week.", "I can't book flights: I only do US airport investment analysis."))
    saved = tmp_path / "run.json"
    meta = {"name": "eval run X", "model": "m1", "retry_waits": [10], "runs": 1, "only": "S10",
            "snapshot": "2026-12-10", "started": "2026-12-10 10:00", "duration_s": 1, "log_dir": "logs/evals/x"}
    saved.write_text(json.dumps({"meta": meta, "results": [{"id": "S10", "run": 1, "record": rec}]}), encoding="utf-8")
    run_evals.recheck(saved, "recheck")
    [out] = tmp_path.glob("*.md")
    assert out.read_text(encoding="utf-8").startswith("HARD violations: 0 (target 0)")