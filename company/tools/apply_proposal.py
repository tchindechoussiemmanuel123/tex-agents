#!/usr/bin/env python3
"""
Apply an approved improvement proposal. RUN THIS YOURSELF in a terminal.
Agents are not allowed to run it (permission deny + guard hook).

    python3 company/tools/apply_proposal.py proposals/2026-12-12-market-data-dates.md

It shows each change as a diff, asks you to type YES, applies it, and
records the change in company/registers/decisions.md. Undo any change
later with git (for example: git revert <commit>).
"""
import datetime
import difflib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BLOCK = re.compile(
    r"FILE:\s*(?P<file>\S+)\s*\nFIND:\s*\n```[a-z]*\n(?P<find>.*?)\n```\s*\nREPLACE:\s*\n```[a-z]*\n(?P<replace>.*?)\n```",
    re.S,
)
NEVER = (".claude/hooks/", ".claude/settings.json", "company/tools/", "audit/")


def main(path):
    text = open(path, encoding="utf-8").read()
    changes = list(BLOCK.finditer(text))
    if not changes:
        sys.exit("No FILE/FIND/REPLACE blocks found. See proposals/README.md for the format.")
    planned = []
    for m in changes:
        rel = m["file"].strip()
        full = os.path.normpath(os.path.join(ROOT, rel))
        if not full.startswith(ROOT + os.sep):
            sys.exit(f"Refused: {rel} is outside the project.")
        if rel.startswith(NEVER):
            sys.exit(f"Refused: proposals may never change {rel}. Edit security files by hand.")
        original = open(full, encoding="utf-8").read()
        count = original.count(m["find"])
        if count != 1:
            sys.exit(f"Refused: the FIND text appears {count} times in {rel} (it must appear exactly once).")
        updated = original.replace(m["find"], m["replace"])
        diff = difflib.unified_diff(original.splitlines(), updated.splitlines(), f"a/{rel}", f"b/{rel}", lineterm="", n=2)
        print("\n".join(diff), "\n")
        planned.append((rel, full, updated))
    if input(f"Apply {len(planned)} change(s)? Type YES to confirm: ").strip() != "YES":
        sys.exit("Nothing changed.")
    for rel, full, updated in planned:
        with open(full, "w", encoding="utf-8") as f:
            f.write(updated)
    with open(os.path.join(ROOT, "company", "registers", "decisions.md"), "a", encoding="utf-8") as f:
        f.write(f"| {datetime.date.today()} | {os.path.basename(path)} | Applied improvement proposal to: "
                f"{', '.join(r for r, _, _ in planned)} | 0 | Applied with apply_proposal.py |\n")
    print("Done. Now commit: git add -A && git commit -m \"Apply proposal\" && git push")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
