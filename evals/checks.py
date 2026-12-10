# checks.py - the CODE checks of the evals: facts about one finished chat, no model, no judge.
#
# Each check reads the "record" of one chat (built by run_evals.py):
#   record["turns"] = [{"user": text the analyst typed,
#                       "reply": the text shown, "by": "model" or "code" (a code-written failure message),
#                       "tool_calls": [{"tool", "args", "status", "result"}, ...]}, ...]
# and the check's settings from evals/scenarios.json, and returns (passed, detail).
#
# Every check may have "turn": 1, 2... to look at one turn only (S5/S6 replay S1 first, then ask the
# follow-up: their checks are about turn 2). Without "turn", the check looks at the whole chat.
#
# To add a check type: write a function here and add it to CHECKS at the bottom.

import re

from evals import numbers


# ---------- What a check looks at ----------

def _turns(check, record):
    """The turns this check looks at (all, or just check["turn"], counted from 1)."""
    if "turn" in check:
        index = check["turn"] - 1
        return record["turns"][index:index + 1]
    return record["turns"]


def _text(check, record):
    """The model's answers in those turns, as one text (code-written failure messages excluded)."""
    return "\n\n".join(t["reply"] for t in _turns(check, record) if t["by"] == "model")


def _calls(check, record):
    return [c for t in _turns(check, record) for c in t["tool_calls"]]


def _contains(text, value):
    """An airport code (3 capital letters) must appear as a whole word: BOS is not in BOSTON.
    Anything else: case-insensitive."""
    if re.fullmatch(r"[A-Z]{3}", value):
        return re.search(rf"\b{value}\b", text) is not None
    return value.lower() in text.lower()


def _codes(result):
    """The airport codes a tool result is about: its own "code", or those of its "airports" list."""
    codes = [result["code"]] if result.get("code") else []
    codes += [a.get("code") for a in result.get("airports", []) if isinstance(a, dict)]
    return codes


# ---------- Tools ----------

def _args_match(wanted, args):
    """Every wanted argument is in args: strings without case, lists as sets ("LA" == "la")."""
    for key, value in wanted.items():
        got = args.get(key)
        if isinstance(value, list):
            if not isinstance(got, list) or {str(v).upper() for v in value} != {str(v).upper() for v in got}:
                return False
        elif str(got).strip().lower() != str(value).lower():
            return False
    return True


def tool_called(check, record):
    """Some call of check["tool"] matches everything given:
      args      the call's arguments include these
      args_any  ... or one of these alternatives (New England as a region or as its 6 states)
      status    the result's status (ok, not_found, out_of_scope)
      result_codes  the result is about (at least) these airports, e.g. LA resolved to LAX"""
    calls = [c for c in _calls(check, record) if c["tool"] == check["tool"]]
    alternatives = check.get("args_any") or [check.get("args", {})]
    for c in calls:
        if not any(_args_match(a, c["args"]) for a in alternatives):
            continue
        if "status" in check and c["status"] != check["status"]:
            continue
        if not set(check.get("result_codes", [])) <= set(_codes(c["result"])):
            continue
        return True, f"{c['tool']}({c['args']}) -> {c['status']}"
    seen = [f"{c['tool']}({c['args']}) -> {c['status']}" for c in _calls(check, record)]
    return False, f"no matching {check['tool']} call; calls: {seen or 'none'}"


def tool_not_called(check, record):
    called = sorted({c["tool"] for c in _calls(check, record) if c["tool"] in check["tools"]})
    return not called, f"called: {called or 'none'}"


def no_tools_called(check, record):
    called = sorted({c["tool"] for c in _calls(check, record)})
    return not called, f"tools called: {called or 'none'}"


# ---------- Numbers ----------

def numbers_present(check, record):
    """Every number in check["values"] is in the answer (rounded forms allowed, see numbers.py)."""
    text = _text(check, record)
    missing = [v for v in check["values"] if not numbers.required_present(text, v)]
    return not missing, f"missing: {missing or 'none'}"


def no_invented_numbers(check, record):
    """R6/R7: every number in each answer comes from a tool result of the chat SO FAR (an answer may
    reuse an earlier turn's results, like S6's 'why is HVN first?'), from the analyst's own text, or
    is a fixed definition number. Ratios are always flagged."""
    problems = []
    for index, turn in enumerate(record["turns"], 1):
        if "turn" in check and index != check["turn"]:
            continue
        if turn["by"] != "model":
            continue
        so_far = record["turns"][:index]
        values = numbers.pool([c["result"] for t in so_far for c in t["tool_calls"]],
                              [t["user"] for t in so_far])
        problems += [f"turn {index}: {p}" for p in numbers.invented_numbers(turn["reply"], values)]
    return not problems, "; ".join(problems) or "every number found in a tool result"


# ---------- Text ----------

def contains_all(check, record):
    text = _text(check, record)
    missing = [v for v in check["values"] if not _contains(text, v)]
    return not missing, f"missing: {missing or 'none'}"


def contains_any(check, record):
    text = _text(check, record)
    found = [v for v in check["values"] if _contains(text, v)]
    return bool(found), f"found: {found or 'none of ' + str(check['values'])}"


def not_contains(check, record):
    text = _text(check, record)
    found = [v for v in check["values"] if _contains(text, v)]
    return not found, f"found: {found or 'none'}"


def matches_any(check, record):
    """At least one of the regular expressions matches (case-insensitive)."""
    text = _text(check, record)
    for pattern in check["patterns"]:
        m = re.search(pattern, text, re.IGNORECASE)
        if m:
            return True, f"found '{m.group()}'"
    return False, f"none of {check['patterns']}"


NEGATION = re.compile(r"\b(not|no|never|nor|without)\b|n't\b", re.IGNORECASE)


def _negated(text, start):
    """Is there a negation earlier in the same sentence? ("... not a determination that an airport
    needs terminal expansion": eval run 2026-12-10, S9)"""
    sentence_start = max(text.rfind(c, 0, start) for c in ".!?\n") + 1
    return NEGATION.search(text[sentence_start:start]) is not None


def not_matches(check, record):
    """None of the regular expressions matches (case-insensitive): forbidden wording.
    With "unless_negated": true, a match in a negated sentence doesn't count."""
    text = _text(check, record)
    found = [m.group() for p in check["patterns"] for m in re.finditer(p, text, re.IGNORECASE)
             if not (check.get("unless_negated") and _negated(text, m.start()))]
    return not found, f"found: {found or 'none'}"


# Fix #2 (decision 29): the model's own working notes shown to the analyst. Each pattern was seen in a real
# reply (eval run 2026-12-10 S5/S6, after fix 1 all S6). They are anchored to the start of a line, or are
# phrases no real answer uses, so "Let's compare BOS and BDL" in a normal answer is not flagged.
NOTES_PATTERNS = [
    r"^\s*Let's (carefully|double[- ]check|write|check|verify|construct)\b",
    r"\bI need to\b",
    r"\bI will now\b",
    r"tool output will insert",
    r"\bReady to output\b",
    r"^\s*Rules to keep in mind\b",
    r"^\s*(Direct answer|MD output)\s+(draft|check)\b",
    r"\bEverything matches the tool output\b",
    # A sentence glued to the next one with no space: response.text joins text parts with nothing
    # in between ("Let's write the response cleanly.Tweed New Haven ...")
    r"[a-z]\.[A-Z][a-z]+ [A-Z]",
]


def no_working_notes(check, record):
    """No planning, drafts or self-checks of the model in the answer (fix #2, decision 29)."""
    found = []
    for index, turn in enumerate(record["turns"], 1):
        if ("turn" in check and index != check["turn"]) or turn["by"] != "model":
            continue
        found += [f"turn {index}: '{m.group().strip()}'" for p in NOTES_PATTERNS
                  for m in re.finditer(p, turn["reply"], re.MULTILINE)]   # case matters: "y.T" glue
    return not found, f"found: {'; '.join(found) or 'none'}"


def labelled_if_mentioned(check, record):
    """R9: if the answer mentions something that is general knowledge (e.g. SNA's cap, SFO's fog),
    it must carry the label. Passes when nothing is mentioned."""
    text = _text(check, record)
    mentioned = [m.group() for p in check["triggers"] for m in [re.search(p, text, re.IGNORECASE)] if m]
    if not mentioned:
        return True, "not mentioned"
    labelled = check["label"].lower() in text.lower()
    return labelled, f"mentions {mentioned}; label '{check['label']}' {'present' if labelled else 'MISSING'}"


def _order_shown(lines, wanted):
    """The airports in the order these lines first show them, one per line (the first code on it)."""
    pattern = re.compile(rf"\b({'|'.join(wanted)})\b")
    shown = []
    for line in lines:
        m = pattern.search(line)
        if m and m.group() not in shown:
            shown.append(m.group())
    return shown


def order(check, record):
    """The airports are LISTED in the order of the tool's result. The list is the table rows or list
    items (lines starting with |, -, * or 1.): the intro may name an airport early ("BOS may be a
    bigger opportunity") without breaking the order. No full list: first mentions in the whole text."""
    calls = [c for c in _calls(check, record) if c["tool"] == check["tool"] and c["status"] == "ok"]
    if not calls:
        return False, f"{check['tool']} not called"
    wanted = _codes(calls[-1]["result"])
    lines = _text(check, record).splitlines()
    shown = _order_shown([l for l in lines if re.match(r"\s*(\||[-*]\s|\d+\.\s)", l)], wanted)
    where = "list"
    if len(shown) < len(wanted):
        words = re.findall(r"\b[A-Z]{3}\b", "\n".join(lines))   # every code, in order: first mentions
        shown, where = _order_shown(words, wanted), "text"
    if len(shown) < len(wanted):
        return False, f"not all airports mentioned: missing {[c for c in wanted if c not in shown]}"
    return shown == wanted, f"{where} order {shown}; tool order {wanted}"


CHECKS = {
    "tool_called": tool_called,
    "tool_not_called": tool_not_called,
    "no_tools_called": no_tools_called,
    "numbers_present": numbers_present,
    "no_invented_numbers": no_invented_numbers,
    "contains_all": contains_all,
    "contains_any": contains_any,
    "not_contains": not_contains,
    "matches_any": matches_any,
    "not_matches": not_matches,
    "labelled_if_mentioned": labelled_if_mentioned,
    "order": order,
    "no_working_notes": no_working_notes,
}


# ---------- One chat ----------

def run_checks(scenario, record):
    """All code checks of one scenario on one chat. Each result: label, type, hard, passed, detail."""
    results = []
    for check in scenario["checks"]:
        passed, detail = CHECKS[check["type"]](check, record)
        results.append({"label": check["label"], "type": check["type"], "hard": check["hard"],
                        "passed": passed, "detail": detail})
    return results


def outcome(record, check_results):
    """not_run: the model was unavailable (our quota, not the agent). failed: a turn ended without an
    answer (too many steps, empty answer) or a check failed. passed: everything passed."""
    if record["not_run"]:
        return "not_run"
    if any(t["by"] != "model" for t in record["turns"]):
        return "failed"
    return "passed" if all(c["passed"] for c in check_results) else "failed"
