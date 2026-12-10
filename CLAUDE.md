# CLAUDE.md

This file provides guidance to Claude Code when working with code in this repository.

## Project purpose

Take-home assignment (24 hours) for Wonderful: an Airport Investment Intelligence Agent for a
firm that invests in US airport modernization. Analysts chat with it to find airports where
renovation/expansion is most promising, based on growth in flights and passengers. It ranks and
compares airports with a deterministic score computed in code, explains its reasoning, supports
follow-up questions, and states assumptions, uncertainty and scope. Instructions:
docs/assignment.md. Decisions: docs/decisions.md. Data sources: docs/data_check.md.
Built by hand with **no agent frameworks**, so every part can be explained in the presentation:
don't introduce LangChain/ADK/etc.; prefer plain, readable Python with explanatory comments.
Reference projects (read-only; never modify them): ..\medipoint-agent and ..\selent-support-agent.

Current state: project setup done. Data check finished (docs/data_check.md, scripts in `scripts/`, downloads in `data/raw/`, gitignored). All decisions recorded (docs/decisions.md). `airport/llm.py` and `airport/logs.py` adapted from medipoint, with tests. Data snapshot built (`scripts/fetch_data.py`, fetched 2026-12-10, committed in `data/`) with its loader `airport/data.py` and tests. Scoring spec (`docs/spec.md`) and 11 test scenarios (`docs/scenarios.md`) written before the code. Scoring built (`airport/scoring.py`, tests; real values in docs/scenarios.md, "scoring run 2026-12-10"). Agent built: tools, agent loop, CLI chat, tests (decisions 21–24); first real run = "demo run 2026-12-10", transcripts in `transcripts/`. Evals built (`evals/`, decisions 25–27, tests); first real run = "eval run 2026-12-10" (`evals/reports/`), measured only, system prompt unchanged. Fix #1 of 2 (decision 28): tools build a `key_table`, `chat.py` always inserts it after the direct answer; measured in "eval run 2026-12-10 before fix 1" / "after fix 1" / "after fix 1 all". Fix #2 of 2 (decisions 29–30): check `no_working_notes` on all 11 scenarios; `llm.answer_text` shows only the last text part (the model's working notes came as an earlier part); measured in "eval run 2026-12-10 before fix 2" / "after fix 2" / "after fix 2 all". Feature freeze after fix #2. DESIGN.md written (decisions 32–34: short, TL;DR at the top, links to the docs for depth). README.md written (decision 35: says the code was written with Claude Code). Lazy Gemini client (decision 36, the one change allowed in the freeze: a fresh clone without `.env` crashed at import); real-key check = "smoke test after decision 36" (`evals/reports/`). Repo pushed to https://github.com/yonatan-tau/airport-investment-agent (decision 37). DESIGN.md diagram replaced by a concept diagram, model vs code (decision 38). Next: the zip and the Ashby notes.

## Working rules

- The user is learning. Before changing code, explain the plan in plain language; after, summarize what changed and why.
- For changes that touch more than one file, propose a plan and wait for approval. Work in small steps.
- Start every plan with a summary of at most 5 bullets in plain English, then the details.
- For every significant decision, present 2 options with their trade-off and a recommendation, and let the user decide. Record the decision and the user's one-line reason in docs/decisions.md.
- After each task, end with what was built and why in 2 lines, and wait for the user before starting the next task.
- Every number in the README, DESIGN.md or the demo script must come from a real run; name the run.
- Never read, print or log .env or any secret, and never hardcode API keys.
- Before any commit: run the relevant code, show git diff, and ask before committing. Never push without asking.
- Stage files by name, never git add .
- Work directly on main unless asked to create a branch.
- On PowerShell, write the commit message to a file and use `git commit -F <file>`: quotes inside `-m` break.
- Environment: Windows and PowerShell; use the project venv (.venv\Scripts\python).

## Commands

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env   # then set the API key
```

- Code tests (no model calls): `python -m pytest tests -v` (use `python -m pytest`, not bare `pytest`).
- Dependencies are **pinned to exact versions** in `requirements.txt`. When upgrading, change the pin on purpose and re-test.

## Architecture

The guiding principle: **the model understands the question and explains; the code fetches the
data and computes every score and ranking.** The model never does arithmetic and only uses
numbers returned by tools.

| File | Role |
|---|---|
| `airport/llm.py` | **The only file that imports `google.genai`.** `get_client()` creates the client on the first model call, not at import (decision 36); with no `GEMINI_API_KEY`, `generate` returns the failure "no API key" and `failure_message` shows `NO_KEY_MESSAGE`, the CLI then ends cleanly. Chat-model fallback (`MODELS`), `generate(history, config, models, retry_waits)` (chat: no waits, next model; evals: one model, wait and retry on 429/503, waits added to `WAITED_SECONDS`; network errors count as failures, never crash), `failure_message(failures)` (`BUSY_MESSAGE` when every failure was 429/503, else `ERROR_MESSAGE`), `make_config`, message helpers, `answer_text(response)` → (last non-thought text part, dropped chars) (decision 30), `describe_parts(response)` (part layout for the `model_call` log). Adapted from medipoint without `embed`/`judge`. |
| `airport/logs.py` | `ChatLog(folder)`: one JSON-lines file per chat in `logs/` (gitignored), events `user_message`, `agent_message`, `model_call`, `tool_call`, `error`, `summary`; `summary()` / `write_summary()` with an estimated cost (`PRICES_PER_1M_USD`, `CHATS_PER_DAY`). No masking: there is no personal data. |
| `scripts/fetch_data.py` | Builds the snapshot: Socrata API calls (r495, 4 international T-100 tables, airfare) + FAA/OurAirports downloads, one request at a time with retries; raw answers in `data/raw/` (gitignored, `--use-cache` rebuilds from them, byte-identical). Writes `data/airports.csv`, `traffic_monthly.csv`, `international_routes.csv`, `airfare_markets.csv`, `snapshot_info.json` (committed, about 3.5 MB). `check()` fails loudly before writing (BOS/LAX/SFO/SNA/ANC vs FAA within 2%, ≥20 New England airports, no seats < passengers in scope, complete months, ANC long haul ≥90% …). |
| `airport/data.py` | `load_snapshot(folder)` → `Snapshot` (airports by code, monthly, yearly, international_routes with `is_cargo`, airfare_markets, info). Yearly load factor = sum passengers / sum seats; international = total − domestic. No network, no scoring. |
| `airport/scoring.py` | The Capacity Pressure Score exactly as docs/spec.md: 4 parts, percentiles, score with "N of 4", national + regional rank, `airport_score`, `rank_airports`, `compare_airports`, `long_haul_share` (with range), `trend_2026`, floor, not-found with suggestions, LA → LAX. Returns plain dicts with periods and sources; percentages already in percent; CY2025 passengers next to every score. No model calls. |
| `airport/tools.py` | 4 tools over scoring.py (`rank_airports`, `get_airport_score`, `compare_airports`, `long_haul_share`): schemas as plain dicts, `TOOL_FUNCTIONS`, `ALLOWED_ARGS`. `run_tool(name, args, snap=None)` never raises; rejects unknown/missing/wrong-type arguments (a whole float like 10.0 is accepted as an int); adds `periods`, `sources`, `snapshot` to every result (R4); `clean()` makes results JSON-safe. `key_table(name, result)` (decision 28): a markdown table of the key numbers for `get_airport_score`, `compare_airports`, `long_haul_share` (only formatting, no arithmetic); none for `rank_airports`, errors, not_found, out_of_scope. |
| `airport/agent.py` | `SYSTEM_PROMPT` (soft rules R6–R12, method summary, place names, fixed answer sections), `MAX_STEPS = 8`, `run_agent_turn(history, log, models, retry_waits)` → `TurnResult` (response, tool_calls, key_tables, failures, error = None / "model" / "max_steps"). |
| `airport/chat.py` | `user_turn(history, text, log, models, retry_waits)` → `{"reply", "ok", "tool_calls"}`, no `input()` (the demo and the evals reuse it); a failed turn is undone and shows `llm.failure_message` (busy) or the max-steps message. `insert_key_tables` ALWAYS puts the turn's key tables after the first non-heading paragraph (decision 28); the reply with the table is what goes into the history. The answer comes from `llm.answer_text` (decision 30), the dropped notes length is logged as `dropped_notes_chars`. CLI: `python -m airport.chat`; Ctrl+C ends cleanly; the summary (calls, chat time, tokens, cost) prints on every exit. |
| `scripts/demo_run.py` | Runs the 4 example questions + "and BDL?" through `user_turn` and writes `transcripts/*.md` (committed). Calls the model. |
| `scripts/check_*.py`, `socrata_query.py`, `peek_excel.py`, `sanity_numbers.py` | The data-check scripts (docs/data_check.md). Not used by the agent. |
| `evals/` | Scenario evals, lighter than medipoint's, no judge (decision 8). `scenarios.json`: the 11 scenarios of docs/scenarios.md, each check HARD/SOFT. `numbers.py`: number extraction + matching (decision 25: tool value rounded to the precision shown; ratios always flagged; required numbers need the scenario's precision or 3+ significant digits). `checks.py`: check types (incl. `no_working_notes`, `NOTES_PATTERNS`, decision 29), `run_checks`, `outcome` (not_run = model unavailable). `run_evals.py`: `python -m evals.run_evals [--runs N] [--only S1,S2] [--model M] [--name ...]`, reuses `chat.user_turn` with one pinned model and waits (10, 30, 60), a Spy on `agent.run_tool` keeps full results. `report.py`: `evals/reports/<run-name>.md` (committed), line 1 = HARD violations. Raw chats saved to `evals/results/<run-name>.json` (gitignored); `--recheck <json>` re-runs the checks on them without the model (after fixing a check). Calls the model, except `--recheck`. |
| `tests/` | Pytest code checks, no model calls: `test_llm.py` (fake client: fallback, retries, busy message), `test_logs.py`, `test_data.py` (tiny fixture in `tests/fixtures/snapshot/` + a smoke test on the committed `data/`), `test_scoring.py` (hand-computed in-memory snapshot + a smoke test against the spec values), `test_tools.py` (bad calls, R4 context, JSON-safe, scenario values), `test_agent.py` (fake `llm.generate`: tool loop, max steps, busy message, Ctrl+C), `test_evals.py` (number matcher incl. the demo transcripts, every check type, scenario numbers vs real tool results, runner with a fake model). |

- Anything that calls the model belongs in `llm.py`.
