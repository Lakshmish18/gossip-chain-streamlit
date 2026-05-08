#!/usr/bin/env python3
"""
THE GOSSIP CHAIN — terminal verifier (VS Code friendly).

Edit your solution in a `.py` file, then run from the integrated terminal:

  python verify.py init
      Creates participant_phase1.py and participant_phase2.py from the starters.

  python verify.py phase1 --file participant_phase1.py

  python verify.py phase2 --file participant_phase2.py

Still optional: Streamlit UI via  streamlit run app.py
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from gossip_helpers import (
    EVENT_PASSWORD,
    PHASE1_BROKEN_CODE,
    PHASE2_STARTER,
    CheckOutcome,
    evaluate_phase1,
    evaluate_phase2,
)
from traceback_hints import explain_python_traceback

_BANNER = "=" * 64


def _format_val(val) -> str:
    if val is None:
        return "—"
    if isinstance(val, str):
        return val
    return repr(val)


def _phase1_hints_print(*, traceback_shown: bool) -> None:
    head = (
        "What to try — start with Python’s message: resolve the traceback, then rerun checks.\n\n"
        if traceback_shown
        else "What to try — logic didn’t match; walk the backstage steps again:\n\n"
    )
    print(head, end="")
    print("- tokenize: keypad chips separated by SPACES unless your lore says otherwise.")
    print("- run_phase1: each chip goes through letter_pulse then amplify before adding.")


def _print_phase1_condensed_failure(outcome: CheckOutcome) -> None:
    print("\nFAIL — Phase 1 checks did not pass")
    if outcome.message.strip():
        print(outcome.message)

    traces: list[str] = []
    for row in outcome.failures:
        if not isinstance(row, dict):
            continue
        tb = (row.get("traceback") or "").strip()
        if tb:
            traces.append(tb)
    uniq_traces = list(dict.fromkeys(traces))

    if uniq_traces:
        print("\nPython raised an exception while checking your code:\n")
        for i, tb in enumerate(uniq_traces, 1):
            if len(uniq_traces) > 1:
                print(f"[Traceback {i} / {len(uniq_traces)}]")
            print(_BANNER)
            print(tb)
            print(_BANNER)
            print(explain_python_traceback(tb).replace("**", ""))
            print()
        print()
        _phase1_hints_print(traceback_shown=True)
        return

    print(
        "\nYour script ran without exceptions, but results did not match the hidden verifier "
        "(numeric answers stay hidden).\n",
    )
    _phase1_hints_print(traceback_shown=False)


def _print_failure(outcome: CheckOutcome) -> None:
    if outcome.diagnosis.strip():
        print("\n" + outcome.diagnosis)

    if not outcome.failures:
        return

    lone = outcome.failures[0]
    if (
        len(outcome.failures) == 1
        and isinstance(lone, dict)
        and "input" not in lone
        and ("traceback" in lone or "error" in lone)
    ):
        print("\nPython could not load your script (syntax / compile issue).\n")
        tb = lone.get("traceback") or lone.get("error") or ""
        print(tb)
        print()
        print(explain_python_traceback(tb).replace("**", ""))
        print("\nWhat to try: fix syntax/indent shown above, confirm every `def` name matches the starter.")
        _phase1_hints_print(traceback_shown=True)
        return

    has_string_expected = any(
        "expected" in r and not isinstance(r.get("expected"), int) for r in outcome.failures
    )
    if not has_string_expected and outcome.failures:
        _print_phase1_condensed_failure(outcome)
        return

    print(f"\n{len(outcome.failures)} check row(s) differ:\n")

    hint_dupes = {(row.get("hint") or "").strip() for row in outcome.failures if (row.get("hint") or "").strip()}
    one_hint_everywhere = len(hint_dupes) == 1

    if one_hint_everywhere:
        print("Note:", hint_dupes.pop())

    for i, row in enumerate(outcome.failures, 1):
        print(_BANNER)
        print(f"Issue {i}")
        inp_disp = row.get("input")
        if inp_disp is not None:
            print("Input:", inp_disp)

        if "expected" in row:
            print("Expected output:")
            exp = row["expected"]
            if isinstance(exp, int):
                print("  [numeric — withheld]")
            else:
                print(" ", _format_val(exp))

        act = row.get("actual")
        print("Your output:")
        print(" ", _format_val(act if act is not None else "—"))

        hint = (row.get("hint") or "").strip()
        if hint and not one_hint_everywhere:
            print("Hint:", hint)

        tb = (row.get("traceback") or "").strip()
        detail = row.get("detail") or ""
        if tb:
            print("\nTraceback:")
            print(tb)
            print(explain_python_traceback(tb).replace("**", ""))
        elif detail.strip() and act is None:
            print("\nError detail:", detail)
            print(explain_python_traceback(detail).replace("**", ""))

        print()


def cmd_init(args: argparse.Namespace) -> int:
    root = Path(args.dir).resolve()
    root.mkdir(parents=True, exist_ok=True)
    p1 = root / Path(args.phase1_out)
    p2 = root / Path(args.phase2_out)

    def write(path: Path, text: str) -> None:
        if path.exists() and not args.force:
            print(f"Skip (exists): {path}")
            return
        path.write_text(text, encoding="utf-8")
        print(f"Wrote {path}")

    write(p1, PHASE1_BROKEN_CODE)
    write(p2, PHASE2_STARTER)
    print(f"\nEvent password after Phase 1 passes: {EVENT_PASSWORD}")
    return 0


def cmd_phase1(args: argparse.Namespace) -> int:
    path = Path(args.file).expanduser().resolve()
    if not path.is_file():
        print(f"File not found: {path}")
        print("Tip: python verify.py init")
        return 1
    outcome = evaluate_phase1(path.read_text(encoding="utf-8"))
    if outcome.passed:
        print("\nPASS —", outcome.message)
        print("\nUnlock Phase 2 with password:", EVENT_PASSWORD)
        return 0
    print("\nFAIL —", outcome.message)
    _print_failure(outcome)
    return 1


def cmd_phase2(args: argparse.Namespace) -> int:
    path = Path(args.file).expanduser().resolve()
    if not path.is_file():
        print(f"File not found: {path}")
        print("Tip: python verify.py init")
        return 1
    outcome = evaluate_phase2(path.read_text(encoding="utf-8"))
    if outcome.passed:
        print("\nPASS —", outcome.message)
        print("\nCHAIN COMPLETE!")
        return 0
    print("\nFAIL —", outcome.message)
    _print_failure(outcome)
    return 1


def main() -> int:
    ap = argparse.ArgumentParser(description="THE GOSSIP CHAIN — verify solutions from VS Code / terminal.")
    sub = ap.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="write starter files into the workspace")
    p_init.add_argument("--dir", default=".", help="directory (default: current)")
    p_init.add_argument("--phase1-out", default="participant_phase1.py", dest="phase1_out")
    p_init.add_argument("--phase2-out", default="participant_phase2.py", dest="phase2_out")
    p_init.add_argument("-f", "--force", action="store_true", help="overwrite existing files")

    p1 = sub.add_parser("phase1", help="verify Phase 1 (Spotlight Counter)")
    p1.add_argument("--file", default="participant_phase1.py", help="path to Python source")

    p2 = sub.add_parser("phase2", help="verify Phase 2 (Gossip chain)")
    p2.add_argument("--file", default="participant_phase2.py", help="path to Python source")

    args = ap.parse_args()
    if args.command == "init":
        return cmd_init(args)
    if args.command == "phase1":
        return cmd_phase1(args)
    if args.command == "phase2":
        return cmd_phase2(args)
    return 1


if __name__ == "__main__":
    sys.exit(main())
