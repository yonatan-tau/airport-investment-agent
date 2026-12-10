# llm.py - THE ONLY FILE that talks to the language model (Gemini).
#
# Everything that leaves this computer for Google goes through generate(): the chat model
# (understanding the question, deciding which tools to call, explaining the results).
# No other file imports google.genai. If we ever switch model provider (e.g. the Groq
# stretch goal), this is the only file that has to change.
#
# Adapted from ..\medipoint-agent\medipoint\llm.py: embed() and judge() were removed
# (no RAG, no LLM judge in this project), and failures now come with a message for the user.

import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types     # config objects + message objects
from google.genai import errors

load_dotenv()

# Decision 36: the client is created LAZILY, on the first model call, not at import.
# genai.Client refuses an empty key, so creating it at import made every `import airport.llm`
# (the tests, the chat banner) crash on a machine without a key. Tests replace `client` with a fake.
client = None
NO_KEY_FAILURE = "no API key"   # the failure generate() reports when GEMINI_API_KEY is missing


def get_client():
    """The Gemini client, created on first use. None if GEMINI_API_KEY is not set."""
    global client
    if client is None:
        key = os.getenv("GEMINI_API_KEY")
        if not key:
            return None
        client = genai.Client(api_key=key)
    return client

# Fallback order: if one model fails (overloaded, rate limit...), try the next one.
# Decision 22: this agent explains analysis over many rules, so a Flash model comes first;
# Flash-Lite (fast, cheap) stays as the last fallback.
MODELS = [
    "gemini-3.5-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
]

# ---------- Retrying the SAME model ----------
# 429 = rate limit ("too many requests"), 503 = overloaded. Both usually pass if we wait.
# The chat does not wait: it moves on to the next model in MODELS. The evals pin ONE model
# (switching models mid-test would change what is being measured), so they wait and retry.
RETRY_CODES = (429, 503)
# Total seconds spent waiting in retries since the program started. The eval runner reads
# it to report response times WITHOUT the waits (a wait is our rate limit, not the agent).
WAITED_SECONDS = 0.0

# What the chat shows when no model answered. The failure list stays in the log.
BUSY_MESSAGE = "The model is busy right now. Please try again in a minute."
ERROR_MESSAGE = "Something went wrong while contacting the model. Please try again."
NO_KEY_MESSAGE = "No Gemini API key found. Set GEMINI_API_KEY in .env, see README."


def _call_with_retry(call, model, retry_waits, failures):
    """Run call() for one model. On 429/503, wait retry_waits[0] seconds and try the SAME
    model again, then retry_waits[1]... Returns the result, or None if it still failed
    (the reason is appended to `failures`, e.g. "gemini-3.5-flash-lite: 429")."""
    global WAITED_SECONDS
    waits = list(retry_waits)
    while True:
        try:
            return call()
        except errors.APIError as e:
            if e.code in RETRY_CODES and waits:
                wait = waits.pop(0)
                print(f"   [{model} failed with error {e.code} - waiting {wait}s, then the same model again]")
                failures.append(f"{model}: {e.code} (retried after {wait}s)")
                time.sleep(wait)
                WAITED_SECONDS += wait
                continue
            print(f"   [{model} failed with error {e.code}]")
            failures.append(f"{model}: {e.code}")
            return None
        except Exception as e:
            # Network trouble (connection reset, timeout) comes from the HTTP library, not
            # as an APIError. Count it as a failure of this model and move on: never crash the chat.
            print(f"   [{model} failed: {type(e).__name__}]")
            failures.append(f"{model}: {type(e).__name__}")
            return None


def failure_message(failures):
    """The text the user sees when every model failed. If ALL failures were rate limits or
    overloads (429/503), the cause is temporary: say "busy". No key: say how to set it.
    Anything else: a generic error."""
    if NO_KEY_FAILURE in failures:
        return NO_KEY_MESSAGE
    if failures and all(any(f": {code}" in f for code in RETRY_CODES) for f in failures):
        return BUSY_MESSAGE
    return ERROR_MESSAGE


# ---------- Chat model ----------

def make_config(system_prompt, tool_schemas):
    """Build the settings sent with every call: system prompt, tools, temperature.
    tool_schemas are plain dicts (name, description, parameters) from tools.py."""
    declarations = [types.FunctionDeclaration(**schema) for schema in tool_schemas]
    return types.GenerateContentConfig(
        system_instruction=system_prompt,
        temperature=0.3,
        tools=[types.Tool(function_declarations=declarations)],
        # We run the tools ourselves in the agent loop, so the SDK must not do it for us
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    )


def generate(history, config, models=None, retry_waits=()):
    """Send the whole conversation to the model. Tries each model until one answers.
    models:      which models, in order (default: MODELS). The evals pass just one.
    retry_waits: seconds to wait before retrying the SAME model on 429/503, e.g. (10, 30, 60).
                 Default (): no waiting, move on to the next model at once (the chat).
    Returns three things, so the caller can log what really happened:
      (response, model that answered, failures like ["gemini-3.5-flash-lite: 429"])
    If all models failed: (None, None, failures); show failure_message(failures) to the user.
    No API key: (None, None, [NO_KEY_FAILURE]), no model is tried."""
    gemini = get_client()
    if gemini is None:
        return None, None, [NO_KEY_FAILURE]
    failures = []
    for model in models or MODELS:
        response = _call_with_retry(
            lambda: gemini.models.generate_content(model=model, contents=history, config=config),
            model, retry_waits, failures)
        if response is not None:
            return response, model, failures
    return None, None, failures


# ---------- Message helpers (the history is a list of Gemini messages) ----------

def user_message(text):
    """A message typed by the analyst."""
    return types.Content(role="user", parts=[types.Part(text=text)])


def model_message(text):
    """The model's final text answer, to keep in the history."""
    return types.Content(role="model", parts=[types.Part(text=text)])


def model_turn(response):
    """The model's own message (including its tool requests), to keep in the history."""
    return response.candidates[0].content


def answer_text(response):
    """The answer to show, and how many characters were dropped (decision 30, fix #2).
    When the model skips its internal thinking, it sometimes writes its working notes ("Let's carefully
    check the rules...") as a FIRST text part, then the real answer as a second one; response.text would
    glue them together. So: keep only the LAST non-thought text part. One part (the usual case): as is.
    Fake responses without candidates (unit tests): response.text, nothing dropped."""
    try:
        parts = response.candidates[0].content.parts or []
    except (AttributeError, IndexError, TypeError):
        return response.text, 0
    texts = [p.text for p in parts if isinstance(p.text, str) and p.text.strip() and not p.thought]
    if len(texts) <= 1:
        return response.text, 0
    return texts[-1], sum(len(t) for t in texts[:-1])


def describe_parts(response):
    """The layout of a response's parts, for the log only (fix #2 diagnosis): is the text one part or
    several, and is any part marked as a thought? response.text joins the non-thought text parts with
    no separator, so the reply alone can't show this. Never raises (fake responses have no candidates)."""
    try:
        parts = response.candidates[0].content.parts or []
    except (AttributeError, IndexError, TypeError):
        return []
    return [{"thought": bool(getattr(p, "thought", None)),
             "signature": getattr(p, "thought_signature", None) is not None,
             "function_call": getattr(p, "function_call", None) is not None,
             "chars": len(p.text) if isinstance(getattr(p, "text", None), str) else 0,
             "start": (p.text[:60] if isinstance(getattr(p, "text", None), str) else "")}
            for p in parts]


def tool_results(results):
    """Tool results sent back to the model. results = list of (tool_name, result_dict)."""
    parts = [types.Part.from_function_response(name=name, response=result)
             for name, result in results]
    return types.Content(role="user", parts=parts)
