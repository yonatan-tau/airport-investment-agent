# Transcript: 3-anchorage-long-haul

- Run: **demo run 2026-12-10** (`scripts/demo_run.py`)
- Snapshot: `data/`, fetched 2026-12-10
- Model order: gemini-3.5-flash, gemini-3.6-flash, gemini-3.5-flash-lite (fallback)
- Log: `logs/20261210-130727-7163.jsonl` (not committed)

---

**Analyst:** What is the percentage of long haul flights out of Anchorage airport?

Tool calls (run in code):
- `long_haul_share({'airport': 'ANC'})` -> ok

**Agent** (gemini-3.5-flash):

At Ted Stevens Anchorage International Airport (ANC), long-haul flights (3,000+ statute miles) account for an estimated **15.8% to 20.6% of all departures** in CY2025. Among international flights specifically, long-haul operations comprise **99.1%**.

### Long-Haul Operations Summary (CY2025)

| Metric | Value |
| :--- | :--- |
| Airport | Ted Stevens Anchorage International Airport (ANC) |
| Period | CY2025 |
| Long-Haul Share of All Departures (Range) | 15.8% – 20.6% |
| Long-Haul Share of International Flights | 99.1% |
| Total Long-Haul Flights | 38,465 |
| Long-Haul Cargo Flights | 35,104 |
| Long-Haul Passenger Flights | 3,361 |
| Total International Flights | 38,809 |
| Domestic Departures (r495 Segment Summary) | 73,934 |
| International Departures (r495 Segment Summary) | 14,067 |
| Total Departures (r495 Segment Summary) | 88,001 |

---

### Why
* **Cargo Operations**: Long-haul traffic at Anchorage is overwhelmingly driven by cargo flights (35,104 cargo flights out of 38,465 total long-haul flights), compared to 3,361 long-haul passenger flights.
* **International Share**: Almost all of ANC's international flights (99.1% of 38,809 international flights to and from the airport) meet the 3,000+ statute mile threshold.

---

### Assumptions and Limits
* **Timeframe**: Data is for Calendar Year 2025 (CY2025).
* **Long-Haul Definition**: Defined as a great-circle distance of at least 3,000 statute miles.
* **Cargo Rule of Thumb**: Cargo is defined as a carrier-route with reported flights and zero passengers; belly cargo on passenger flights is counted under passenger flights.
* **Domestic Destination Limitation**: Destination data is only available for international flights in the source data. Domestic flights of 3,000+ miles (e.g., to the contiguous US) cannot be counted, so the true share of all departures may be higher.
* **Range Explanation**: The lower bound (15.8%) uses international departures from the segment summary table (r495), while the upper bound (20.6%) uses the international segment table (which includes foreign cargo carriers omitted from r495).
* **Score Context**: Long-haul share is a standalone operational metric and is not part of the Capacity Pressure Score.

---

### General knowledge, not from our data
Anchorage International Airport acts as a prominent global cargo hub and refueling stop for transpacific freight routes between Asia and North America due to its geographical location along polar and great-circle flight paths.

---

Chat summary:

```
[POD] chat summary (logs\20261210-130727-7163.jsonl)
   chat time: 57.4s (including the analyst's typing)
   model calls: 2 | latency total 57.4s, average 28.7s
   tokens: 4719 in, 705 out, 1733 thinking
   ESTIMATED cost (list price; we run on the free tier): $0.00000 per this chat, ~$0.00/day at 200 chats
   (cost covers 0 of 2 calls: no price for the other models)
```
