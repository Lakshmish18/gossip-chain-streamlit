"""Plain-text / markdown hints for Python tracebacks — shared by Streamlit UI and terminal verifier."""

from __future__ import annotations


def explain_python_traceback(blob: str) -> str:
    """Short traceback explanation for beginners (like reading terminal output)."""
    t = (blob or "").strip()
    if not t:
        return "**What happened:** Python didn’t return a detailed traceback string."

    tl = t.lower()

    if "syntaxerror" in tl:
        return (
            "**What happened — syntax error**\n\n"
            "Python could not parse the code.\nOften: missing `:` after `if`/`for`/`def`, unpaired parentheses/brackets/braces,"
            " a typo in keywords, or a string quote that never closes."
        )
    if "indentationerror" in tl:
        return (
            "**What happened — indentation error**\n\n"
            "`if`/`def`/`for` bodies must be indented deeper than their header.\nMixed tabs/spaces also triggers this."
        )
    if "taberror" in tl:
        return "**What happened — tab/space mix**\n\nUse only spaces **or** only tabs for indentation, not both."
    if "nameerror" in tl:
        return (
            "**What happened — name error**\n\n"
            "A variable or function name Python doesn’t know yet — commonly a typo or spelling mismatch."
        )
    if "typeerror" in tl:
        return (
            "**What happened — type error**\n\n"
            "Values were combined or called in an impossible way — wrong arity, incompatible `+`/`*`, operating on `None`, etc."
        )
    if "valueerror" in tl:
        return "**What happened — value error**\n\nSomething was fed in that can’t satisfy the operation you asked for."
    if "attributeerror" in tl:
        return "**What happened — attribute error**\n\nThat object has no `.method`/attribute named that way."
    if "keyerror" in tl:
        return "**What happened — key error**\n\nLooked up a dictionary key that was never inserted."
    if "indexerror" in tl:
        return "**What happened — index error**\n\nIndexed past the length of that list/str/tuple slice."
    if "zerodivisionerror" in tl:
        return "**What happened — division / modulo by zero**"
    if "recursionerror" in tl:
        return "**What happened — recursion**\n\nA function kept nesting calls without reaching a stopping case."
    if "modulenotfounderror" in tl or "importerror" in tl:
        return "**What happened — import**\n\nThat module isn’t available in this verifier environment (stay with the standard library)."

    return (
        "**How to read the traceback**\n\n"
        "Start **from the bottom**: the lowest frame mentions the executing line;\n"
        "the exception type at the very end matches Python’s glossary (`TypeError`, `NameError`, …)."
    )
