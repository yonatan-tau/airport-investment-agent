# Decisions

Each entry: the decision, the options, what was chosen, and why.

## Decided

### 4. Model provider
- **Options:** A) Gemini only, with fallback across Gemini models. B) Groq (fast open models) instead of or alongside Gemini.
- **Chosen:** A) Gemini only, falling back across several Gemini models.
- **Why:** "For a one-day prototype the extra integration isn't worth it; I accept the risk of Gemini-wide overloads I saw in testing. Groq is the first upgrade if time allows."

### 5. Chat interface
- **Options:** A) CLI only. B) CLI first, then a thin web page.
- **Chosen:** B) CLI first; a thin Streamlit page at the end, only if the core is done. No voice.
- **Why:** the CLI reuses proven code and gets a working agent early. The web page is polish and comes only after the core works.

### 6. Submission format
- **Options:** A) a zip uploaded to Ashby, plus a GitHub link and transcripts. B) only a GitHub link.
- **Chosen:** A) a zip uploaded to Ashby, a GitHub link in the notes, and 2–3 real chat transcripts.
- **Why:** the form asks for file uploads. The transcripts show the agent working without needing an API key.

### 8. Evals
- **Options:** A) about 10 scenarios, code checks only. B) the full reference harness with an LLM judge.
- **Chosen:** A) about 10 scenarios, code checks only, no judge.
- **Why:** this covers the 4 example questions and their follow-ups without spending hours or model quota on a judge.

### 1. Data access
- **Options:** A) live API calls during the chat. B) a script calls the public APIs and saves a snapshot; the agent reads the snapshot.
- **Chosen:** B) `scripts/fetch_data.py` (built later) calls the public APIs and saves a snapshot; the agent reads only the snapshot.
- **Why:** the data updates monthly, so live calls during the chat add nothing new, only latency and failure risk (we saw a connection reset during the data check).

### 2. Main dataset
- **Options:** A) domestic T-100 + On-Time from BTS TranStats. B) `r495-tyji` (T-100 by origin airport, via the Socrata API) as the backbone, plus supporting sources.
- **Chosen:** B) `r495-tyji` (domestic + total T-100 by origin airport, API) as the backbone, plus international T-100 (API), the Consumer Airfare Report (API), the FAA enplanement files and OurAirports.
- **Why:** TranStats is blocked from my network and from a mobile hotspot (probably blocked outside the US; a hypothesis, not verified). So there is no delay/on-time data. See docs/data_check.md.

### 3. Score
- **Options:** A) one composite score with fixed weights and every part shown. B) separate metrics only, no composite.
- **Chosen:** A) one composite **"Capacity Pressure Score"** with **equal weights**, each part shown separately. The parts:
  - passenger growth vs 2019
  - load factor
  - seats growing slower than passengers
  - fare premium vs distance (where available)
- Size is a filter, not part of the score.
- Comparisons return the full score **and** all its parts side by side.
- There is **no separate "congestion score"**. Flights and passengers measure size, not congestion; real congestion needs capacity or delay data, which we don't have. The agent must say that it measures **demand pressure, not congestion**.
- **Why:** "Weights let the code do the ranking, as the assignment requires."

### 7. Airports in scope
- **Options:** A) all airports above a passenger floor. B) a fixed list (large and medium hubs).
- **Chosen:** A) airports with **at least 100k passengers in CY2025** (from r495). (Was "latest 12 months"; changed by decision 9.)
- **Why:** without a floor, tiny airports lead the ranking (HVN +1,410% from a tiny 2019 base).
- **Note (2026-12-10):** with CY2025, HVN has 737,818 passengers, so it is **above** the floor. It stays in scope as an outlier; percentile ranks (decision 13) keep it from distorting the score. PSM (85,102) is a below-floor example.

### 9. Time window
- **Options:** A) calendar 2025 as the current period. B) the latest 12 months (Sep 2025–Aug 2026 in r495).
- **Chosen:** A) CY2025 vs CY2019 (main) and CY2025 vs CY2024 (short term), plus Jan–Aug 2026 vs Jan–Aug 2025 as a "latest trend" line.
- **Why:** "All sources cover calendar 2025 fully and it matches the FAA cross-check; fresher months are shown as a trend." (The sources end at different months: r495 Aug 2026, international T-100 Jun 2026, airfare 2026 Q1, FAA CY2025.)

### 10. Snapshot format
- **Options:** A) CSV. B) Parquet.
- **Chosen:** A) CSV files plus `data/snapshot_info.json`.
- **Why:** "Reviewers can open and check the data on GitHub or in Excel; size doesn't matter at this scale."

### 11. Snapshot granularity
- **Options:** A) r495 traffic per month. B) per year.
- **Chosen:** A) monthly r495 for 2019, 2024, 2025 and Jan–Aug 2026; international routes and airfare per year.
- **Why:** "Monthly data enables the 2026 trend and peak-month views at almost no cost."

### 12. International route detail
- **Options:** A) year × US airport × foreign airport × carrier. B) year × airport pair only.
- **Chosen:** A) keep the carrier.
- **Why:** "Keeping the carrier is the only way to split cargo from passenger flights, which our long-haul definition requires."

### 13. Score scale
- **Options:** A) percentile rank of each part among in-scope airports. B) min-max rescaling, with capping at the 5th/95th percentiles.
- **Chosen:** A) percentile rank (0–100) among the in-scope airports that have the part. See docs/spec.md.
- **Why:** "Outliers like ILG and HVN can't distort the score, and it's easy to explain: where an airport stands relative to the others."

### 14. Missing parts
- **Options:** A) average of the available parts, flagged. B) a missing part counts as a neutral 50th percentile.
- **Chosen:** A) the average of the available parts, always shown as "based on N of 4 parts". The fare part needs at least 5 fare markets in 2025.
- **Why:** "Neutral 50 would hide missing data; showing N of 4 states the uncertainty."

### 15. Ranking scope
- **Options:** A) national percentiles, then filter by region (national and regional rank shown). B) re-rank within the region asked about.
- **Chosen:** A) national, then filter by region.
- **Why:** "An airport keeps the same score whatever the question, so answers stay consistent."

### 16. Suggestions for an unknown airport code
- **Options:** A) close codes by spelling plus matches on city/airport name ("Portland" → PDX, PWM). B) close codes by spelling only.
- **Chosen:** A) spelling and place names.
- **Why:** "Analysts often type place names, not codes."

### 17. Known airport with no 2025 traffic
- **Options:** A) "out of scope" with 0 CY2025 passengers and the floor (R3). B) "not found".
- **Chosen:** A) out of scope.
- **Why:** "The airport exists; saying 'not found' would be wrong."

### 18. Ties in the score
- **Options:** A) rank on the score rounded to 1 decimal. B) rank on the unrounded score.
- **Chosen:** A) rounded to 1 decimal; tied airports share the best rank (1, 2, 2, 4).
- **Why:** "Two airports shown with the same score should share a rank."

### 19. MVY and the New England list
- **Options:** A) keep the 100k floor and correct the spec's New England list to 10 airports (MVY, 87,587 CY2025 passengers, is below the floor). B) lower the floor so MVY gets in.
- **Chosen:** A) keep the floor; spec.md section 5 and scenario S1 list 10 airports, MVY is a second below-floor example next to PSM.
- **Why:** "The floor is a deliberate rule; the list was a counting mistake."

### 20. Small airports lead the ranking
- **Context:** in scoring run 2026-12-10, small airports lead New England: HVN 1st, ACK 4th, BOS 6th.
- **Options:** A) keep the score as demand pressure and explain scale explicitly. B) add size as a 5th part.
- **Chosen:** A) the score stays demand pressure. Ranking and comparison results carry CY2025 passengers next to every score, and the agent says when a large airport may be a bigger absolute opportunity.
- **Why:** "The score measures pressure, not size; size is easy to see on its own, so the agent shows passengers next to every score and says when a large airport may be a bigger absolute opportunity."

### 21. Tool list
- **Options:** A) 4 tools, one per scoring function: `rank_airports`, `get_airport_score`, `compare_airports`, `long_haul_share`. B) 2 broad tools: `analyze_airports` and `long_haul_share`.
- **Chosen:** A) 4 tools (`airport/tools.py`).
- **Why:** "Each tool matches one scoring function and one question type, so it's easy to explain and to check in evals."

### 22. Chat models
- **Options:** A) `gemini-3.5-flash` first, then `gemini-3.6-flash`, then `gemini-3.5-flash-lite`. B) medipoint's order, `gemini-3.5-flash-lite` first.
- **Chosen:** A) Flash first, Flash-Lite as the last fallback (`airport/llm.py` `MODELS`).
- **Why:** "This agent explains analysis rather than booking appointments, so reasoning quality matters more than speed; Lite stays as the last fallback."
- **Note:** the list price of `gemini-3.5-flash` could not be confirmed on Google's pricing page on 2026-12-10, so it is left unpriced in `logs.py` (the summary says so) rather than guessed.

### 23. Place names outside the fixed list
- **Options:** A) the model maps a city with one obvious airport to its code (Anchorage → ANC); an ambiguous city goes to the code, which returns suggestions; the answer names the airport the tool returned. B) the model always passes the text as typed; the code resolves or suggests, and the model calls again.
- **Chosen:** A). The fixed list of R5 ("LA", "Santa Ana") stays in code.
- **Why:** "A wrong mapping is visible in the answer (the tool returns the airport's full name) and harmless, so one step is worth more than strictness."

### 24. Answer shape
- **Options:** A) fixed sections: direct answer → table → Why → Assumptions and limits → "General knowledge, not from our data" (only if used). B) free prose with the rules only.
- **Chosen:** A) fixed sections (in the system prompt, `airport/agent.py`).
- **Why:** "A fixed shape guarantees that assumptions and general knowledge are always stated, as the assignment requires."

### 25. How strict the eval's number matcher is
- **Options:** A) a number in the answer counts as "from the tools" if some tool value, rounded to the precision the answer shows, equals it (21.1M or 21M for 21,143,295; 82% for 82.3); signs ignored, years and bare integers 0–10 ignored, ratio phrases ("seven times", "twice", "3x") always flagged. B) within ±1% of any tool value.
- **Chosen:** A) rounding to the precision shown (`evals/numbers.py`). Required numbers are stricter: shown at the scenario's precision, or a short form with 3+ significant digits ("21.1M", not "21M").
- **Why:** "Exact and explainable; a formatting false alarm is fixed in the matcher, not in the prompt." (B lets near-miss computed numbers through when a ranking result holds ~100 numbers.)

### 26. Runs per scenario
- **Options:** A) 1 run of all 11 scenarios now as the baseline (≈25 model calls), later `--runs 3 --only <failing>` after a fix. B) 3 runs of all 11 now (≈75 calls).
- **Chosen:** A) 1 run now.
- **Why:** "Saves the free-tier quota for re-measuring after prompt fixes." (One run can't tell a flaky pass from a stable one: re-run the failing scenarios 3 times later.)

### 27. Quota for the evals
- **Context:** the first eval run on 2026-12-10 measured 4 of 11 chats; the other 7 got 429 errors on gemini-3.5-flash after about 21 model calls that day (demo run + evals), so one full pass (≈25–30 calls) didn't fit in the free tier. That partial report was deleted.
- **Options:** A) wait for the free-tier quota to reset and finish on gemini-3.5-flash, possibly over two days. B) run all 11 now on gemini-3.6-flash, the chat's fallback model, which has its own quota. C) turn on billing for the Gemini API key (paid tier) and keep gemini-3.5-flash.
- **Chosen:** C) paid tier, evals on gemini-3.5-flash.
- **Why:** "Free-tier quota is too small for even one full eval pass." The paid tier also leaves quota to re-measure the fixes, on the model that answers first.

### 28. Numbers table in code (fix #1 after the evals)
- **Context:** the agent left out numbers its tools returned: 2019 passengers and departures in S2 (LA vs SNA), departures in S4 (SFO), ANC's 67,302 international passengers in S3. "before fix 1" (3 runs of S2, S3, S4): the 4 checks on those numbers passed 2 of 12 times.
- **Options:** A) a stricter prompt rule listing the required numbers (soft). B) the tools return a ready `key_table` (markdown) and the code puts it in the answer (hard).
- **Chosen:** B, with the table ALWAYS inserted by `chat.insert_key_tables` after the direct answer; the prompt tells the model not to write its own numbers table. Only `get_airport_score`, `compare_airports` and `long_haul_share` have one; `rank_airports` keeps the model's table (S1 already passed).
- **Why:** "Detecting 'the model left it out' is fragile; if the model pastes an edited table, we'd get two different tables. Always-insert is simpler and can't duplicate."
- **Keep criteria (set in the Task 7 plan before the before-run; recorded here afterwards):** keep only if (1) the 4 targeted checks (S2 passengers, S2 departures, S4 traffic and part values, S3 67,302) pass 12/12 in the after runs and fewer passed before; (2) the all-11 run has no new HARD failure (S9 "average" known, not counted); (3) no SOFT check that passed in the baseline fails because of the fix; (4) read one S2 and one S4 transcript to check the table placement.
- **Result:** "after fix 1" (3 runs of S2, S3, S4): 12 of 12; HARD violations 8 → 0. "after fix 1 all" (all 11 once): 1 HARD violation (S9 "average", known, not related) vs 4 in the baseline. The new SOFT fails (S1 "tiny base", S2 "not congestion", S3 "rule of thumb") are wording the check patterns miss ("very small CY2019 base", "rather than physical airfield congestion", "rule-of-thumb"); the content is there.
- **Limit seen:** when the model leaks its own reasoning into a reply ("Let's carefully construct the answer..."; seen in follow-up turns before this fix too), the table is inserted after that first paragraph, and once the model wrote "Key Table: (tool output will insert it right here)" (S6 turn 2, "after fix 1 all").

### 29. A check for leaked working notes (fix #2, measuring first)
- **Context:** some follow-up replies start with the model's own planning and self-checks ("Let's carefully check the required format...", "Key Table: (tool output will insert it right here)", "Ready to output response.Tweed New Haven..."). Every existing check passed on those replies, so the evals couldn't see it.
- **Diagnosis:** not thought parts. `chat.py` uses `response.text`, which in google-genai skips every part with `thought=True`, and `make_config` doesn't ask for thoughts. The leak is ordinary answer text. The notes run straight into the answer ("cleanly.Tweed"), which `response.text` (joins parts with nothing) would produce from two text parts. To check this, the `model_call` log event now records each part's layout (`llm.describe_parts`: thought, signature, chars, first 60 characters).
- **Options:** A) a SOFT check (counted, doesn't fail the scenario). B) a HARD check on every turn of all 11 scenarios.
- **Chosen:** B, check type `no_working_notes` (`checks.NOTES_PATTERNS`: line-start "Let's carefully/check/write/verify/construct/double-check", "I need to", "I will now", "tool output will insert", "Ready to output", "Rules to keep in mind", "Direct answer draft", "MD output check", "Everything matches the tool output", and a sentence glued to the next one "y.Tweed N"). Tested on the 15 real leaked sentences, and passes on clean answers and the 4 demo transcripts.
- **Why:** plan approved as proposed: notes shown to the analyst are a visible defect, like an invented number.
- **Recheck of the saved runs (no model calls):** "eval run 2026-12-10 recheck leak": 2 of 13 turns leaked (S5 turn 2, S6 turn 2). "before fix 1 recheck leak": 0 of 9. "after fix 1 recheck leak": 0 of 9. "after fix 1 all recheck leak": 1 of 13 (S6 turn 2). All 3 leaks are follow-up turns: 3 of the 4 S5/S6 follow-up turns measured so far; 0 of the 40 other turns.

### 30. Drop the working-notes part in code (fix #2)
- **Context:** "eval run 2026-12-10 before fix 2" (3 runs of S5, S6): 5 of 6 follow-up turns leaked notes, and once the notes even did arithmetic ("= 71.63", an R6 HARD fail). The new parts log showed the layout: every leaked answer had **2 text parts**, both `thought=False`, notes first and the answer second, and 0 thinking tokens for that call. The clean answers had 1 part.
- **Options:** A) code: show only the LAST non-thought text part when there are several (`llm.answer_text`), log the dropped characters. B) a prompt rule "final answer only, no planning or self-checks" (soft; the notes could just change wording or move into the answer part).
- **Chosen:** A. `chat.user_turn` uses `llm.answer_text` in place of `response.text`; the dropped length is logged on `agent_message` as `dropped_notes_chars`; the history gets the clean answer. With one text part (the usual case) the reply is `response.text` exactly as before.
- **Why:** the user picked the recommended option: it matches the evidence (5 of 5 leaks were a separate first part) and it's deterministic.
- **Keep criteria (fixed before the after-run):** leak check 6/6 on S5/S6; no new HARD failure; no SOFT check that passed before fails because of the fix.
- **Result:** "eval run 2026-12-10 after fix 2" (3 runs of S5, S6): leak check 6/6 (before 1/6); HARD violations 6 → 0; scenarios passed 1/6 → 3/6. The code dropped notes in 2 of the 6 follow-up turns. "after fix 2 all" (all 11 once): leak check 11/11; 1 HARD violation (S9 "average", the known one, also in "after fix 1 all"); the code dropped notes in both follow-ups (S5, S6). The 3 SOFT fails after (S5 run 1 "four times", S6 runs 2 and 3 "tiny 2019 base") were one-part answers with 0 characters dropped, so the fix didn't change them: model variation, and in S6 run 2 the check pattern missing "very small CY2019 baseline". Kept.
- **Limit:** the fix hides the notes but doesn't make the model think internally: follow-up answers still sometimes come with 0 thinking tokens. If the model ever wrote notes INSIDE the answer part, the eval check would catch it but the code wouldn't remove it.

### 31. Final transcripts; tests read frozen copies; keep the SFO soft miss
- **Context:** the final transcripts ("demo run 2026-12-10 final", gemini-3.5-flash, 10 of 10 calls, no fallback) broke 2 matcher tests in `tests/test_evals.py`, which read the live `transcripts/` files: the new LA answer no longer says "seven times", and the new SFO answer says "top 15%" (= 100 − 85.4, computed by the model: a SOFT R6 miss the `no_invented_numbers` check catches). All other checks on the final transcripts pass, incl. no leaked notes 5/5.
- **Options:** A) freeze the committed (fix #2) LA, Anchorage and SFO transcripts in `tests/fixtures/transcripts/` and point the tests there. B) rewrite the tests to the new transcripts (breaks again on every regeneration).
- **Chosen:** A, and the SFO transcript is kept as it is.
- **Why (user):** the tests check the matcher, not the latest demo; the SFO transcript honestly shows a soft miss that the evals catch, and the README/DESIGN will say so.
- **Also (logging only, no change to the agent):** `PRICES_PER_1M_USD` now prices gemini-3.5-flash at $1.50 in / $9.00 out per 1M (paid tier, ai.google.dev/pricing); the cost line says "paid-tier list prices", not "free tier".

### 32. Design document length
- **Options:** A) a short DESIGN.md (2–3 pages) that links to docs/decisions.md, docs/spec.md, docs/scenarios.md and evals/reports/ for depth. B) a comprehensive document that repeats the details.
- **Chosen:** A) short, with links.
- **Why:** "The assignment asks for a short document and values clarity over completeness."

### 33. Trim DESIGN.md
- **Options:** A) a light trim of sections 2 and 6 (drop the component table; 4 bullets in section 6 without repeating section 5). B) keep it as is.
- **Chosen:** A.
- **Why:** "The assignment asks for a short document."

### 34. DESIGN.md length
- **Options:** A) a TL;DR at the top plus small cuts (one line per question in section 3's coverage table; merge the "average of available parts" row into the percentiles row in section 8). B) an aggressive cut to about 1,500 words.
- **Chosen:** A. Section 7's fix #1 / fix #2 bullets stay: they explain why, which the table can't.
- **Why:** "Reviewers skim, so the TL;DR makes it short to read without losing the evaluation story."

### 35. Say in the README that the code was written with Claude Code
- **Options:** A) say it in 2 factual lines (planned the work, made the decisions, reviewed every step; the code was written with Claude Code). B) don't mention it.
- **Chosen:** A.
- **Why:** "Honest, and it will come up in the interview anyway."

### 36. Create the Gemini client lazily (allowed in the feature freeze)
- **Context:** verifying the README quick start in a fresh clone without `.env`: `llm.py` created `genai.Client` at import, the client refuses an empty key, so `pytest` (3 test files) and `python -m airport.chat` crashed with a `ValueError` traceback. A setup bug, not a change to the agent's behaviour.
- **Options:** A) fix in code: create the client on the first model call; with no key, a call fails with a clear message and the CLI ends cleanly. B) a README workaround (the placeholder `.env` from `.env.example` makes it work).
- **Chosen:** A. `llm.get_client()` creates the client on first use; with no `GEMINI_API_KEY`, `generate` returns the failure "no API key", `failure_message` shows `NO_KEY_MESSAGE` ("Set GEMINI_API_KEY in .env, see README"), and `chat.chat_loop` ends the chat after it (summary printed, no traceback). Tests: `test_llm.py` (no key, lazy creation), `test_agent.py` (CLI ends cleanly).
- **Why:** "A reviewer runs pytest first; a setup error is a bad first impression."

### 37. Create the GitHub repo
- **Options:** A) the `gh` CLI (`gh repo create` from the terminal). B) the GitHub website (create an empty repo, then `git remote add` and `git push`).
- **Chosen:** B, named `airport-investment-agent`, public: https://github.com/yonatan-tau/airport-investment-agent
- **Why:** "No extra install; public so reviewers can open it without an invite; nothing sensitive in it (public data, no key)."

### 38. Replace the DESIGN.md architecture diagram
- **Context:** the section 2 diagram was 9 file boxes in one row: unreadable without zoom, and it didn't show where AI is used vs code.
- **Options:** A) a simpler concept diagram (top-to-bottom, about 6 boxes, two parts: data prep and answering a question; the model in one color, code in another). B) keep it.
- **Chosen:** A.
- **Why:** "It's the first visual a reviewer sees and should show 'the model explains, the code computes'."

### 39. DESIGN.md fixes after review (no code changes)
- **Context:** reviewing DESIGN.md found claims stronger than the system guarantees, and a diagram that didn't show the real flow (Gemini is called twice: once to pick a tool, once to explain).
- **Options:** A) fix the overclaims and simplify the diagram. B) keep it.
- **Chosen:** A. Section 1: "what the public sources we used don't include" (airport finances are public in FAA CATS, Form 5100-127, not used here; added to next steps). Coverage: New England is full for demand pressure, no terminal or gate capacity data. Section 4: 3-part and 4-part scores aren't strictly comparable (why N is shown); P4 can also mean little competition or seasonality. TL;DR and section 5: the code computes every score, rank and number in the data table; the model is told not to calculate and the evals flag it. Section 6: the assumptions section is required by the prompt, not code; checked in S1–S4 and S9, present in every eval run so far (verified in `evals/reports/`). Next steps: merge P2 and P3, or drop P3. Diagram: straight top-to-bottom, two stacked parts, no crossing lines, no evals box.
- **Why:** "The document must not claim more than the system guarantees, and the diagram should show the real flow."

### 40. More DESIGN.md fixes after review (no code changes)
- **Context:** the section 2 diagram drew one straight line (Gemini → tools → Gemini), not the real tool loop, and didn't show where the tools get their data. The TL;DR and section 5 said the evals "flag it" when the model calculates, but ordinal claims ("second-largest") aren't checked. Two other sentences were vague (why CY2025 vs CY2019; "outliers can't distort the others").
- **Options:** A) fix them. B) keep them.
- **Chosen:** A. Diagram: one Gemini box with a "call (one or more)" / "result" loop to the tools, and a "data" arrow from the snapshot to the tools; of three layouts rendered, the one with the tools placed straight under the snapshot was kept (no crossings). One line under it: at most 8 steps per answer (`MAX_STEPS = 8` in `airport/agent.py`). TL;DR and section 5: the evals catch numbers and ratios the model computes, not every case. Section 3: 2019 is the pre-COVID baseline, 2025 the latest calendar year every source covers in full. Section 4 and the tradeoffs table: an extreme value counts as one rank (HVN's +1,413.5% gets percentile 99.1, scoring run 2026-12-10).
- **Why:** "The diagram should show the real tool loop and where the data comes from, and the text must not claim more than the evals check."

## Definitions

- **Long haul:** 3,000+ statute miles, great-circle distance. Cargo and passenger flights shown separately.
- **Growth:** 2025 vs 2019, plus 2025 vs 2024 as the short-term trend.
- **Cargo flight (assumption):** a carrier-route with zero passengers = cargo flight. This is a rule of thumb; belly cargo on passenger flights is counted as passenger.
- **Place names:** LA = LAX; Santa Ana = SNA.
- **General knowledge** (e.g. SNA's passenger cap, SFO's runways and fog) is labelled as such and never mixed with data.

## Stretch goals (only if time is left, in this order)

1. Groq fallback
2. Streamlit page
3. OPSNET delays
4. Voice
