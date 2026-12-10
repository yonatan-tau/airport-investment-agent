# run_evals.py - replay the test scenarios (evals/scenarios.json) against the real agent.
# Run from the project root:
#   .venv\Scripts\python -m evals.run_evals                         every scenario, once
#   .venv\Scripts\python -m evals.run_evals --only S1,S5            just these
#   .venv\Scripts\python -m evals.run_evals --runs 3                each 3 times (the model is not deterministic)
#   .venv\Scripts\python -m evals.run_evals --name "eval run 2026-12-10"   the report's name
#
# How one scenario runs: a fresh history -> each analyst text goes through chat.user_turn, the SAME
# function the CLI uses -> the code checks (checks.py) read what happened. No LLM judge (decision 8).
#
# Rate limits: the agent model is pinned to ONE model (switching mid-test would change what is
# measured). On 429/503 llm.generate waits and retries that same model. If it still fails, the
# chat is "not_run" (our quota), never "failed" (the agent).
# Lighter than ..\medipoint-agent\evals\run_evals.py: no session, no y/n confirmations, no judge.

import argparse
import json
import sys
import time
from datetime import date, datetime
from pathlib import Path

from airport import agent, chat, data, llm, logs

from evals import checks, report

EVALS_DIR = Path(__file__).resolve().parent
SCENARIOS_FILE = EVALS_DIR / "scenarios.json"
REPORTS_DIR = EVALS_DIR / "reports"
RESULTS_DIR = EVALS_DIR / "results"   # raw records of every run, for --recheck (gitignored: large)
LOG_ROOT = logs.LOG_DIR / "evals"

DEFAULT_MODEL = llm.MODELS[0]   # the first choice in production
RETRY_WAITS = (10, 30, 60)      # seconds before each retry of the SAME model on 429/503
CALLS_PER_TURN = 2.3            # demo run 2026-12-10: about 2 model calls per turn (tool, answer)


def load_scenarios(only=None):
    scenarios = json.loads(SCENARIOS_FILE.read_text(encoding="utf-8"))["scenarios"]
    if only:
        wanted = [x.strip().upper() for x in only.split(",") if x.strip()]
        unknown = set(wanted) - {s["id"] for s in scenarios}
        if unknown:
            sys.exit(f"Unknown scenario id(s): {', '.join(sorted(unknown))}")
        scenarios = [s for s in scenarios if s["id"] in wanted]
    return scenarios


class Spy:
    """Wraps agent.run_tool for one chat to record each tool call's FULL result (user_turn only
    returns name, arguments and status; the number check needs the numbers the tools gave).
    It changes nothing the agent sees, and puts the real function back afterwards."""

    def __init__(self):
        self.calls = []

    def __enter__(self):
        self._run_tool = agent.run_tool

        def run_tool(name, args, *rest):
            result = self._run_tool(name, args, *rest)
            self.calls.append({"tool": name, "args": dict(args), "status": result.get("status", "ok"),
                               "result": result})
            return result

        agent.run_tool = run_tool
        return self

    def __exit__(self, *exc):
        agent.run_tool = self._run_tool


def _model_errors(log):
    """Why the model calls of this chat failed, from its log file (e.g. "all models failed: m: 429")."""
    events = [json.loads(line) for line in log.path.read_text(encoding="utf-8").splitlines()]
    return [e["details"].get("message", "") for e in events
            if e["event"] == "error" and e["details"].get("where") == "model_call"]


def run_chat(scenario, model, log_dir):
    """Play one scenario once. Returns the record the checks read (see checks.py)."""
    log = logs.ChatLog(log_dir)
    history, turns, not_run = [], [], None
    with Spy() as spy:
        for text in scenario["steps"]:
            print(f"\nAnalyst: {text}")
            calls_before, waited, start = len(spy.calls), llm.WAITED_SECONDS, time.perf_counter()
            out = chat.user_turn(history, text, log, models=[model], retry_waits=RETRY_WAITS)
            seconds = time.perf_counter() - start - (llm.WAITED_SECONDS - waited)   # without our waits
            if not out["ok"] and out["reply"] in (llm.BUSY_MESSAGE, llm.ERROR_MESSAGE):
                not_run = "model unavailable: " + "; ".join(_model_errors(log)[-1:])
                break   # the rest of the chat can't be measured
            turns.append({"user": text, "reply": out["reply"], "by": "model" if out["ok"] else "code",
                          "tool_calls": spy.calls[calls_before:], "seconds": round(seconds, 1)})

    log.write_summary()
    calls = log.model_calls
    return {
        "turns": turns,
        "not_run": not_run,
        "model_calls": len(calls),
        "retries": sum(len(c.get("fallbacks", [])) for c in calls),
        "fallbacks": sum(1 for c in calls if c.get("model") != model),
        "tokens": {"input": sum(c.get("input_tokens", 0) for c in calls),
                   "output": sum(c.get("output_tokens", 0) for c in calls),
                   "thinking": sum(c.get("thinking_tokens", 0) for c in calls)},
        "log_file": log.path.name,
    }


def evaluate(scenario, run_number, model, log_dir):
    print(f"\n========== {scenario['id']} (run {run_number}): {scenario['title']} ==========")
    record = run_chat(scenario, model, log_dir)
    return judge_record(scenario, run_number, record)


def judge_record(scenario, run_number, record):
    """Run the code checks on one recorded chat (fresh, or reloaded by --recheck)."""
    result = {"id": scenario["id"], "run": run_number, "record": record, "checks": []}
    if not record["not_run"]:
        result["checks"] = checks.run_checks(scenario, record)
    result["outcome"] = checks.outcome(record, result["checks"])
    result["reason"] = record["not_run"]
    print(f"   -> {result['outcome'].upper()}" + (f": {record['not_run']}" if record["not_run"] else ""))
    for c in result["checks"]:
        if not c["passed"]:
            print(f"      x {'HARD' if c['hard'] else 'soft'} {c['label']}: {c['detail']}")
    return result


def main():
    parser = argparse.ArgumentParser(description="Run the airport agent's scenario evals (calls the model).")
    parser.add_argument("--runs", type=int, default=1, help="how many times to run each scenario (default 1)")
    parser.add_argument("--only", help="comma-separated scenario ids, e.g. S1,S5")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"agent model (default {DEFAULT_MODEL})")
    parser.add_argument("--name", default=f"eval run {date.today():%Y-%m-%d}", help="the run's name")
    parser.add_argument("--recheck", metavar="RESULTS_JSON",
                        help="no model calls: re-run the checks on a saved run (evals/results/*.json) "
                             "and write a new report, e.g. after fixing a check")
    args = parser.parse_args()

    if args.recheck:
        recheck(Path(args.recheck), args.name)
        return
    scenarios = load_scenarios(args.only)
    turns = sum(len(s["steps"]) for s in scenarios) * args.runs
    print(f"[EVAL] {len(scenarios)} scenario(s) x {args.runs} run(s), agent model {args.model}")
    print(f"[EVAL] estimated model calls: ~{round(turns * CALLS_PER_TURN)} "
          f"(between {turns} and {turns * agent.MAX_STEPS}; {turns} analyst turns)")

    started = datetime.now()
    log_dir = LOG_ROOT / f"{started:%Y%m%d-%H%M%S}"
    results = [evaluate(s, run, args.model, log_dir)
               for run in range(1, args.runs + 1) for s in scenarios]

    meta = {"name": args.name, "model": args.model, "retry_waits": list(RETRY_WAITS), "runs": args.runs,
            "only": args.only, "snapshot": data.load_snapshot().info.get("fetched_on"),
            "started": f"{started:%Y-%m-%d %H:%M}",
            "duration_s": round((datetime.now() - started).total_seconds()),
            # relative to the project: an absolute path would put the local user name in the report
            "log_dir": log_dir.relative_to(logs.LOG_DIR.parent).as_posix()}
    path = report.write(REPORTS_DIR, results, scenarios, meta)
    RESULTS_DIR.mkdir(exist_ok=True)
    saved = RESULTS_DIR / f"{path.stem}.json"
    saved.write_text(json.dumps({"meta": meta, "results": results}, indent=1, ensure_ascii=False, default=str),
                     encoding="utf-8")
    print(f"\n[EVAL] report: {path}\n[EVAL] records: {saved}")
    print(report.first_line(results))


def recheck(path, name):
    """Re-run the checks of evals/scenarios.json on the chats saved in `path`. No model calls."""
    saved = json.loads(path.read_text(encoding="utf-8"))
    by_id = {s["id"]: s for s in load_scenarios()}
    results = [judge_record(by_id[r["id"]], r["run"], r["record"]) for r in saved["results"]]
    scenarios = [by_id[i] for i in dict.fromkeys(r["id"] for r in results)]
    meta = {**saved["meta"], "name": name, "rechecked": f"{datetime.now():%Y-%m-%d %H:%M}"}
    out = report.write(REPORTS_DIR, results, scenarios, meta)
    print(f"[EVAL] report: {out}\n{report.first_line(results)}")


if __name__ == "__main__":
    main()
