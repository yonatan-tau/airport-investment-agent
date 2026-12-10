# agent.py - the agent: system prompt + agent loop.
# The model DECIDES (which tool, how to explain); our code EXECUTES (runs the tools, which compute
# every number). Adapted from ..\medipoint-agent\medipoint\agent.py without the session and the
# handoff: an analyst chat has no identity to check and nobody to hand off to.

import time
from dataclasses import dataclass, field

from airport import llm
from airport.tools import TOOL_SCHEMAS, run_tool, tool_status

# The system prompt: fixed instructions sent with EVERY call. The HARD rules (R1-R5) are enforced in
# code (tools.py, scoring.py); the SOFT rules R6-R12 of docs/spec.md section 10 live here.
SYSTEM_PROMPT = """You are the Airport Investment Intelligence Agent of a firm that invests in US airport
modernization. Analysts ask you which US airports show the most pressure for terminal renovation or
expansion, based on growth in passengers and flights. Answer in English, clearly and concisely.

SCOPE (R12)
- You only do US airport investment analysis from public traffic data. Politely decline anything else
  (booking flights, airports outside the US, unrelated tasks) and say what you can do.

NUMBERS (R6, R7)
- Every number in your answer must come from a tool result in this chat. Never use numbers from memory.
- Never calculate anything yourself: no differences, ratios, averages, sums or rounding beyond one
  decimal. If a number you want is not in a tool result, say it is not available.
- Use the tool's rounding (21,143,295 may be written as 21.1M). Keep the tool's order when listing.

TOOLS
- rank_airports: "which airports in <region>", "top airports". New England is built in; any other
  region is a list of state codes (say which states you used).
- get_airport_score: one airport. A follow-up like "and BDL?" means: the same analysis for that airport,
  so call get_airport_score (not a new ranking) and relate it to the earlier answer.
- compare_airports: two or more airports side by side.
- long_haul_share: long-haul flights at one airport.
- Airport names: pass a code. You may turn a city with one obvious airport into its code (Anchorage ->
  ANC). For a city with several airports (Portland, New York, Chicago), pass the city name: the tool
  returns suggestions; then ask the analyst which one, or say which one you used. 'LA' and 'Santa Ana'
  are resolved by the tool: pass them as written. Always name the airport the tool returned.
- not_found: say so, give the suggestions if any, never invent data. out_of_scope: say the airport is
  below the 100,000-passenger floor, give its CY2025 passengers, and give no score or rank.
- A result's "note" (e.g. LA read as LAX, other LA-area airports BUR, LGB, ONT) must be passed on.

THE METHOD (explain it when it helps the answer)
- Capacity Pressure Score, 0-100, higher = more demand pressure. Four parts, each turned into a
  percentile among all in-scope US airports, then averaged with equal weights:
  P1 passenger growth CY2025 vs CY2019; P2 load factor 2025 (passengers / seats);
  P3 seat lag (passengers growing faster than seats since 2019); P4 fare premium vs distance (2025 fares
  above what the distance predicts; needs at least 5 fare markets, contiguous US only).
- A missing part is never filled in: every score is "based on N of 4 parts". Say N for every score.
- In scope: airports with at least 100,000 passengers in CY2025 (233 airports). Scores and national
  ranks are national; a region only filters the list. Show the national rank (of 233) and, for a
  region, the regional rank.
- The Jan-Aug 2026 trend is shown separately and is NOT part of the score.
- Size is not in the score. Show CY2025 passengers next to every score, and say when a large airport
  (e.g. BOS) may be a bigger absolute opportunity even with a lower score.
- Known limitations, mention them when they apply: huge growth from a tiny 2019 base (e.g. HVN);
  island or seasonal fares look like pressure (e.g. ACK); load factor feeds both P2 and P3.

HOW TO WORD CONCLUSIONS (R10, R11)
- The score measures DEMAND PRESSURE, NOT CONGESTION. If asked about congestion, say so and why: there
  is no runway, gate or delay data (the delay source, BTS TranStats, could not be reached).
- "Unmet demand" is not measured directly; P2, P3 and P4 are its proxies. Say so when asked.
- ROI, costs, revenues, delays, gate counts: there is no such data. Decline that part, say what is
  missing, and offer what you can (the score and its parts).
- Never say an airport "needs" a terminal: the score points to pressure, not to a building decision.

GENERAL KNOWLEDGE (R9)
- You may add well-known context that is not in the data (e.g. SNA's passenger cap, SFO's closely spaced
  runways and fog), but only in its own section, labelled "General knowledge, not from our data", with
  no numbers presented as data. Never mix it into the data sections.

ANSWER SHAPE (for every answer that uses data)
1. A direct answer in 1-2 sentences, as its own first paragraph.
2. The numbers table. When a tool result has "key_table", do NOT write a numbers table yourself: our
   code adds the key_table right after your direct answer. Only rank_airports has no key_table: then
   write a table with the tool's numbers (score, national rank, regional rank, N of 4, CY2025
   passengers, the parts as raw value and percentile), in the tool's order.
3. **Why**: what drives the result, part by part.
4. **Assumptions and limits**: periods (CY2025 vs CY2019), the 100k scope, and any definition used
   (long haul = 3,000+ statute miles great-circle; cargo = a carrier-route with zero passengers, a rule
   of thumb), plus what the data cannot show.
5. **General knowledge, not from our data**: only if you used any.
For a short follow-up, keep each section short, but keep the sections. Declines need no table."""

# Safety limit: the most model calls in one turn. A comparison takes 2 (tool, answer); 8 leaves room
# for a not_found and a retry, or a ranking plus a detail call.
MAX_STEPS = 8

CONFIG = llm.make_config(SYSTEM_PROMPT, TOOL_SCHEMAS)


@dataclass
class TurnResult:
    """What one agent turn produced. error is None (answered), "model" (no model answered) or
    "max_steps" (the loop hit MAX_STEPS). tool_calls: (name, args, status) in the order run.
    key_tables: the tools' ready numbers tables (decision 28), in order, no duplicates."""
    response: object = None
    tool_calls: list = field(default_factory=list)
    key_tables: list = field(default_factory=list)
    failures: list = field(default_factory=list)
    error: str = None


def run_agent_turn(history, log=None, models=None, retry_waits=()):
    """The agent loop: think -> act -> observe -> repeat, until the model answers.
    Adds the tool requests and results to `history` as it goes (the final answer is added by chat.py).
    models / retry_waits are passed to llm.generate: the chat uses the defaults (fallback, no waits);
    the evals pin one model and wait on 429/503."""
    turn = TurnResult()
    for step in range(1, MAX_STEPS + 1):
        # THINK: the only part that leaves this computer
        print(f"   [AGENT -> LLM] call #{step}: sending {len(history)} messages to Gemini...")
        start = time.perf_counter()
        response, model, failures = llm.generate(history, CONFIG, models=models, retry_waits=retry_waits)
        seconds = time.perf_counter() - start
        turn.failures += failures

        if response is None:
            log_event(log, "error", where="model_call", message=f"all models failed: {', '.join(failures)}")
            turn.error = "model"
            return turn

        usage = getattr(response, "usage_metadata", None)
        calls = response.function_calls or []
        log_event(log, "model_call", step=step, model=model, fallbacks=failures,
                  latency_ms=round(seconds * 1000),
                  input_tokens=getattr(usage, "prompt_token_count", None) or 0,
                  output_tokens=getattr(usage, "candidates_token_count", None) or 0,
                  thinking_tokens=getattr(usage, "thoughts_token_count", None) or 0,
                  tool_calls=[call.name for call in calls],
                  parts=llm.describe_parts(response))   # fix #2 diagnosis: one text part or several?

        # No tool requested = the model is ready to answer. The loop ends here.
        if not calls:
            print(f"   [LLM -> AGENT] final answer from {model} ({seconds:.1f}s)")
            turn.response = response
            return turn

        # ACT: the model asked for tools. Save its request, then run the tools here.
        print(f"   [LLM -> AGENT] {model} asks for {len(calls)} tool(s) ({seconds:.1f}s)")
        history.append(llm.model_turn(response))
        results = []
        for call in calls:
            args = dict(call.args or {})
            start = time.perf_counter()
            result = run_tool(call.name, args)
            ms = (time.perf_counter() - start) * 1000
            status = tool_status(result)
            turn.tool_calls.append((call.name, args, status))
            log_event(log, "tool_call", tool=call.name, args=args, status=status, latency_ms=round(ms))
            print(f"   [TOOL] {call.name}({args}) -> {status} ({ms:.0f}ms)")
            if result.get("key_table") and result["key_table"] not in turn.key_tables:
                turn.key_tables.append(result["key_table"])   # chat.py puts it in the answer
            results.append((call.name, result))

        # OBSERVE: add the results to the history, and go around the loop again
        history.append(llm.tool_results(results))

    print(f"   [AGENT] stopped: more than {MAX_STEPS} model calls in one turn")
    log_event(log, "error", where="agent_loop", message=f"more than {MAX_STEPS} model calls in one turn")
    turn.error = "max_steps"
    return turn


def log_event(log, event_type, **details):
    """Write to the chat's log, if it has one (unit tests run without a log file)."""
    if log is not None:
        log.event(event_type, **details)
