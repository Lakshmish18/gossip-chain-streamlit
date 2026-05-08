"""THE GOSSIP CHAIN — Streamlit mini-game for coding events."""

from __future__ import annotations

import streamlit as st

from traceback_hints import explain_python_traceback
from gossip_helpers import (
    EVENT_PASSWORD,
    PHASE1_BROKEN_CODE,
    PHASE2_STARTER,
    CheckOutcome,
    evaluate_phase1,
    evaluate_phase2,
    render_chain_flow_html,
    render_friend_cards_html,
)
from styles import GOSSIP_THEME_CSS


def _phase1_condensed_hints(*, traceback_shown: bool) -> None:
    """Story-aligned nudges (no hidden test inputs or numeric answers)."""
    head = (
        "**What to try** — start with Python’s message: resolve the traceback, then rerun checks.\n\n"
        if traceback_shown
        else "**What to try** — logic didn’t match; walk the backstage steps again:\n\n"
    )
    st.markdown(
        head
        + """- **`tokenize`:** Keypad chips are separated by **spaces** — not another delimiter unless your lore says otherwise.
- **`run_phase1`:** For each chip, **`letter_pulse`** then **`amplify`**, add into one running total.
"""
    )


def _format_checker_value(val):
    """Render a verifier value for Phase 2 strings (Phase 1 ints are never shown)."""
    if val is None:
        return "—"
    if isinstance(val, str):
        return val
    return repr(val)


def _render_phase1_check_failure_condensed(outcome: CheckOutcome) -> None:
    """Phase 1 FAIL: errors/tracebacks only, then checklist hints — no inputs or verifier previews."""
    st.markdown("##### Phase 1 checks did not pass")
    traces: list[str] = []
    if outcome.message.strip():
        st.caption(outcome.message)
    for row in outcome.failures:
        if not isinstance(row, dict):
            continue
        tb = (row.get("traceback") or "").strip()
        if tb:
            traces.append(tb)
    uniq_traces = list(dict.fromkeys(traces))

    if uniq_traces:
        st.markdown(
            "Python raised an exception while checking your keypad code — see traceback(s) below.",
        )
        for i, tb in enumerate(uniq_traces, 1):
            if len(uniq_traces) > 1:
                st.caption(f"Traceback {i} of {len(uniq_traces)}")
            st.code(tb, language="python")
            st.markdown(explain_python_traceback(tb))
        _phase1_condensed_hints(traceback_shown=True)
        return

    st.warning(
        "Your code ran without exceptions, but the hidden verifier did not agree with your kiosk "
        "total (answers stay hidden on purpose)."
    )
    _phase1_condensed_hints(traceback_shown=False)


def _render_check_failure(outcome: CheckOutcome) -> None:
    """Unified FAIL panel: headline, diagnosis, traceback or per-row issues."""
    if outcome.diagnosis.strip():
        st.info(outcome.diagnosis)

    if not outcome.failures:
        return

    lone = outcome.failures[0]
    if (
        len(outcome.failures) == 1
        and isinstance(lone, dict)
        and "input" not in lone
        and ("traceback" in lone or "error" in lone)
    ):
        st.markdown("##### Python could not load your script")
        st.caption(
            "Like running `python file.py` in terminal: compilation failed before checks ran.",
        )
        tb = lone.get("traceback") or lone.get("error") or ""
        st.code(tb, language="python")
        st.markdown(explain_python_traceback(tb))
        st.markdown("##### What to try")
        st.caption(
            "Fix syntax/indent shown in the traceback, confirm every `def` name matches the starter, "
            "then run checks again.",
        )
        _phase1_condensed_hints(traceback_shown=True)
        return

    has_string_expected = any(
        "expected" in r and not isinstance(r.get("expected"), int) for r in outcome.failures
    )
    if not has_string_expected and outcome.failures:
        _render_phase1_check_failure_condensed(outcome)
        return

    st.markdown("##### Automated checks disagreed")
    st.caption(f"{len(outcome.failures)} row(s) below.")

    hint_dupes = {(row.get("hint") or "").strip() for row in outcome.failures if (row.get("hint") or "").strip()}
    one_hint_everywhere = len(hint_dupes) == 1
    if one_hint_everywhere:
        sole = hint_dupes.pop()
        st.warning(f"Note: {sole}")

    for i, row in enumerate(outcome.failures, 1):
        inp_disp = row.get("input")
        st.markdown(f"#### Issue {i}")
        if inp_disp is not None:
            st.markdown("**Input**")
            st.code(str(inp_disp), language="text")

        exp = row.get("expected") if "expected" in row else None
        ill_e = row.get("illustration_expected")
        ill_y = row.get("illustration_yours")
        merged_word_chips = (
            isinstance(exp, int)
            and row.get("same_chips_as_story") is True
            and ill_e
            and inp_disp is not None
        )

        if merged_word_chips:
            st.markdown("**Word chips**")
            st.caption(
                "`tokenize` matches the reference — the kiosk number is still wrong. "
                "Check **letter_pulse**, **amplify**, and **run_phase1**.\n\n"
                "*(Numeric total hidden on purpose.)*"
            )
            st.code(ill_e, language="text")
        elif "expected" in row:
            st.markdown("**Expected output**")
            if isinstance(exp, int):
                if ill_e:
                    st.caption("How this line separates into word chips in the story (spaces between chips).")
                    st.code(ill_e, language="text")
                else:
                    st.caption("_Answer withheld (numeric)._")
            else:
                st.code(_format_checker_value(exp), language="text")

        act = row.get("actual")
        if not merged_word_chips:
            st.markdown("**Your output**")
            if isinstance(exp, int):
                if act is None and row.get("detail"):
                    st.caption("_No return value — run_phase1 crashed (see traceback)._")
                if ill_y:
                    st.caption(
                        "How **your** `tokenize(...)` groups this input — comma-joined chips so stray "
                        "`split(',')` bugs show up."
                    )
                    st.code(ill_y, language="text")
                elif not (act is None and row.get("detail")):
                    st.caption("_Your total is not shown — it did not match yet._")
            elif act is None and row.get("detail"):
                st.code("(no value — crashed before finishing)", language="text")
            else:
                st.code(_format_checker_value(act if act is not None else "—"), language="text")

            note_phase1 = (row.get("illustration_note") or "").strip()
            if isinstance(exp, int) and note_phase1:
                st.caption(note_phase1)

        tb = (row.get("traceback") or "").strip()
        detail = row.get("detail") or ""
        hint = (row.get("hint") or "").strip()
        if hint and not one_hint_everywhere:
            st.warning(hint)

        if tb:
            st.markdown("**Terminal-style traceback:**")
            st.code(tb, language="python")
            st.markdown(explain_python_traceback(tb))
        elif detail.strip() and act is None:
            st.markdown("**Python message (compact):**")
            st.code(detail, language="text")
            st.markdown(explain_python_traceback(detail))

        if i < len(outcome.failures):
            st.divider()


def _sidebar_participant_hints() -> None:
    """Short orientation so newcomers know where to scroll for depth."""
    with st.sidebar:
        st.markdown("##### How to use this")
        st.markdown(
            """
- **Phase 1:** Align the keypad starter with the story + checklist until checks pass → **PASS**.
- **Phase 2:** After unlock, expand **“What each friend changes”**
  before you replace the `pass` lines.

**PASS** = all hidden lines match. **FAIL (Phase 1):** you never see verifier numbers — only Python errors when they occur, plus short checklist hints otherwise. **FAIL (Phase 2):** gossip strings are shown row by row so you can compare.
            """
        )


def _phase1_deep_help() -> None:
    with st.expander("Optional: walked-through example (not a hidden test)", expanded=False):
        st.markdown(
            """
Using the same rules as the bullet list for the sample line **`a b`**:

- Score the letters, apply the odd/even boost for each word’s subtotal, add both contributions.
- The kiosk total lands on **7** when wired correctly.

Empty line → **0**.
            """
        )


def _phase2_deep_help() -> None:
    """Toy examples per friend — matches reference behavior, not spoilers for hidden lines."""
    with st.expander("What each friend changes (tiny examples)", expanded=False):
        st.markdown(
            """
Implement each function **exactly** as described; `run_chain` already calls them in order.

| Friend | One-line idea | Toy input → output |
|--------|----------------|---------------------|
| **Loud Lara** | Whole sentence **uppercase**. | `"Hi"` → `"HI"` |
| **Shy Sara** | Prefix the **exact** string **`maybe...`** at the front. | `"FUN"` → `"maybe...FUN"` |
| **Dramatic Dan** | Attach **`!!!`** at the **very end** of the whole string. | `"x"` → `"x!!!"` |
| **Forgetful Fen** | Drop the **last word** (words = whitespace-separated). Empty → stay empty. | `"one two three"` → `"one two"` |
| **Reverse Raj** | **Reverse letters inside each word**; **keep word order.** Spaces between words remain single spaces between flipped words. | `"ab cd"` → `"ba dc"` |

**Tip:** Fen runs **before** Raj. Whatever Fen leaves becomes the string Raj splits into words.

**Reminder:** Hidden tests check the **full pipeline** on new sentences—use the table to reason, not to paste answers.
            """
        )
    with st.expander("Phase 2 — how to work the editor", expanded=False):
        st.markdown(
            """
1. Read the **story cards** and the table above so each name maps to one clear transform.  
2. Replace each `pass` with a **return** (or build a result, then return it).  
3. **Do not** change `run_chain`’s order of calls—only implement the five friend functions.  
4. Use `.split()`, string slicing, `+`, and `.upper()`—no extra packages needed.  
5. Press **Run Phase 2 checks**. On **FAIL**, pick one row: read **Input** as the **original**
   secret string and walk it through Lara → … → Raj on paper before changing code again.
            """
        )


def _init_state() -> None:
    defaults = {
        "phase1_editor": PHASE1_BROKEN_CODE,
        "phase2_editor": PHASE2_STARTER,
        "phase1_complete": False,
        "phase2_unlocked": False,
        "phase2_complete": False,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def _inject_theme() -> None:
    st.markdown(GOSSIP_THEME_CSS, unsafe_allow_html=True)


def _hero() -> None:
    st.markdown(
        """
<div class="gossip-hero">
    <div class="gossip-title">THE GOSSIP CHAIN</div>
    <p class="gossip-tagline">
        A whisper becomes a rumor, then a spectacle. Follow five classmates as they
        twist one secret—and learn to bend Python along the way.
    </p>
</div>
        """,
        unsafe_allow_html=True,
    )


def _story_intro() -> None:
    st.markdown(
        """
<div class="story-box">
    <strong>Tonight’s lineup:</strong><br/><br/>
    • <em>Phase 1 — Short debug warmup:</em> fix <strong>two small mistakes</strong> in a line-of-words kiosk
    (split + total). Separate from gossip chain.<br/><br/>
    • <em>Phase 2 — THE GOSSIP CHAIN:</em> after you earn the password, Lara, Sara, Dan, Fen, and Raj
    twist a plaintext message across five chained string transforms. You implement their personalities
    almost from scratch—and the checker hides brand-new whisper lines.<br/><br/>
    Warm up with the quick kiosk fix; then Phase 2 is where the five classmates live.
</div>
        """,
        unsafe_allow_html=True,
    )


@st.dialog("Phase 1 cleared!")
def phase1_success_dialog() -> None:
    st.markdown(
        """
Nice—the tiny scorer matches every hidden row. Unlock Phase 2 with this passphrase:
        """
    )
    st.markdown(
        f'<div class="success-glow" style="padding:1rem;background:#0d2818;border-radius:12px;text-align:center;'
        f'border:1px solid #34d399;font-family:JetBrains Mono,monospace;font-size:1.35rem;color:#bbf7d0;">'
        f"{EVENT_PASSWORD}</div>",
        unsafe_allow_html=True,
    )
    st.caption("Paste it into Phase 2 to unlock your editor workspace.")


@st.dialog("Chain forged — congratulations!")
def phase2_celebration_dialog() -> None:
    st.markdown(
        """
<div style="text-align:center;padding-bottom:0.5rem;font-size:1.1rem;">
    You reconstructed every friend’s temperament and the rumor now flows perfectly.
</div>
        """
    )
    st.balloons()


def render_sidebar_progress() -> None:
    with st.sidebar:
        st.markdown("##### Event map")
        p1 = "Done" if st.session_state.phase1_complete else "In progress"
        p2_gate = (
            "Unlocked"
            if st.session_state.phase2_unlocked
            else "Locked — finish Phase 1 & password"
        )
        p2_done = "Solved" if st.session_state.phase2_complete else "Waiting"
        st.markdown(f"- **Phase 1:** {p1}")
        st.markdown(f"- **Phase 2 gate:** {p2_gate}")
        st.markdown(f"- **Phase 2 build:** {p2_done}")
        st.markdown("---")
        st.caption("Phase 1 = quick two-bug warmup. Phase 2 = gossip chain.")
        st.caption(
            "Resize the divider if the editor feels cramped. No timers, scores, or eliminations."
        )


def phase1_panel() -> None:
    st.markdown(
        '<div class="section-divider"><hr/><span>Phase 1 · Quick debug warmup</span><hr/></div>',
        unsafe_allow_html=True,
    )
    st.info(
        """**Prologue only** — Phase 2 stays locked until this passes. Read the **Spotlight Counter** banner
inside the editor file, follow the bullet checklist on this page, and change the starter until **Run checks**
turns green."""
    )
    st.markdown(
        """
**What the program should do**

1. Split the line into **words** using **spaces**.  
2. Each word: add `a=1 … z=26` for **letters only** (ignore digits).  
3. If that sum is **odd**, multiply by **3**; if **even**, multiply by **2**.  
4. **Add** those results for every word. Empty line → **0**.

Don’t rename functions—only fix the broken bits.
        """
    )
    _phase1_deep_help()
    with st.expander("Copy of starter (for diffing)", expanded=False):
        st.code(PHASE1_BROKEN_CODE, language="python")

    st.text_area(
        "Your working code",
        height=320,
        key="phase1_editor",
        label_visibility="collapsed",
        help="Edit until the verifier agrees with the hidden lines.",
    )

    col_a, col_b = st.columns((1, 1))
    with col_a:
        run_check = st.button("Run checks", type="primary", key="p1_check")
    with col_b:
        if st.button("Reset to broken starter", key="p1_reset"):
            st.session_state.phase1_editor = PHASE1_BROKEN_CODE
            st.rerun()

    if run_check:
        outcome = evaluate_phase1(st.session_state.phase1_editor)
        if outcome.passed:
            st.session_state.phase1_complete = True
            st.markdown("### PASS")
            st.success(outcome.message)
            st.balloons()
            phase1_success_dialog()
        else:
            st.markdown("### FAIL")
            st.error(outcome.message)
            _render_check_failure(outcome)

    if st.session_state.phase1_complete:
        st.info("Phase 1 cleared. Head to Phase 2 and use the password you earned.")


def phase2_panel() -> None:
    st.markdown(
        '<div class="section-divider"><hr/><span>Phase 2 · Author mode</span><hr/></div>',
        unsafe_allow_html=True,
    )

    if not st.session_state.phase2_unlocked:
        st.markdown(
            """
<div class="lock-panel">
    <div class="lock-icon">🔒</div>
    <h3 style="margin-top:0;">Editor locked — storyline preview below</h3>
    <p style="color:#c4b5fd;max-width:28rem;margin:0.5rem auto 1.25rem;">
        Finish Phase 1 for the passphrase, then come back here. You can already read how the rumor works.
    </p>
    <p style="color:#9ca3af;font-size:0.9rem;max-width:26rem;margin:0 auto 0.5rem;">
        After unlock you’ll get the template with only <code>pass</code> bodies—implement each friend yourself.
    </p>
</div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(render_friend_cards_html(), unsafe_allow_html=True)
        st.markdown("##### Chain order (preview)")
        st.markdown(render_chain_flow_html(), unsafe_allow_html=True)
        _phase2_deep_help()
        st.caption(
            "The coding area appears after you enter the passphrase from Phase 1. Expand the sections "
            "above anytime—you’ll see them again beside the editor."
        )
        pw = st.text_input("Enter event password", type="password", key="gate_pw")
        if st.button("Unlock Phase 2", key="unlock_p2"):
            if pw.strip() == EVENT_PASSWORD:
                st.session_state.phase2_unlocked = True
                st.success("Access granted. The gossip board is yours.")
                st.rerun()
            else:
                st.warning("That key does not turn the lock. Revisit Phase 1 if needed.")
        return

    st.markdown(render_friend_cards_html(), unsafe_allow_html=True)
    st.markdown("##### Chain order")
    st.markdown(render_chain_flow_html(), unsafe_allow_html=True)

    st.info(
        "**This is the gossip chain—not Phase 1’s short scorer.** There is almost no code to fix—"
        "only `pass` placeholders. You are implementing the behaviors yourself. The automatic checker "
        "uses **new secret inputs** that were not part of Phase 1, so you cannot rely on memorizing "
        "those rows."
    )
    st.markdown(
        """
**Instructions:** Replace every `pass` using only the hints in the docstrings (and the story cards above).
`run_chain` is already wired for you—do not change its order of calls.
        """
    )
    _phase2_deep_help()

    st.text_area(
        "Your implementation",
        height=420,
        key="phase2_editor",
        label_visibility="collapsed",
    )

    colx, coly = st.columns(2)
    with colx:
        if st.button("Run Phase 2 checks", type="primary", key="p2_check"):
            outcome = evaluate_phase2(st.session_state.phase2_editor)
            if outcome.passed:
                st.session_state.phase2_complete = True
                st.markdown("### PASS")
                st.success(outcome.message)
                phase2_celebration_dialog()
            else:
                st.markdown("### FAIL")
                st.error(outcome.message)
                _render_check_failure(outcome)
    with coly:
        if st.button("Reload gentle starter (hints only)", key="p2_reset"):
            st.session_state.phase2_editor = PHASE2_STARTER
            st.rerun()

    if st.session_state.phase2_complete:
        st.markdown(
            """
<div class="success-glow" style="margin-top:1.5rem;padding:1.25rem 1.5rem;border-radius:16px;
background:linear-gradient(120deg,rgba(52,211,153,0.15),rgba(34,211,238,0.12));
border:1px solid rgba(52,211,153,0.45);text-align:center;">
    <h3 style="margin:0 0 0.35rem;">Congratulations</h3>
    <p style="margin:0;color:#d1fae5;">You completed THE GOSSIP CHAIN. Share your win—then teach a friend Lara’s yell.</p>
</div>
            """,
            unsafe_allow_html=True,
        )


def main() -> None:
    st.set_page_config(
        page_title="THE GOSSIP CHAIN",
        page_icon="🗣️",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    _init_state()
    _inject_theme()

    _sidebar_participant_hints()
    render_sidebar_progress()
    _hero()
    _story_intro()

    phase_tab1, phase_tab2 = st.tabs(
        ["Phase 1 · Quick debug", "Phase 2 · Gossip chain (author)"]
    )

    with phase_tab1:
        phase1_panel()

    with phase_tab2:
        phase2_panel()


if __name__ == "__main__":
    main()
