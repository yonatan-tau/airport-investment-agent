# Airport Investment Intelligence Agent

A chat agent for analysts at a firm that invests in US airport modernization. It finds airports
where renovation or expansion looks most promising, ranking and comparing them by a Capacity
Pressure Score that is computed in code from public BTS/DOT/FAA data, and it explains why.

How it works and what it can't do: [DESIGN.md](DESIGN.md) (start with its TL;DR).

## Quick start

Tested on Windows PowerShell with Python 3.14.10.

```powershell
git clone https://github.com/yonatan-tau/airport-investment-agent.git airport-investment-agent
cd airport-investment-agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env                # macOS/Linux: cp .env.example .env
```

Put your Gemini API key in `.env` (`GEMINI_API_KEY=...`). The code reads it with `python-dotenv`;
setting `GEMINI_API_KEY` as an environment variable works too. Never commit `.env` (it is in
`.gitignore`). Then start the chat:

```powershell
python -m airport.chat
```

Type `exit` or press Ctrl+C to end. On exit it prints the chat's model calls, tokens and
estimated cost. Each chat is logged to `logs/` (not committed).

**Quota:** the Gemini free tier has very small daily limits: one full eval pass did not fit in it.
We ran the evals on the paid tier ([decision 27](docs/decisions.md)).

## Try these

The 4 questions from the assignment, then one follow-up:

1. Which airports in New England are strong candidates for terminal expansion?
2. Compare LA and Santa Ana airport congestion levels.
3. What is the percentage of long haul flights out of Anchorage airport?
4. What is the unmet flight demand in SFO airport and why?
5. After question 1: `and BDL?`

## No API key?

Read the real chats in [transcripts/](transcripts/) (**demo run 2026-12-10 final**,
`gemini-3.5-flash`): the 4 questions above, with the "and BDL?" follow-up in the New England one.
Each shows which tools were called and the full answer.

Note: the SFO transcript contains one number the model computed itself, "top 15%" (100 − 85.4),
instead of only using tool numbers. The evals' `no_invented_numbers` check flags it (see
[docs/decisions.md](docs/decisions.md), decision 31 and DESIGN.md).

## Tests and evals

Code tests, no model calls, no API key needed:

```powershell
python -m pytest tests -v
```

Scenario evals (11 scenarios from [docs/scenarios.md](docs/scenarios.md), code-only checks, calls
the model, needs the key):

```powershell
python -m evals.run_evals                     # all 11 once
python -m evals.run_evals --only S1,S5        # just these
```

One full run (**eval run 2026-12-10 after fix 2 all**): 25 model calls, 191 s, 10 of 11 chats
passed every check. Estimated cost about **$0.46** per full run: the report's token counts (94,668
in, 35,073 out incl. thinking) at the paid-tier list prices in `airport/logs.py`. The report
itself lists tokens, not dollars. Reports go to [evals/reports/](evals/reports/).

Refreshing the data (optional, needs network): `python scripts/fetch_data.py` rebuilds the
committed snapshot in `data/` (fetched 2026-12-10) and fails loudly if its checks don't pass.
Without it, the agent uses the committed snapshot and makes no data requests.

## How this was built

I planned the work, made the design decisions ([docs/decisions.md](docs/decisions.md)) and
reviewed every step; the code was written with Claude Code. No agent frameworks: plain Python
and the `google-genai` SDK.

## Repo map

| Path | What it is |
|---|---|
| `airport/` | The agent: data loader, scoring, tools, agent loop, CLI chat, the only Gemini calls (`llm.py`), logs |
| `data/` | The committed data snapshot (CSV + `snapshot_info.json`) |
| `docs/` | Assignment, decisions, scoring spec, test scenarios, data check |
| `evals/` | Scenario evals: scenarios, checks, runner, reports |
| `scripts/` | `fetch_data.py` (builds `data/`), `demo_run.py` (writes `transcripts/`), data-check scripts |
| `tests/` | Pytest code tests (no model calls) |
| `transcripts/` | Real chats from the demo run |
| `DESIGN.md` | Short design document |
| `CLAUDE.md` | Instructions for Claude Code in this repo |
| `requirements.txt` | Exact pinned dependencies |
| `.env.example` | Template for `.env` (no real key) |
| `.claude/` | Claude Code project settings |
