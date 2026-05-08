"""Phase 1 (debug) puzzles, gossip chain Phase 2, and sandboxed checking."""

from __future__ import annotations

import traceback
from dataclasses import dataclass

EVENT_PASSWORD = "CHAIN2025"

# ── Phase 1 reference: simple word-line scorer ───────────────────────────────


def tokenize(signal: str) -> list[str]:
    return signal.split()


def letter_pulse(fragment: str) -> int:
    total = 0
    for ch in fragment.lower():
        if "a" <= ch <= "z":
            total += ord(ch) - ord("a") + 1
    return total


def amplify(weight: int) -> int:
    return weight * 3 if weight % 2 != 0 else weight * 2


def run_phase1(secret: str) -> int:
    total = 0
    for word in tokenize(secret):
        total += amplify(letter_pulse(word))
    return total


PHASE1_REQUIRED = ("tokenize", "letter_pulse", "amplify", "run_phase1")

# ── Phase 1 broken starter (participant fixes bugs) ───────────────────────────

PHASE1_BROKEN_CODE = r"""# =====================================================================
# THE SPOTLIGHT COUNTER — crew entrance, a few beats before curtain.
#
# Volunteers tap ONE whispered line onto the glowing keypad — usually little name chips
# with SPACES between them ("pizza party"). House lights upstairs only care about ONE
# mega-reading: fold every chip through the backstage math, crank odd pulses into the ×3
# follow-spots, glide even pulses across the ×2 wash, roll it all into tonight's breathless total.
#
# Under the lore the wiring is dumb-simple:
#   • tokenize chops the keypad line into words at spaces
#   • letter_pulse pours a..z brightness into digits (digits never count — they're tape residue)
#   • amplify boosts odd pulses ×3 / even pulses ×2
#   • run_phase1 gathers every amplified chip; empty keypad screen → icy zero
#
# Last shift pushed the WRONG tarball. ONLY TWO truths are scrambled in Python below —
# letter_pulse & amplify came off the truck clean. Whisper the kiosk back awake;
# KEEP the official function NAMES so the verifier handshake still works.
# =====================================================================

def tokenize(signal):
    return signal.split(",")

def letter_pulse(fragment):
    total = 0
    for ch in fragment.lower():
        if "a" <= ch <= "z":
            total += ord(ch) - ord("a") + 1
    return total

def amplify(weight):
    if weight % 2 != 0:
        return weight * 3
    return weight * 2

def run_phase1(secret):
    total = 0
    for word in tokenize(secret):
        total += letter_pulse(word)
    return total
"""


PHASE1_CHECKS: list[tuple[str, int]] = [
    (inp, run_phase1(inp))
    for inp in (
        "",
        "a",
        "pizza party",
        "Code42",
        "hi there",
        "tea pot",
    )
]

# ── Reference gossip chain (Phase 2 ground truth) ────────────────────────────


def loud_lara(msg: str) -> str:
    return msg.upper()


def shy_sara(msg: str) -> str:
    return "maybe..." + msg


def dramatic_dan(msg: str) -> str:
    return msg + "!!!"


def forgetful_fen(msg: str) -> str:
    words = msg.split()
    if not words:
        return ""
    return " ".join(words[:-1])


def reverse_raj(msg: str) -> str:
    return " ".join(w[::-1] for w in msg.split())


def run_chain(secret: str) -> str:
    s = loud_lara(secret)
    s = shy_sara(s)
    s = dramatic_dan(s)
    s = forgetful_fen(s)
    s = reverse_raj(s)
    return s


PHASE2_CHECKS: list[tuple[str, str]] = [
    (inp, run_chain(inp))
    for inp in (
        "gossip spreads fast",
        "one two three four",
        "Hi",
        "the secret stays here",
        "x",
    )
]

# ── Phase 2 template (names + tiny hints only) ───────────────────────────────

PHASE2_STARTER = '''def loud_lara(msg):
    """Hint: Lara does not whisper."""
    pass


def shy_sara(msg):
    """Hint: something shy goes at the very front."""
    pass


def dramatic_dan(msg):
    """Hint: three little symbols for flair."""
    pass


def forgetful_fen(msg):
    """Hint: one word slips away—from the tail end."""
    pass


def reverse_raj(msg):
    """Hint: flip letters inside each word; keep word order."""
    pass


def run_chain(secret):
    s = loud_lara(secret)
    s = shy_sara(s)
    s = dramatic_dan(s)
    s = forgetful_fen(s)
    s = reverse_raj(s)
    return s
'''

# ── Minimal sandbox for executing participant code ───────────────────────────


def _sandbox_builtins() -> dict:
    return {
        "abs": abs,
        "all": all,
        "any": any,
        "bool": bool,
        "enumerate": enumerate,
        "filter": filter,
        "frozenset": frozenset,
        "hash": hash,
        "hex": hex,
        "int": int,
        "isinstance": isinstance,
        "len": len,
        "list": list,
        "map": map,
        "max": max,
        "min": min,
        "ord": ord,
        "chr": chr,
        "pow": pow,
        "range": range,
        "reversed": reversed,
        "round": round,
        "set": set,
        "slice": slice,
        "sorted": sorted,
        "str": str,
        "sum": sum,
        "tuple": tuple,
        "zip": zip,
        "True": True,
        "False": False,
        "None": None,
    }


def _restricted_exec(code: str) -> dict:
    ns: dict = {"__builtins__": _sandbox_builtins()}
    exec(compile(code, "<participant>", "exec"), ns)
    ns.pop("__builtins__", None)
    return ns


@dataclass
class CheckOutcome:
    passed: bool
    message: str
    failures: list[dict]
    diagnosis: str = ""


def _phase1_split_illustration(ns: dict, inp: str) -> dict:
    """Human-readable tokenization view for Phase 1 FAIL rows (no kiosk totals).

    ``same_chips_as_story`` is True only when the participant's ``tokenize`` list equals
    the reference list — not merely when joined previews look alike (comma-split bugs on
    lines without commas can still match as one big "word").
    """
    ref_toks = tokenize(inp)
    ref_visual = " ".join(ref_toks) if ref_toks else "(no words — empty line)"

    try:
        u_raw = ns["tokenize"](inp)
        if isinstance(u_raw, tuple):
            u = list(u_raw)
        else:
            u = u_raw
        if not isinstance(u, list):
            return {
                "illustration_expected": ref_visual,
                "illustration_yours": (
                    f"(tokenize(...) returned {type(u).__name__}, not a list of word chips)"
                ),
                "illustration_note": "",
                "same_chips_as_story": False,
            }
        if u == ref_toks:
            return {
                "illustration_expected": ref_visual,
                "illustration_yours": ref_visual,
                "illustration_note": "",
                "same_chips_as_story": True,
            }
        comma_view = ",".join(u) if u else "(no words — empty)"
        note = (
            f"Story splits this line into **{len(ref_toks)}** chip(s); yours has **{len(u)}**. "
            "**Expected** line = spaces between story chips; **your** line = your chips comma-joined."
        )
        if comma_view == ref_visual:
            note += (
                " The two previews can match as text while chip **counts** differ — "
                "fix how the line is **split**."
            )
        return {
            "illustration_expected": ref_visual,
            "illustration_yours": comma_view,
            "illustration_note": note,
            "same_chips_as_story": False,
        }
    except Exception:
        return {
            "illustration_expected": ref_visual,
            "illustration_yours": "(tokenize(...) crashed — see traceback)",
            "illustration_note": "",
            "same_chips_as_story": False,
        }


def evaluate_phase1(user_code: str) -> CheckOutcome:
    failures: list[dict] = []
    try:
        ns = _restricted_exec(user_code)
    except Exception:
        tb = traceback.format_exc(limit=16)
        return CheckOutcome(
            False,
            "Your code raised an error while loading.",
            [{"error": tb, "traceback": tb}],
            diagnosis=(
                "Python could not finish loading your script (often a syntax error, typo, or bad indent). "
                "Read the **traceback** below; the last lines usually mention the file and problem line."
            ),
        )

    for name in PHASE1_REQUIRED:
        if name not in ns or not callable(ns[name]):
            return CheckOutcome(
                False,
                f"Missing or non-callable function: `{name}`. Keep all definitions from the starter.",
                [],
                diagnosis=(
                    f"The verifier expects these exact names: `{', '.join(PHASE1_REQUIRED)}`. "
                    f"Define `{name}` with `def {name}(...):` and make sure it runs without errors."
                ),
            )

    for inp, expected in PHASE1_CHECKS:
        try:
            actual = ns["run_phase1"](inp)
        except Exception as exc:
            tb = traceback.format_exc(limit=14)
            viz = _phase1_split_illustration(ns, inp)
            failures.append(
                {
                    "input": repr(inp),
                    "expected": expected,
                    "actual": None,
                    "detail": repr(exc),
                    "traceback": tb,
                    "kind": "runtime",
                    **viz,
                }
            )
            continue
        if actual != expected:
            viz = _phase1_split_illustration(ns, inp)
            failures.append(
                {
                    "input": repr(inp),
                    "expected": expected,
                    "actual": actual,
                    "detail": None,
                    "kind": "mismatch",
                    **viz,
                }
            )

    if failures:
        return CheckOutcome(
            False,
            f"{len(failures)} check(s) did not match.",
            failures,
            diagnosis="",
        )
    return CheckOutcome(True, "PASS — kiosk logic matches the verifier.", [])


def evaluate_phase2(user_code: str) -> CheckOutcome:
    failures: list[dict] = []
    try:
        ns = _restricted_exec(user_code)
    except Exception:
        tb = traceback.format_exc(limit=16)
        return CheckOutcome(
            False,
            "Your code raised an error while loading.",
            [{"error": tb, "traceback": tb}],
            diagnosis=(
                "Python could not load your gossip chain file. Read the traceback; fix syntax/typos first, "
                "then rerun the checks."
            ),
        )

    for name in (
        "loud_lara",
        "shy_sara",
        "dramatic_dan",
        "forgetful_fen",
        "reverse_raj",
        "run_chain",
    ):
        if name not in ns or not callable(ns[name]):
            return CheckOutcome(
                False,
                f"Missing or non-callable function: `{name}`. Implement every friend in the chain.",
                [],
                diagnosis=(
                    "Implement every gossip friend as a real `def …` before running checks "
                    "(names must stay exactly Lara → Raj + `run_chain`)."
                ),
            )

    for inp, expected in PHASE2_CHECKS:
        try:
            actual = ns["run_chain"](inp)
        except Exception as exc:
            tb = traceback.format_exc(limit=14)
            failures.append(
                {
                    "input": inp,
                    "expected": expected,
                    "actual": None,
                    "detail": repr(exc),
                    "traceback": tb,
                }
            )
            continue
        if actual != expected:
            failures.append(
                {
                    "input": inp,
                    "expected": expected,
                    "actual": actual,
                    "detail": None,
                }
            )

    if failures:
        return CheckOutcome(
            False,
            f"{len(failures)} check(s) did not match.",
            failures,
            diagnosis="",
        )
    return CheckOutcome(True, "You finished the gossip chain. Fantastic work!", [])


def render_friend_cards_html() -> str:
    specs = [
        ("STEP 01", "badge-lara", "Loud Lara", "Everything must be shouted—letters go BIG."),
        ("STEP 02", "badge-sara", "Shy Sara", 'She prefixes the line with “maybe…”— softly leading the way.'),
        ("STEP 03", "badge-dan", "Dramatic Dan", "Adds theatrical punctuation at the very end."),
        ("STEP 04", "badge-fen", "Forgetful Fen", "The final word slips their mind—it disappears."),
        ("STEP 05", "badge-raj", "Reverse Raj", "Each word’s letters flip backward—but order of words stays."),
    ]
    parts = ['<div class="card-grid">']
    for step, badge, title, desc in specs:
        parts.append(
            f'<div class="friend-card"><span class="friend-badge {badge}">{step}</span>'
            f"<h3>{title}</h3><p>{desc}</p></div>"
        )
    parts.append("</div>")
    return "\n".join(parts)


def render_chain_flow_html() -> str:
    names = ["Lara", "Sara", "Dan", "Fen", "Raj"]
    inner = " <span class='chain-arrow'>→</span> ".join(
        f'<span class="chain-node">{n}</span>' for n in names
    )
    return f'<div class="chain-flow">{inner}</div>'
