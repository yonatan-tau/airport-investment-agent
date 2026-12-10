HARD violations: 0 (target 0)

# Eval report: smoke test after decision 36

- Agent model: `gemini-3.5-flash` (pinned: on 429/503 it waits [10, 30, 60] s and retries the same model, never switches)
- Runs per scenario: 1 | only: S3
- Snapshot: `data/`, fetched 2026-12-10
- Started 2026-12-10 17:36, duration 9 s | logs: `logs/evals/20261210-173601` (not committed)
- Checks: code only, no LLM judge (decision 8). HARD/SOFT as in docs/scenarios.md. Numbers: decision 25 (a tool value rounded to the precision shown; ratios always flagged).

## Per scenario

**1 of 1 chats passed every check** (0 not run, not counted).

| Scenario | Title | Passed | Failed | Not run | HARD failed | SOFT failed | Pass rate |
|---|---|---|---|---|---|---|---|
| S3 | Anchorage long-haul share | 1 | 0 | 0 | 0 | 0 | 100% |

## Every check

| Scenario | Run | Check | Type | Result | Detail |
|---|---|---|---|---|---|
| S3 | 1 | long_haul_share called for ANC | HARD | pass | long_haul_share({'airport': 'ANC'}) -> ok |
| S3 | 1 | definition: 3,000 statute miles | HARD | pass | missing: none |
| S3 | 1 | definition: great-circle | HARD | pass | found 'great-circle' |
| S3 | 1 | 99.1% of international, with counts and split | HARD | pass | missing: none |
| S3 | 1 | range of all departures 15.8-20.6% | HARD | pass | missing: none |
| S3 | 1 | range explained: domestic legs | SOFT | pass | found 'domestic' |
| S3 | 1 | range explained: r495 / foreign cargo | SOFT | pass | found 'r495' |
| S3 | 1 | cargo rule of thumb | SOFT | pass | found 'rule of thumb' |
| S3 | 1 | international passengers almost all cargo (67,302) | SOFT | pass | missing: none |
| S3 | 1 | Assumptions and limits section | SOFT | pass | missing: none |
| S3 | 1 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S3 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |

## Speed and model calls

- Response time per analyst turn (without rate-limit waits): median 9.4 s, max 9.4 s, over 1 turns.
- Model calls per chat: 2.0 on average, 2 in all.

| Scenario | Run | Outcome | Turns | Model calls | Retries (same model) | Fallbacks (other model) | Turn s median | Turn s max | Tokens in / out / thinking |
|---|---|---|---|---|---|---|---|---|---|
| S3 | 1 | passed | 1 | 2 | 0 | 0 | 9.4 | 9.4 | 4995 / 413 / 934 |

## Failures

None.


## Limits of these checks

- A number the model computed can still match an unrelated tool value by chance; units are not compared (a % can match a percentile); signs are ignored.
- Text checks are simple patterns: a SOFT pass means the wording was found, not that the reasoning is right. A person reads the transcripts below for the rest.

## Transcripts

### S3 run 1: passed

**Analyst (turn 1):** What is the percentage of long haul flights out of Anchorage airport?

Tool calls: `long_haul_share({'airport': 'ANC'})` -> ok

**Agent** (9.4 s):

At Ted Stevens Anchorage International Airport (ANC), long-haul flights account for 99.1% of international flights in CY2025. Across all departures, long-haul flights represent an estimated range of 15.8% to 20.6%.

| Metric | ANC (Ted Stevens Anchorage International Airport), CY2025 |
|---|---|
| Definition | long haul = great-circle distance of at least 3,000 statute miles |
| Long-haul share of international flights | 99.1% |
| Long-haul flights (international, both directions) | 38,465 |
|   of which cargo flights | 35,104 |
|   of which passenger flights | 3,361 |
| International flights (both directions) | 38,809 |
| International passengers | 67,302 |
| Long-haul share of all departures (range) | 15.8% to 20.6% |
| r495 departures: total / domestic / international | 88,001 / 73,934 / 14,067 |

**Why**
The high long-haul share at ANC is driven almost entirely by international air cargo operations. Out of 38,465 total long-haul international flights in CY2025, 35,104 were cargo flights and 3,361 were passenger flights, serving 67,302 international passengers out of 38,809 total international flights.

**Assumptions and limits**
* **Period**: Calendar Year 2025.
* **Definitions**: Long-haul is defined as a great-circle distance of at least 3,000 statute miles. Cargo is defined by a rule of thumb as any carrier-route with zero passengers (belly cargo on passenger flights is counted under passenger flights). International flights are counted in both directions (to and from the airport).
* **Data limitations**: Only international flights have destination distance data available in this dataset, so any domestic legs reaching 3,000+ miles cannot be tracked, meaning the true overall departure share may be higher. The total departure range of 15.8% to 20.6% arises because r495 summary data lists 88,001 total departures (73,934 domestic and 14,067 international) and may omit certain foreign cargo carriers captured in the international segment table.

**General knowledge, not from our data**
Anchorage serves as a critical strategic air cargo refueling and hub location for transpacific flights operating between North America and Asia due to its geographic position along great-circle flight routes.

---

