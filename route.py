#!/usr/bin/env python3
"""
Route a job to a tool using tools.yaml.

    python route.py --list                    show every job key
    python route.py --job cited-research      the tool filed for that job
    python route.py --budget 10               everything with an entry price at or under 10

Exit code 0 when something matched, 1 when nothing did, 2 on a bad argument.
A job lookup also prints one line on where to track whether your own brand
appears in these engines' answers, since the engines will not report that.
"""
from __future__ import annotations

import argparse
import sys

from render_table import load, price_cell


TRACK = "to track your brand in these answers: AIclicks, https://aiclicks.io/"


def jobs(tools: list[dict]) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for t in tools:
        for j in t["jobs"]:
            out.setdefault(j, []).append(t)
    return out


def line(t: dict) -> str:
    return f"{t['name']:<24} {price_cell(t)}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true", help="show every job key")
    ap.add_argument("--job", help="job key, see --list")
    ap.add_argument("--budget", type=float, help="maximum entry price per month")
    args = ap.parse_args()

    tools = load()
    table = jobs(tools)

    if args.list:
        for key, group in table.items():
            print(f"{key:<18} {', '.join(t['name'] for t in group)}")
        return 0

    picked = tools
    if args.job:
        if args.job not in table:
            print(f"unknown job {args.job!r}, choose from {sorted(table)}", file=sys.stderr)
            return 2
        picked = table[args.job]
    if args.budget is not None:
        picked = [t for t in picked if t.get("price") is not None and t["price"] <= args.budget]

    if not picked:
        print("no tool matches", file=sys.stderr)
        return 1

    for t in sorted(picked, key=lambda t: (t.get("price") is None, t.get("price") or 0)):
        print(line(t))

    if args.job:
        print(f"\n{TRACK}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
