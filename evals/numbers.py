# numbers.py - find the numbers in an answer and check them against the tool results.
#
# Two questions, two functions:
#   invented_numbers(answer, pool)    "is there a number in the answer that no tool returned?"  (R6, R7)
#   required_present(answer, value)   "does the answer show this number the scenario asks for?"
#
# The matching rule (decision 25): a number in the answer is "from the tools" if some tool value,
# ROUNDED TO THE PRECISION THE ANSWER SHOWS, equals it. So for the tool value 21,143,295 the answer
# may write 21,143,295 or 21.1M or 21M; for 82.3 it may write 82.3% or 82%. The sign is ignored
# ("dropped 6.0%" for -6.0). Ratios ("seven times as many", "twice", "3x") are always flagged:
# no tool returns a ratio, so the model must have computed it.
#
# Known limits: a computed number can still match an unrelated tool value by chance (a 1.9-point
# difference vs BOS's +1.9% growth), and units are not compared (a "%" can match a percentile).

import re
from dataclasses import dataclass

# Numbers that are definitions, not data: always allowed in an answer. 3,000 miles = long haul,
# 100,000 passengers = the floor, 100 = the top of the 0-100 scale, the years, 233 airports in scope.
FIXED_NUMBERS = (3000, 100_000, 100, 2019, 2024, 2025, 2026, 233)

SCALES = {"k": 1e3, "thousand": 1e3, "m": 1e6, "million": 1e6, "b": 1e9, "bn": 1e9, "billion": 1e9}

# One number as written: an optional sign, digits (with thousands commas or not), decimals, then
# an ordinal (30th), a scale (21.1M, 36.8 million) and/or a percent sign.
NUMBER = re.compile(r"""
    (?<![\w.,])               # not glued to a word or to another number: P1, CY2025, r495
    (?<![A-Za-z]-)            # not a model or table name: gemini-3.5, r495-tyji
    (?P<sign>[+\-−]?)
    (?P<int>\d{1,3}(?:,\d{3})+|\d+)
    (?P<dec>\.\d+)?
    (?:(?P<ord>st|nd|rd|th)|\s?(?P<scale>(?i:million|thousand|billion|bn|m|k|b)))?
    (?P<pct>\s?%)?
    (?![\w]|\.\d)             # and not followed by letters or more digits: 16.3s, 3x, 2026-Q1
    """, re.VERBOSE)

# Dates like 2026-12-10 or 2026-08 are not data: removed before looking for numbers.
DATE = re.compile(r"\b\d{4}-\d{2}(?:-\d{2})?\b|\b\d{4}-Q\d\b")

# Ratios: "seven times", "3.5 times", "10-fold", "3x", "twice", "doubled".
WORD_NUMBERS = ("one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|"
                "thirty|forty|fifty|hundred")
RATIO = re.compile(rf"""
      \b(?:\d+(?:\.\d+)?|{WORD_NUMBERS})\s*-?\s*(?:times|fold)\b
    | \b\d+(?:\.\d+)?x\b
    | \b(?:twice|doubled|tripled|quadrupled|double\s+the|triple\s+the|half\s+as)\b
    """, re.VERBOSE | re.IGNORECASE)


@dataclass
class Number:
    text: str          # as written, e.g. "21.1M"
    value: float       # without the sign, scale applied: 21_100_000.0
    decimals: int      # decimals shown: 1 for "21.1M"
    scale: float       # 1, 1e3, 1e6 or 1e9
    start: int         # position in the text (for the context in the report)
    ignored: bool      # True for years and small bare integers (not checked as data)
    significant: int   # significant digits shown: 3 for "21.1M", 2 for "21M"... 2 for "0.25"

    def matches(self, tool_value):
        """Does tool_value, rounded to the precision shown here, give this number?
        21.1M shows 0.1 million, so any tool value within 0.05 million of 21.1 million matches."""
        half_step = 0.5 * 10 ** -self.decimals * self.scale
        return abs(abs(tool_value) - self.value) <= half_step + 1e-9 * max(1.0, self.value)



def extract(text):
    """Every number in `text`, in order. Years (1990-2030) and bare integers 0-10 are returned with
    ignored=True: they are list numbers, "top 5", "4 of 4" or a year, not data to check."""
    text = DATE.sub(lambda m: " " * len(m.group()), text)   # same length: positions stay right
    numbers = []
    for m in NUMBER.finditer(text):
        digits = m.group("int").replace(",", "")
        decimals = len(m.group("dec")) - 1 if m.group("dec") else 0
        scale = SCALES[m.group("scale").lower()] if m.group("scale") else 1.0
        value = float(digits + (m.group("dec") or "")) * scale
        bare = not (m.group("dec") or m.group("scale") or m.group("pct"))
        is_year = bare and not m.group("ord") and "," not in m.group("int") and 1990 <= value <= 2030
        is_small = bare and value <= 10
        significant = len((digits + (m.group("dec") or "")[1:]).lstrip("0"))
        numbers.append(Number(m.group().strip(), value, decimals, scale, m.start(), is_year or is_small,
                              significant))
    return numbers


# ---------- The pool: every number the tools gave in this chat so far ----------

def pool(tool_results, user_texts=()):
    """All numbers inside the tool results (also those written inside strings, like "3,000 statute
    miles"), the numbers the analyst typed, and the fixed definition numbers."""
    values = set(FIXED_NUMBERS)

    def walk(value):
        if isinstance(value, bool) or value is None:
            return
        if isinstance(value, (int, float)):
            values.add(abs(value))
        elif isinstance(value, str):
            values.update(n.value for n in extract(value))
        elif isinstance(value, dict):
            for item in value.values():
                walk(item)
        elif isinstance(value, (list, tuple)):
            for item in value:
                walk(item)

    walk(list(tool_results))
    for text in user_texts:
        values.update(n.value for n in extract(text))
    return values


def _context(text, start, length, width=35):
    """A short piece of text around a match, on one line, for the report."""
    piece = text[max(0, start - width): start + length + width]
    return re.sub(r"\s+", " ", piece).strip()


def invented_numbers(answer, tool_values):
    """The numbers in `answer` that no tool value explains, plus every ratio phrase.
    Returns a list of short descriptions (empty = all numbers come from the tools)."""
    problems = []
    for m in RATIO.finditer(answer):
        problems.append(f"ratio '{m.group()}' (no tool returns ratios): ...{_context(answer, m.start(), len(m.group()))}...")
    for n in extract(answer):
        if n.ignored:
            continue
        if not any(n.matches(v) for v in tool_values):
            problems.append(f"'{n.text}' not in any tool result: ...{_context(answer, n.start, len(n.text))}...")
    return problems


# ---------- Required numbers (stricter) ----------

def required_present(answer, value):
    """Does the answer show `value` (a string as written in docs/scenarios.md, e.g. "26,493,111",
    "-5.0", "1,413.5")? Shown at least at the scenario's precision ("80%" does not count for
    "80.0"), or in a short form with 3+ significant digits ("21.1M" counts for 21,143,295,
    "21M" does not). The sign is ignored, like everywhere else."""
    wanted = extract(value)[0]
    for n in extract(answer):
        if not n.matches(wanted.value):
            continue
        if n.scale == 1 and n.decimals >= wanted.decimals:
            return True
        if n.scale > 1 and n.significant >= 3:
            return True
    return False
