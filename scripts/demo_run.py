# demo_run.py - runs the 4 example questions of the assignment (plus one follow-up) through the
# real agent and saves one markdown transcript per chat in transcripts/.
#   .venv\Scripts\python scripts\demo_run.py [--name "demo run 2026-12-10"]
#
# It drives chat.user_turn, the same function the CLI uses, so the transcripts show exactly what an
# analyst would see. This CALLS THE MODEL (about 2-3 calls per question). Each chat also gets its
# usual JSON-lines log in logs/.

import argparse
import sys
import time
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # so "airport" imports from scripts/

from airport import chat, data, llm, logs   # noqa: E402

OUT_DIR = Path(__file__).resolve().parent.parent / "transcripts"

# One list per chat. The follow-up "and BDL?" must be in the same chat as the New England question.
CHATS = {
    "1-new-england": ["Which airports in New England are strong candidates for terminal expansion?",
                      "and BDL?"],
    "2-la-vs-santa-ana": ["Compare LA and Santa Ana airport congestion levels."],
    "3-anchorage-long-haul": ["What is the percentage of long haul flights out of Anchorage airport?"],
    "4-sfo-unmet-demand": ["What is the unmet flight demand in SFO airport and why?"],
}


def run_chat(name, questions, run_name):
    log = logs.ChatLog()
    history, turns = [], []
    start = time.perf_counter()
    for question in questions:
        print(f"\nYou: {question}")
        calls_before = len(log.model_calls)
        out = chat.user_turn(history, question, log)
        models = sorted({c["model"] for c in log.model_calls[calls_before:]})
        turns.append((question, out, models))
    summary = log.write_summary(wall_seconds=time.perf_counter() - start)
    print(summary)

    lines = [f"# Transcript: {name}", "",
             f"- Run: **{run_name}** (`scripts/demo_run.py`)",
             f"- Snapshot: `data/`, fetched {data.load_snapshot().info.get('fetched_on')}",
             f"- Model order: {', '.join(llm.MODELS)} (fallback)",
             f"- Log: `logs/{log.path.name}` (not committed)", ""]
    for question, out, models in turns:
        lines += ["---", "", f"**Analyst:** {question}", ""]
        if out["tool_calls"]:
            lines.append("Tool calls (run in code):")
            lines += [f"- `{tool}({args})` -> {status}" for tool, args, status in out["tool_calls"]]
            lines.append("")
        answered_by = f" ({', '.join(models)})" if models else ""
        lines += [f"**Agent**{answered_by}:", "", out["reply"], ""]
    lines += ["---", "", "Chat summary:", "", "```", summary.replace(str(logs.LOG_DIR), "logs"), "```", ""]
    path = OUT_DIR / f"{name}.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[transcript: {path}]")


def main():
    parser = argparse.ArgumentParser(description="Run the example questions and save transcripts.")
    parser.add_argument("--name", default=f"demo run {date.today():%Y-%m-%d}", help="The run's name.")
    args = parser.parse_args()
    OUT_DIR.mkdir(exist_ok=True)
    for name, questions in CHATS.items():
        run_chat(name, questions, args.name)


if __name__ == "__main__":
    main()
