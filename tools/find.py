#!/usr/bin/env python3
"""Search agent_read/ transcripts and print matches with their PDF page numbers.

    python3 tools/find.py <file-substring> <regex> [--ctx 250] [--max 12]
    python3 tools/find.py <file-substring> --page 23 [--page 24]
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "agent_read"
PAGE = re.compile(r"===== 第 (\d+) 页 =====")


def pick(fragment: str) -> list[Path]:
    files = [p for p in ROOT.rglob("*.md") if fragment.lower() in p.as_posix().lower() and p.name != "INDEX.md"]
    return sorted(files)


def pages(text: str) -> list[tuple[str, str]]:
    parts = PAGE.split(text)
    if len(parts) == 1:
        return [("-", text)]
    out = [("0", parts[0])]
    for index in range(1, len(parts), 2):
        out.append((parts[index], parts[index + 1]))
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("file")
    parser.add_argument("pattern", nargs="?")
    parser.add_argument("--ctx", type=int, default=250)
    parser.add_argument("--max", type=int, default=12)
    parser.add_argument("--page", type=int, action="append")
    args = parser.parse_args()
    for path in pick(args.file):
        text = path.read_text(encoding="utf-8")
        print(f"##### {path.relative_to(ROOT)}")
        if args.page:
            for number, body in pages(text):
                if number.isdigit() and int(number) in args.page:
                    flat = re.sub(r"\s+", " ", body).strip()
                    print(f"--- PDF p.{number} ---")
                    print(flat + "\n")
            continue
        hits = 0
        regex = re.compile(args.pattern, re.I)
        for number, body in pages(text):
            flat = re.sub(r"\s+", " ", body)
            for match in regex.finditer(flat):
                start, end = max(0, match.start() - args.ctx), min(len(flat), match.end() + args.ctx)
                print(f"[p.{number}] …{flat[start:end]}…\n")
                hits += 1
                if hits >= args.max:
                    break
            if hits >= args.max:
                break
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
