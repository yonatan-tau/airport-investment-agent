# report.py - write one eval run as evals/reports/<run-name>.md (committed: README numbers cite it).
#
# Line 1 is the number that matters most: HARD violations (target 0), with the chats that were
# NOT RUN (model unavailable) counted apart, never as failures. Then: per scenario, every check,
# speed and model calls per chat, the failures, and every transcript (for the SOFT checks a person reads).

import re
import statistics


def hard_violations(results):
    """(scenario id, run, check) for every failed HARD check of a chat that ran."""
    return [(r["id"], r["run"], c) for r in results if r["outcome"] != "not_run"
            for c in r["checks"] if c["hard"] and not c["passed"]]


def first_line(results):
    line = f"HARD violations: {len(hard_violations(results))} (target 0)"
    not_run = sum(1 for r in results if r["outcome"] == "not_run")
    if not_run:
        line += f"; {not_run} chat(s) NOT RUN (model unavailable), so not measured"
    return line


def _cell(text):
    """Text safe inside a markdown table cell."""
    return str(text).replace("|", "\\|").replace("\n", " ")


def _rate(passed, measured):
    return f"{passed / measured:.0%}" if measured else "-"


def _transcript(r):
    lines = []
    for number, turn in enumerate(r["record"]["turns"], 1):
        lines += [f"**Analyst (turn {number}):** {turn['user']}", ""]
        calls = [f"`{c['tool']}({c['args']})` -> {c['status']}" for c in turn["tool_calls"]]
        lines += [f"Tool calls: {', '.join(calls) or 'none'}", ""]
        by = "Agent" if turn["by"] == "model" else "Code message (no model answer)"
        lines += [f"**{by}** ({turn['seconds']} s):", "", turn["reply"], ""]
    return lines


def build(results, scenarios, meta):
    md = [first_line(results), "", f"# Eval report: {meta['name']}", "",
          f"- Agent model: `{meta['model']}` (pinned: on 429/503 it waits {meta['retry_waits']} s and retries "
          "the same model, never switches)",
          f"- Runs per scenario: {meta['runs']}" + (f" | only: {meta['only']}" if meta["only"] else ""),
          f"- Snapshot: `data/`, fetched {meta['snapshot']}",
          f"- Started {meta['started']}, duration {meta['duration_s']} s | logs: `{meta['log_dir']}` (not committed)",
          "- Checks: code only, no LLM judge (decision 8). HARD/SOFT as in docs/scenarios.md. Numbers: "
          "decision 25 (a tool value rounded to the precision shown; ratios always flagged)."]
    if meta.get("rechecked"):
        md.append(f"- Checks re-run on {meta['rechecked']} on the saved chats (`--recheck`, no model calls), "
                  "after fixes to the checks themselves; the agent's answers are the original ones.")
    md += [""]

    # --- Per scenario
    measured = [r for r in results if r["outcome"] != "not_run"]
    passed = sum(r["outcome"] == "passed" for r in measured)
    md += ["## Per scenario", "",
           f"**{passed} of {len(measured)} chats passed every check** "
           f"({sum(r['outcome'] == 'not_run' for r in results)} not run, not counted).", "",
           "| Scenario | Title | Passed | Failed | Not run | HARD failed | SOFT failed | Pass rate |",
           "|---|---|---|---|---|---|---|---|"]
    for s in scenarios:
        runs = [r for r in results if r["id"] == s["id"]]
        n = {k: sum(r["outcome"] == k for r in runs) for k in ("passed", "failed", "not_run")}
        hard = sum(1 for r in runs if r["outcome"] != "not_run" for c in r["checks"] if c["hard"] and not c["passed"])
        soft = sum(1 for r in runs if r["outcome"] != "not_run" for c in r["checks"] if not c["hard"] and not c["passed"])
        md.append(f"| {s['id']} | {_cell(s['title'])} | {n['passed']} | {n['failed']} | {n['not_run']} "
                  f"| {hard} | {soft} | {_rate(n['passed'], n['passed'] + n['failed'])} |")

    # --- Every check
    md += ["", "## Every check", "", "| Scenario | Run | Check | Type | Result | Detail |", "|---|---|---|---|---|---|"]
    for r in results:
        if r["outcome"] == "not_run":
            md.append(f"| {r['id']} | {r['run']} | (not run) | - | NOT RUN | {_cell(r['reason'])} |")
            continue
        for c in r["checks"]:
            result = "pass" if c["passed"] else ("**FAIL**" if c["hard"] else "fail")
            md.append(f"| {r['id']} | {r['run']} | {_cell(c['label'])} | {'HARD' if c['hard'] else 'SOFT'} "
                      f"| {result} | {_cell(c['detail'])} |")

    # --- Speed and model calls
    seconds = [t["seconds"] for r in measured for t in r["record"]["turns"]]
    md += ["", "## Speed and model calls", ""]
    if seconds:
        md += [f"- Response time per analyst turn (without rate-limit waits): median "
               f"{statistics.median(seconds):.1f} s, max {max(seconds):.1f} s, over {len(seconds)} turns."]
    calls = [r["record"]["model_calls"] for r in measured]
    if calls:
        md += [f"- Model calls per chat: {sum(calls) / len(calls):.1f} on average, {sum(calls)} in all."]
    md += ["", "| Scenario | Run | Outcome | Turns | Model calls | Retries (same model) | Fallbacks (other model) "
               "| Turn s median | Turn s max | Tokens in / out / thinking |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        rec = r["record"]
        turn_s = [t["seconds"] for t in rec["turns"]]
        md.append(f"| {r['id']} | {r['run']} | {r['outcome']} | {len(rec['turns'])} | {rec['model_calls']} "
                  f"| {rec['retries']} | {rec['fallbacks']} "
                  f"| {statistics.median(turn_s) if turn_s else 0:.1f} | {max(turn_s, default=0):.1f} "
                  f"| {rec['tokens']['input']} / {rec['tokens']['output']} / {rec['tokens']['thinking']} |")

    # --- Failures and not run
    md += ["", "## Failures", ""]
    failed = [r for r in results if r["outcome"] == "failed"]
    if not failed:
        md += ["None.", ""]
    for r in failed:
        md.append(f"- **{r['id']} run {r['run']}**:")
        md += [f"  - {'HARD' if c['hard'] else 'SOFT'} {c['label']}: {c['detail']}" for c in r["checks"] if not c["passed"]]
        md += [f"  - turn {i}: no model answer ({t['reply']})"
               for i, t in enumerate(r["record"]["turns"], 1) if t["by"] != "model"]
    not_run = [r for r in results if r["outcome"] == "not_run"]
    if not_run:
        md += ["", "## Not run", ""] + [f"- {r['id']} run {r['run']}: {r['reason']}" for r in not_run]

    # --- Matcher limits, then every transcript
    md += ["", "## Limits of these checks", "",
           "- A number the model computed can still match an unrelated tool value by chance; units are not "
           "compared (a % can match a percentile); signs are ignored.",
           "- Text checks are simple patterns: a SOFT pass means the wording was found, not that the "
           "reasoning is right. A person reads the transcripts below for the rest.", "",
           "## Transcripts", ""]
    for r in results:
        md += [f"### {r['id']} run {r['run']}: {r['outcome']}", ""] + _transcript(r) + ["---", ""]
    return "\n".join(md) + "\n"


def file_name(name):
    """'eval run 2026-12-10' -> 'eval-run-2026-12-10'."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def write(folder, results, scenarios, meta):
    """Write <folder>/<run name>.md, never over an earlier report (adds -2, -3...). Returns the path."""
    folder.mkdir(parents=True, exist_ok=True)
    base = file_name(meta["name"])
    path, n = folder / f"{base}.md", 1
    while path.exists():
        n += 1
        path = folder / f"{base}-{n}.md"
    path.write_text(build(results, scenarios, meta), encoding="utf-8", newline="\n")   # LF, also on Windows
    return path
