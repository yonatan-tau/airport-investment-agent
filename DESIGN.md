# Design: Airport Investment Intelligence Agent

## TL;DR

- **What the score measures:** demand pressure on an airport's capacity, from 4 parts (passenger
  growth, load factor, seat lag, fare premium). Not profit, not congestion.
- **Model vs code:** the model understands the question and explains; the code computes every
  score, rank and number in the data table; the model is told not to calculate, and the evals
  catch numbers and ratios it computes, but not every case (e.g. ordinal claims like
  'second-largest'; see section 9).
- **Evaluation:** 11 scenarios with code-only checks. Two fixes, each measured before and after:
  the required numbers checks went from 2 of 12 to 12 of 12, the leaked notes check from 1 of 6
  to 6 of 6.
- **What we can't measure:** delays, real capacity (gates, runways), ROI.
- **Known gaps:** the model still sometimes computes on its own, and the HVN outlier scenario
  still fails one HARD check.

A short design document: what the agent measures, how it is built, where AI is used, and what
it can't do. Depth lives elsewhere: every decision with its options in
[docs/decisions.md](docs/decisions.md) ("d.N" below), the exact score in
[docs/spec.md](docs/spec.md), the 11 test scenarios in [docs/scenarios.md](docs/scenarios.md),
the data check in [docs/data_check.md](docs/data_check.md), eval results in
[evals/reports/](evals/reports/), and real chats in [transcripts/](transcripts/).

Every number here comes from a named run: **scoring run 2026-12-10** (scores, from
`airport/scoring.py` on the snapshot fetched 2026-12-10), **eval run 2026-12-10 …** (the
reports), or **demo run 2026-12-10 final** (the transcripts).

## 1. Problem framing

The client's goal, as written: *"identify airports where renovations will be most profitable
based on increased flight and passenger capacity."*

Our measurable translation: **where is demand not being met, and where is pressure on capacity
building, that an investment could relieve?**

What the public sources we used don't include: profit, construction costs, airport revenue
and expenses, and real physical capacity (gates, runways, terminal space, delays). Airport
financial data does exist publicly (FAA CATS, Form 5100-127, cats.airports.faa.gov), but it
wasn't used in this prototype. So the agent does not rank profitability. It
measures **signs of pressure**: passengers growing, planes full, airlines not adding seats as
fast as passengers, and fares above what the distance predicts. The analyst still decides
whether pressure justifies a building project.

## 2. Architecture

```mermaid
flowchart TB
    subgraph PREP["Step 1: Data prep (run by hand; monthly in production)"]
        API["Public sources<br/>BTS/DOT, FAA, OurAirports"] --> FETCH["fetch_data.py<br/>download + sanity checks"]
        FETCH --> SNAP[("data/ snapshot")]
    end
    subgraph ANS["Step 2: Answering a question"]
        Q["Analyst question"] --> GEM["Gemini<br/>understands, picks tools, explains"]
        TOOLS["Tools in code<br/>compute every number"] -- "result" --> GEM
        GEM -- "call (one or more)" --> TOOLS
        GEM --> OUT["Answer<br/>+ key numbers table added by code"]
    end
    SNAP -- "data" --> TOOLS

    classDef ai fill:#e9d5ff,stroke:#7c3aed,stroke-width:2px,color:#1f1147
    classDef code fill:#e5e7eb,stroke:#6b7280,color:#111827
    classDef input fill:#ffffff,stroke:#9ca3af,color:#111827
    class GEM ai
    class FETCH,SNAP,TOOLS,OUT code
    class API,Q input
```

*Purple: the model. Grey: code.*

The model can call tools several times in one answer (at most 8 steps).

- `fetch_data.py` checks the snapshot before writing it (e.g. BOS/LAX/SFO/SNA/ANC vs FAA within
  2%) and fails loudly instead of saving bad data.
- `llm.py` is the only file that talks to Gemini, with model fallback: `gemini-3.5-flash`,
  `gemini-3.6-flash`, `gemini-3.5-flash-lite` (d.4, d.22).
- No agent framework: the tool loop is plain Python, so every step can be explained.

## 3. Data sources and coverage

BTS TranStats (domestic T-100, on-time and delay data) **could not be reached**: it reset every
connection from two networks (the development machine's network and a mobile hotspot). That it blocks traffic from outside the
US is a **hypothesis, not verified** (d.2). The same domestic traffic was found on BTS's Socrata
site instead (`r495-tyji`).

| Source | What we use | Latest period | Used for |
|---|---|---|---|
| T-100 by origin airport (`r495-tyji`, Socrata API) | Monthly passengers, seats, departures; domestic and total | Aug 2026 | Score parts P1–P3, the 100k floor, traffic, 2026 trend |
| International T-100 (4 Socrata tables) | Flights by US airport × foreign airport × carrier | Jun 2026 | Long-haul share; cargo vs passenger (d.12) |
| DOT Consumer Airfare Report, Table 1a (Socrata API) | Fare, distance, passengers per day per market | 2026 Q1 | Score part P4 (contiguous US only) |
| FAA commercial-service enplanements (xlsx) | Hub class, enplanements | CY2025 | Label and cross-check |
| OurAirports (csv) | State, coordinates | current | Regions; great-circle distances |

The score uses **CY2025 vs CY2019**: 2019 is the pre-COVID baseline; 2025 is the latest calendar
year that every source covers in full. Fresher months are shown as a "Jan–Aug 2026" trend, never scored (d.9).

How far the data got on the 4 sample questions:

| Question | Coverage |
|---|---|
| New England terminal expansion candidates | **Full** for demand pressure; no terminal or gate capacity data. |
| LA vs Santa Ana congestion | **Partial**: demand pressure only; no delay or capacity data. |
| Long-haul share at Anchorage | **A range**: 15.8% to 20.6% of departures; domestic destinations unknown. |
| Unmet demand at SFO | **Proxies**: not measured directly; runways and fog only as general knowledge. |

## 4. Scoring methodology: the Capacity Pressure Score

Full definition, formulas and examples: [docs/spec.md](docs/spec.md).

**Four parts**, all pointing the same way (higher = more pressure):

| Part | What it is | Why it signals pressure |
|---|---|---|
| P1 Passenger growth | CY2025 vs CY2019 passengers | More travellers than before COVID |
| P2 Load factor | CY2025 passengers / seats | Planes are full |
| P3 Seat lag | Passenger growth vs seat growth since 2019 | Airlines aren't keeping up |
| P4 Fare premium | Fares vs what distance predicts (a national fit) | Can mean demand exceeds supply (or little competition, seasonality) |

**How they combine:**

1. **Scope.** Only airports with at least **100,000 passengers in CY2025**: 233 airports. Below
   the floor, the tool returns "out of scope" and no score (d.7). Without the floor, tiny
   airports with huge percentage growth lead the ranking.
2. **One scale.** Each part becomes a **percentile rank** (0–100) among the in-scope airports that
   have it. An extreme value counts as one rank: HVN's +1,413.5% gets percentile 99.1, so its size
   doesn't stretch the scale for the others (d.13).
3. **Average of the available parts**, equal weights. A missing part is never filled in; every
   score says **"based on N of 4 parts"** (d.14). Only P4 can be missing (fewer than 5 fare
   markets); 117 of 233 airports have it. A 3-part and a 4-part score are not strictly
   comparable; that's why N is shown.
4. **National first, then filter.** Percentiles and ranks are always national; a regional question
   filters the national list and shows both ranks. An airport has one score whatever the
   question (d.15).
5. **Size is not in the score** (d.20). CY2025 passengers are shown next to every score so scale is
   visible, and the agent says when a large airport may be the bigger absolute opportunity.

**Worked example: Portland, Maine (PWM)**, scoring run 2026-12-10 (scenarios.md, S1):

| | P1 growth | P2 load factor | P3 seat lag | P4 fare premium (11 markets) |
|---|---|---|---|---|
| Raw value | +18.2% | 82.4% | −4.0% | +20.8% |
| Percentile | 66.1 | 86.7 | 33.9 | 88.9 |

Score = (66.1 + 86.7 + 33.9 + 88.9) / 4 = **68.9**, based on 4 of 4 parts: national rank 43 of
233, 3rd in New England, 1,287,476 CY2025 passengers. Full planes and high fares lift it; seats
growing faster than passengers (P3) holds it back.

**Known weaknesses** (spec §11):

- **Load factor counts twice.** P3 equals LF2025 / LF2019 − 1, so P2 (level) and P3 (trend) both
  come from load factor: half of a 4-part score, two thirds of a 3-part one.
- **Seasonal fares look like pressure.** ACK (Nantucket) scores 63.1 mainly on a +90.1% fare
  premium from short peak seasons; without P4 it would score 51.4 and fall behind BOS.
- **A tiny base inflates growth.** HVN grew from 48,748 to 737,818 passengers (+1,413.5%).
  Percentiles cap the effect, but HVN still ranks 1st in New England.
- **Percentiles lose magnitude**, so raw values are always shown next to them. P4 exists for only
  about half the airports.

## 5. Where AI is used, and where it isn't

The guiding rule: **the model understands the question and explains; the code fetches the data
and computes every score, rank and number in the data table.** The model is told not to
calculate, and the evals catch numbers and ratios it computes, but not every case (e.g. ordinal
claims like 'second-largest'; see section 9). Rules R1–R5 are enforced in code, R6–R12 are in the prompt and
checked by the evals (spec §10).

| The model (Gemini) | The code |
|---|---|
| Understands the question, including follow-ups ("and BDL?") | Every number: scores, percentiles, ranks, shares, growth rates, the ANC range |
| Picks the tool and its arguments | The **key numbers table** in the answer: built by the tool, always inserted by `chat.py` after the direct answer (d.28) |
| Maps a clear place name to a code ("Anchorage" → ANC) (d.23) | "LA" → LAX and "Santa Ana" → SNA from a fixed list, naming BUR, LGB, ONT (R5) |
| Writes the explanation in a fixed answer shape (d.24) | "Not found" with suggestions, and "out of scope" below the floor (R2, R3) |
| Adds context it knows, **labelled** "general knowledge, not from our data" (R9) | Periods, sources and "N of 4 parts" on every tool result (R4) |
| Declines ROI, delays and out-of-scope requests (R11, R12) | Drops the model's leaked working notes: only the final answer part is shown (d.30) |

## 6. Assumptions, uncertainty and scope in the answer

- **A fixed shape** (d.24): direct answer → key numbers table → **Why** → **Assumptions and
  limits** (periods, the 100k floor, definitions, what the data can't show) → **General
  knowledge** (only if used). The prompt requires the assumptions section (not code); the evals
  check it (in S1–S4 and S9), and it was present in every eval run so far.
- **Uncertainty is shown, not hidden**: "based on N of 4 parts" on every score, and ranges
  instead of false precision (Anchorage: 15.8% to 20.6% of departures, with the reason).
- **Demand pressure, not congestion** (R10): said whenever congestion is asked about, with the
  reason (no delay or capacity data).
- **Scope is stated**: the 2026 trend is labelled "not in score", and declines for ROI or delays
  say what's missing and what the agent can show instead (R11).

## 7. Evaluation

- **11 scenarios, written before the code** ([docs/scenarios.md](docs/scenarios.md)): the 4
  sample questions, 2 follow-ups, an unknown code, an airport below the floor, the HVN outlier,
  an out-of-scope request, and an ROI/delays question.
- **Code-only checks, no LLM judge** (d.8). Each check is HARD (must pass) or SOFT (wording).
  This covers the scenarios without spending time or model quota on a judge, and every result is
  exact and explainable. The cost: a SOFT pass means the wording was found, not that the
  reasoning is right, so a person reads the transcripts in each report.
- **The number matcher** (d.25): every number in the answer must match a tool value at the
  precision shown (21.1M for 21,143,295). Ratio phrases ("twice", "3x") are always flagged.
- **Two fixes, each measured before and after**, each with a keep-or-revert rule **fixed before
  measuring** (d.28, d.30). Both were kept.

| Run (eval run 2026-12-10 …) | Scenarios × runs | HARD violations | Chats passing every check |
|---|---|---|---|
| baseline | all 11 × 1 | 4 | 7 of 11 |
| before fix 1 → after fix 1 | S2, S3, S4 × 3 | 8 → 0 | 1 of 9 → 5 of 9 |
| after fix 1 all | all 11 × 1 | 1 | 8 of 11 |
| before fix 2 → after fix 2 | S5, S6 × 3 | 6 → 0 | 1 of 6 → 3 of 6 |
| after fix 2 all | all 11 × 1 | 1 (S9) | 10 of 11 |

- **Fix 1, numbers table in code** (d.28): the model left out numbers its tools returned (e.g.
  LAX and SNA departures). The 4 checks on those numbers passed 2 of 12 times before, 12 of 12
  after.
- **Fix 2, drop leaked notes** (d.29, d.30): some follow-up replies began with the model's own
  planning ("Let's carefully check…"). The parts log showed the notes always came as a separate
  first text part, so the code now shows only the last one. Leak check: 1 of 6 before, 6 of 6
  after.
- The leak check was added between the fixes, so the baseline was measured without it; with it,
  the baseline is 5 of 11 chats and 6 HARD violations ("recheck leak").

## 8. Key tradeoffs

| Choice | Alternative | Why | Cost |
|---|---|---|---|
| Score **pressure, not size** (d.3, d.20) | Add size as a 5th part | Pressure is what an investment relieves; size is easy to show on its own | Small airports lead (HVN 1st, BOS 6th in New England); the agent must explain scale |
| **Snapshot**, not live API calls (d.1) | Call the APIs during the chat | Data updates monthly; live calls add only latency and failure risk | Data is as of the fetch date; must be re-fetched |
| **Equal weights** (d.3) | Tuned weights | No evidence for any other weighting; easy to explain | Load factor already counts twice (P2, P3) |
| **Percentile ranks**, averaged over the available parts with "N of 4" (d.13, d.14) | Min-max rescaling; a missing part as neutral 50 | An extreme value counts as one rank, so it doesn't stretch the scale; missing data is shown, not hidden | Loses magnitude (raw values shown alongside); half the scores use 3 parts |
| **Gemini only**, fallback across Gemini models (d.4, d.22) | Add Groq as a second provider | Less integration for a one-day prototype | A Gemini-wide overload stops the chat |
| **CLI only** (d.5) | A web page, voice | The core agent first; the page was polish if time allowed | No UI; voice (a bonus) not built |
| **No LLM judge** (d.8) | A judge model grades answers | Exact, repeatable, no extra quota | Reasoning quality is read by a person, not scored |
| **Guarantees in code, not the prompt** (d.28, d.30, R1–R5) | Stricter prompt rules | A prompt rule is a request; code is a guarantee | More code; the model can still compute in its prose |

## 9. Limitations and next steps

**Limitations, as measured:**

- **The model still sometimes computes on its own.** In the final SFO transcript it writes "top
  15% of in-scope airports" (100 − 85.4, its own arithmetic). The evals catch this
  (`no_invented_numbers`, d.31). In the BDL follow-up it calls BDL "the second-largest passenger
  airport in the region": an ordering it worked out itself, which is **not** caught, because
  ordinal phrases aren't checked.
- **S9 (HVN) still fails one HARD check** in "after fix 2 all": the answer never says the score
  is an average, so it doesn't explain that P1 alone can't decide it.
- **Notes inside the answer part wouldn't be removed.** Fix 2 drops a separate notes part; if the
  model wrote notes into the answer itself, the eval would catch it but the code wouldn't remove
  it (d.30).
- **Few runs per scenario**: full passes are 1 run each, targeted re-runs 3 (d.26). That can't
  tell a stable pass from a lucky one.
- **No delay, capacity or financial data**, so no congestion measure and no ROI (spec §9).

**Next steps for production:**

1. **Delays**: FAA OPSNET (operations and delays per airport; a web form, not an API) to add a
   real congestion signal.
2. **Airport finances**: FAA CATS (Form 5100-127, revenue and expenses per airport) as context
   next to the pressure score.
3. **Monthly scheduled refresh** of the snapshot, reusing `fetch_data.py`'s sanity checks so a bad
   download fails loudly instead of changing scores.
4. **Groq as a second provider**, so a Gemini-wide overload doesn't stop the chat.
5. **More eval runs** per scenario, and a check for ordinal phrases ("second-largest").
6. **Merge P2 and P3 into one part, or drop P3**, so load factor isn't counted twice.
7. **A UI** for analysts. Voice, a bonus in the assignment, was not built.

**Cost and speed** (demo run 2026-12-10 final, `gemini-3.5-flash`, estimated at paid-tier list
prices): $0.02255 to $0.10699 per chat across the 4 transcripts (the most expensive is New
England with its BDL follow-up); 2 model calls per single question, 4 for the two-turn chat;
average model latency 4.3 s to 10.0 s per call.
