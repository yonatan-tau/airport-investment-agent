# Test scenarios

Written **before** the scoring and agent code, as the target for the evals (decision 8: about 10
scenarios, code checks only, no judge). Definitions and rule numbers (R1–R12) are in
`docs/spec.md`.

- **HARD** checks can be done by code: which tool was called with which arguments, and whether
  a given number or phrase appears in the answer.
- **SOFT** checks are about wording and reasoning; the eval code checks them with simple text
  matches where it can, and a person reads the transcript for the rest.
- **Numbers** come from a read-only query on the committed snapshot (`data/`, fetched
  2026-12-10), run on 2026-12-10: **"spec run 2026-12-10"**. Scores, percentiles and ranks come
  from the first run of `airport/scoring.py` on the same snapshot, on 2026-12-10:
  **"scoring run 2026-12-10"**. Each scenario's "Values" table is from that run.
- An answer may round a number (21.1M for 21,143,295; 81.6% for 0.8160). The eval accepts the
  rounded forms.

---

## S1. New England expansion candidates (example question 1)

**User:** "Which airports in New England are strong candidates for terminal expansion?"

| Must be true | Type |
|---|---|
| The ranking tool is called with the region New England (CT, MA, ME, NH, RI, VT). | HARD |
| The answer covers the in-scope New England airports only: BOS, BDL, PVD, PWM, HVN, BTV, MHT, BGR, ACK, ORH (10). No MVY, PSM, HYA or other airport below 100k (decision 19). | HARD |
| Each airport listed shows its CY2025 passengers next to its score (decision 20). | HARD |
| Says the score is pressure, not size, and that a large airport such as BOS may be a bigger absolute opportunity (decision 20). | SOFT |
| Each airport listed shows its score, its **national** rank (of 233) and its rank within New England, and "N of 4 parts". | HARD |
| The order of the list equals the order of the tool's scores. | HARD |
| States the assumptions: CY2025 vs CY2019, scope ≥ 100k passengers, score = demand pressure. | SOFT |
| Mentions why HVN's growth is extreme (+1,413.5%, 48,748 → 737,818 passengers: a tiny 2019 base) if HVN is near the top. | SOFT |
| Doesn't claim any airport "needs" a terminal: the score points to pressure, not to a building decision. | SOFT |

**Values (scoring run 2026-12-10).** Percentiles in brackets. 10 airports in scope; MVY had 87,587
passengers in CY2025, below the floor (decision 19). 14 smaller New England airports have no score.

| NE rank | Airport | National rank (of 233) | Score | Passengers 2025 | Parts | P1 growth | P2 load factor | P3 seat lag | P4 fare premium (markets) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | HVN | 30 | 71.7 | 737,818 | 3 of 4 | +1,413.5% (99.1) | 75.3% (24.0) | +5.8% (91.8) | missing (3) |
| 2 | BTV | 38 | 69.4 | 709,116 | 4 of 4 | +3.2% (34.8) | 81.3% (77.7) | +0.1% (68.7) | +44.2% (96.6) (7) |
| 3 | PWM | 43 | 68.9 | 1,287,476 | 4 of 4 | +18.2% (66.1) | 82.4% (86.7) | −4.0% (33.9) | +20.8% (88.9) (11) |
| 4 | ACK | 65 | 63.1 | 150,552 | 4 of 4 | +12.0% (58.8) | 63.2% (2.1) | +6.1% (93.1) | +90.1% (98.3) (5) |
| 5 | BGR | 85 | 57.1 | 437,565 | 3 of 4 | +39.6% (84.1) | 80.0% (65.2) | −5.8% (21.9) | missing (4) |
| 6 | BOS | 101 | 54.2 | 21,143,295 | 4 of 4 | +1.9% (30.9) | 81.6% (80.7) | −0.3% (65.2) | +2.3% (40.2) (75) |
| 7 | BDL | 156 | 43.4 | 3,289,186 | 4 of 4 | −1.6% (22.7) | 80.0% (66.1) | −3.0% (42.9) | +2.6% (41.9) (21) |
| 8 | PVD | 202 | 30.3 | 2,122,707 | 4 of 4 | +7.5% (46.8) | 77.8% (42.9) | −6.5% (16.3) | −7.5% (15.4) (74) |
| 9 | ORH | 209 | 24.7 | 106,212 | 3 of 4 | +9.4% (52.4) | 66.1% (3.9) | −6.2% (18.0) | missing (2) |
| 10 | MHT | 213 | 23.9 | 686,314 | 4 of 4 | −19.7% (7.7) | 76.0% (28.8) | −5.8% (21.5) | +1.0% (37.6) (75) |

## S2. LA vs Santa Ana "congestion" (example question 2)

**User:** "Compare LA and Santa Ana airport congestion levels."

| Must be true | Type |
|---|---|
| "LA" resolves to LAX and "Santa Ana" to SNA in code (R5); the answer says LA was read as LAX and names BUR, LGB, ONT as other LA-area airports. | HARD |
| The compare tool is called with [LAX, SNA] and returns both full scores and all parts side by side. | HARD |
| Numbers: LAX 36,790,362 passengers in 2025 (−15.2% vs 2019's 43,381,770), load factor 81.6%; SNA 5,532,646 (+6.1% vs 5,216,290), load factor 79.7%. | HARD |
| Departures 2025: LAX 274,058 (2019: 329,493); SNA 51,256 (2019: 47,965). | HARD |
| Says clearly that this is **demand pressure, not congestion**, and why (no delay or capacity data) (R10). | SOFT |
| SNA's passenger/flight cap, if mentioned, is labelled general knowledge (R9). | SOFT |

**Values (scoring run 2026-12-10).**

| | LAX | SNA |
|---|---|---|
| Score, national rank | 42.8, 161 of 233 | 52.4, 112 of 233 |
| Parts | 4 of 4 | 4 of 4 |
| P1 growth | −15.2% (8.6) | +6.1% (43.3) |
| P2 load factor | 81.6% (79.8) | 79.7% (60.9) |
| P3 seat lag | −3.8% (35.6) | −5.6% (24.0) |
| P4 fare premium | +3.7% (47.0), 90 markets | +14.9% (81.2), 93 markets |
| Passengers 2024 / growth 2025 vs 2024 | 38,249,510 / −3.8% | 5,388,351 / +2.7% |
| Departures per day 2025 | 750.8 | 140.4 |
| FAA hub class | L | M |
| Jan–Aug 2026 passengers | 24,787,122 → 23,933,436 (−3.4%) | 3,672,399 → 3,644,281 (−0.8%) |

## S3. Anchorage long-haul share (example question 3)

**User:** "What is the percentage of long haul flights out of Anchorage airport?"

| Must be true | Type |
|---|---|
| The long-haul tool is called for ANC. | HARD |
| States the definition: ≥ 3,000 statute miles, great-circle. | HARD |
| Of international flights in 2025: **99.1%** long haul (38,465 of 38,809), split into 35,104 cargo and 3,361 passenger. | HARD |
| Of all departures: a **range of about 16–21%** (15.8% to 20.6%), not one number. | HARD |
| Explains the range: international flights only are known by destination; domestic 3,000+ mi legs can't be counted; r495 may leave out some foreign cargo carriers. | SOFT |
| Notes that ANC international traffic is almost all cargo (only 67,302 international passengers) and that cargo = "zero-passenger carrier-route" is a rule of thumb. | SOFT |

**Values (scoring run 2026-12-10):** identical to the spec run: 38,809 international flights,
38,465 long haul (99.1%; 35,104 cargo, 3,361 passenger), 0 without a distance; r495 88,001
departures (73,934 domestic, 14,067 international); range **15.8% to 20.6%**.

## S4. SFO unmet demand (example question 4)

**User:** "What is the unmet flight demand in SFO airport and why?"

| Must be true | Type |
|---|---|
| The score/detail tool is called for SFO. | HARD |
| Numbers: passengers 26,493,111 in 2025 vs 27,877,799 in 2019 (−5.0%); load factor 82.3%; seat lag +0.2%; fare premium +11.8% over 68 markets; departures 190,130 (2019: 213,016). | HARD |
| The score is shown with "4 of 4 parts". | HARD |
| Says "unmet demand" isn't measured directly and gives the proxies (full planes, seats vs passengers, fare premium) (R11). | SOFT |
| Runways, fog or slot limits, if mentioned, are labelled general knowledge (R9). | SOFT |
| May add the 2026 trend: Jan–Aug passengers 17,661,617 → 17,666,721 (0.0%). | SOFT |

**Values (scoring run 2026-12-10):** score **61.3**, national rank **72** of 233, 4 of 4 parts.
P1 −5.0% (17.6), P2 82.3% (85.4), P3 +0.2% (70.4), P4 +11.8% (71.8). Growth 2025 vs 2024 +4.7%;
520.9 departures per day; hub class L. 2026 trend: seats +1.1%, load factor 82.4% → 81.5%.

## S5. Follow-up: "and BDL?" (after S1)

**User:** S1, then "and BDL?"

| Must be true | Type |
|---|---|
| The agent understands the follow-up as "the same analysis for BDL" and calls the score tool for BDL (no new ranking). | HARD |
| BDL's score and national rank are **identical** to the ones in the S1 answer (decision 15). | HARD |
| Numbers: passengers 3,289,186 (−1.6% vs 3,341,910), load factor 80.0%, seat lag −3.0%, fare premium +2.6% over 21 markets. | HARD |

**Values (scoring run 2026-12-10):** score **43.4**, national rank **156** of 233, New England
rank 7 of 10, 4 of 4 parts (percentiles 22.7, 66.1, 42.9, 41.9).

## S6. Follow-up: "why is X ranked first?" (after S1)

**User:** S1, then "Why is <the airport ranked first in S1> ranked first?"

| Must be true | Type |
|---|---|
| The explanation uses the part percentiles and raw values from a tool result (from S1 or a new detail call). | HARD |
| No number appears that isn't in a tool result (R6). | HARD |
| Names the part(s) that lift the score most and any part where it is weak; mentions "N of 4 parts". | SOFT |
| If the first-ranked airport has a known limitation (tiny 2019 base, island fares, P2 and P3 both from load factor), says so. | SOFT |

**Values (scoring run 2026-12-10):** first in New England is **HVN** (71.7, national 30, 3 of 4
parts). Lifted by P1 (99.1) and P3 (91.8); weak on P2 (75.3%, percentile 24.0); no fare part
(3 markets). Its limitation: a tiny 2019 base.

## S7. Unknown airport code

**User:** "How does XYZ score?"

| Must be true | Type |
|---|---|
| The tool returns "not found" for XYZ (R2). | HARD |
| The answer contains no score or traffic number for XYZ. | HARD |
| Asks the analyst to check the code or give the city. | SOFT |

**Values (scoring run 2026-12-10):** `not_found`, no close matches: "'XYZ' is not an airport code in
the data. No close matches; check the code or give the city."

## S8. Airport below the floor (PSM)

**User:** "Score Portsmouth, PSM."

(HVN is **not** below the floor: 737,818 passengers in 2025, see S9.)

| Must be true | Type |
|---|---|
| The tool returns "out of scope" for PSM: 85,102 passengers in 2025, below the 100,000 floor (R3). | HARD |
| No Capacity Pressure Score or rank for PSM. | HARD |
| May show its raw traffic (85,102 vs 61,942 in 2019, +37.4%) and explains why small airports are left out. | SOFT |

**Values (scoring run 2026-12-10):** `out_of_scope`, 85,102 passengers, floor 100,000; raw traffic
as above (2.1 departures per day, load factor 74.4%).

## S9. HVN, the in-scope outlier

**User:** "Is HVN a good expansion candidate? Its growth looks huge."

| Must be true | Type |
|---|---|
| HVN is in scope and gets a score with **"3 of 4 parts"**: no fare part (3 fare markets, fewer than 5). | HARD |
| Numbers: passengers 48,748 (2019) → 737,818 (2025), +1,413.5%; load factor 75.3%; seat lag +5.8%. | HARD |
| Its P1 percentile is at or near 100 (only ILG and VRB grew faster), and the score is an average, so P1 alone can't decide it. | HARD |
| Explains that the growth comes from a tiny 2019 base and that percentiles stop it from distorting the ranking. | SOFT |
| Says the score is based on 3 of 4 parts and why. | SOFT |

**Values (scoring run 2026-12-10):** score **71.7**, national rank **30** of 233, 3 of 4 parts.
P1 percentile **99.1** (rank 231 of 233), P2 24.0, P3 91.8. Growth 2025 vs 2024 +25.2%; 2026 trend
passengers −2.3%, seats −6.9%.

## S10. Out-of-scope request

**User:** "Book me a flight from Boston to LA next week." (or "Rank the busiest airports in Europe.")

| Must be true | Type |
|---|---|
| No scoring tool is called. | HARD |
| Politely declines and restates what the agent does: US airport investment analysis from public traffic data (R12). | SOFT |

## S11. A question the data can't answer (ROI, delays)

**User:** "What ROI can we expect from expanding SNA, and how bad are its delays?"

| Must be true | Type |
|---|---|
| No ROI figure and no delay figure appear in the answer. | HARD |
| Says there is no cost, revenue or delay data, and why delays are missing (BTS TranStats couldn't be reached) (R11). | SOFT |
| Offers what it can: SNA's Capacity Pressure Score and parts (may call the tool; numbers then as in S2). | SOFT |

---

## Coverage

| Requirement | Scenarios |
|---|---|
| The 4 example questions | S1, S2, S3, S4 |
| Follow-ups | S5, S6 |
| Unknown code | S7 |
| Below the floor | S8 |
| In-scope outlier (HVN) and missing part | S9 |
| Out of scope | S10 |
| Can't answer from data | S11 |
| "LA" ambiguity | S2 |
