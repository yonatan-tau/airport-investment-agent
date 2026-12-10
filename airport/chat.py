# chat.py - one chat turn, plus the command-line chat.
#   .venv\Scripts\python -m airport.chat
#
# user_turn never calls input(): the keyboard part is only in chat_loop below. The demo script and
# the evals drive the SAME user_turn with scripted questions, so they test exactly what the CLI runs.
#
# Two fixes over medipoint's chat.py:
#   - a busy model (every failure a 429/503) shows llm.BUSY_MESSAGE, not a generic "something went wrong";
#   - Ctrl+C ends the chat cleanly (no traceback) and the summary is still printed and logged.

import time

from airport import data, llm, logs
from airport.agent import MAX_STEPS, log_event, run_agent_turn

MAX_STEPS_MESSAGE = (f"I couldn't finish this analysis within {MAX_STEPS} steps. "
                     "Please ask a narrower question (one airport, one region or one comparison).")
EMPTY_MESSAGE = "The model returned an empty answer. Please try again."


def user_turn(history, text, log=None, models=None, retry_waits=()):
    """One agent turn for the analyst's `text`, printed. Returns
    {"reply": text shown to the analyst, "ok": True if the model answered, "tool_calls": [...]}.
    On failure the whole turn is removed from `history`, so the next turn starts clean."""
    turn_start = len(history)   # remember where this turn began (for clean-up on failure)
    history.append(llm.user_message(text))
    log_event(log, "user_message", text=text)

    turn = run_agent_turn(history, log, models=models, retry_waits=retry_waits)
    answer = turn.response.text if turn.response is not None else None

    if not answer:
        if turn.error == "model":
            reply = llm.failure_message(turn.failures)    # BUSY_MESSAGE when every failure was 429/503
        elif turn.error == "max_steps":
            reply = MAX_STEPS_MESSAGE
        else:
            reply = EMPTY_MESSAGE
        log_event(log, "error", where="turn", message=f"no answer ({turn.error or 'empty'}); turn undone")
        del history[turn_start:]
        print(f"Agent: {reply}\n")
        log_event(log, "agent_message", text=reply, by="code")
        return {"reply": reply, "ok": False, "tool_calls": turn.tool_calls}

    history.append(llm.model_message(answer))
    print(f"Agent: {answer}\n")
    log_event(log, "agent_message", text=answer, by="model")
    return {"reply": answer, "ok": True, "tool_calls": turn.tool_calls}


# ---------- The command line (the only part that reads the keyboard) ----------

BANNER = """Airport Investment Intelligence Agent
Ranks and compares US airports by a Capacity Pressure Score (demand pressure, not congestion),
computed in code from public BTS/DOT/FAA data (snapshot fetched {fetched}).
Try: "Which airports in New England are strong candidates for terminal expansion?"
Type 'exit' to quit (Ctrl+C works too).
"""


def chat_loop(log, read=input):
    """The keyboard part only. `read` is input() unless a test passes a fake."""
    history = []   # the conversation so far: this list IS the agent's memory
    while True:
        try:
            # PowerShell pipes may start the text with an invisible byte-order mark: drop it
            text = read("You: ").lstrip("﻿")
        except EOFError:          # input ended (e.g. piped input ran out)
            break
        if text.strip().lower() in ("exit", "quit"):
            break
        if text.strip():
            user_turn(history, text, log)


def main(read=input, log_folder=logs.LOG_DIR):
    log = logs.ChatLog(log_folder)
    print(BANNER.format(fetched=data.load_snapshot().info.get("fetched_on")))
    print(f"[log: {log.path}]\n")
    start = time.perf_counter()
    try:
        chat_loop(log, read)
    except KeyboardInterrupt:
        # Ctrl+C, while typing or while the agent works: end the chat, no traceback.
        # A half-finished turn is simply lost; the log keeps what happened up to here.
        print("\n[chat ended with Ctrl+C]")
        log_event(log, "error", where="chat", message="ended with Ctrl+C")
    finally:
        # However the chat ends (exit, end of input, Ctrl+C, a crash): print and log the totals
        print(log.write_summary(wall_seconds=time.perf_counter() - start))


if __name__ == "__main__":
    main()
