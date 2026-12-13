"""Class guard: a fix names the class of cases it cures, not only the case seen.

A defect is usually one instance of a cause that other paths share: another
tool, prompt, channel or parameter built the same way. The fix that makes the
reported case pass and leaves the siblings broken comes back next week from a
different door. See AGENTS.md, «Class rule».

Real case, 2026-12-13, AgentsLab. «fai 4 immagini» stopped with an empty
reply: one prompt told the model «restituisci action=clarify» with no shape and
the model wrote those words literally. The first fix corrected that prompt
only; two more prompts described the same clarify protocol in their own words,
and Antonio had to ask, again, for one contract for every tool.

The rule, at the commit: a `fix` commit carries a line

    Classe: <the cause, the other places that share it and what this commit
    covers; or why the case is really unique>

(`Class:` is accepted too). The guard cannot judge the content: it makes the
search happen before the commit and leaves it written where a reviewer reads.

Usage (commit-msg hook): python scripts/check_fix_class.py --commit-msg FILE
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

_FIX_SUBJECT = re.compile(r"^fix(\([^)]*\))?!?:", re.IGNORECASE)
_CLASS_LINE = re.compile(r"^(Classe|Class):\s*\S", re.IGNORECASE | re.MULTILINE)


def missing_class(message: str) -> bool:
    """True when a fix commit does not say which class of cases it covers."""
    lines = [line for line in message.splitlines() if not line.startswith("#")]
    subject = next((line.strip() for line in lines if line.strip()), "")
    if not _FIX_SUBJECT.match(subject):
        return False
    return not _CLASS_LINE.search("\n".join(lines))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--commit-msg", required=True, type=Path)
    args = parser.parse_args(argv)
    message = args.commit_msg.read_text(encoding="utf-8", errors="replace")
    if not missing_class(message):
        return 0
    print(
        "[class] a fix commit names the class it cures: add a line\n"
        "  Classe: <cause, other places that share it, what this commit covers;"
        " or why the case is unique>\n"
        "  (AGENTS.md, «Class rule»)",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
