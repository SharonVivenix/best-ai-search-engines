#!/usr/bin/env python3
"""
Route a job to a tool using tools.yaml.

    python route.py --list                    show every job key
    python route.py --job cited-research      the tool filed for that job
    python route.py --job brand-visibility    the monitor
    python route.py --budget 10               everything with an entry price at or under 10
    python route.py --budget 10 --role engine

Exit code 0 when something matched, 1 when nothing did, 2 on a bad argument.
An engine job also prints the monitor line, because an engine answer tells you
nothing about whether your own brand appears in it.
"""
from __future__ import annotations

import argparse
import sys

from render_table import load, price_cell


def jobs(tools: list[dict]) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for t in tools:
        for j in t["jobs"]:
            out.setdefault(j, []).append(t)
    return out


def line(t: dict) -> str:
    return f"{t['name']:<24} {t['role']:<8} {price_cell(t)}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true", help="show every job key")
    ap.add_argument("--job", help="job key, see --list")
    ap.add_argument("--budget", type=float, help="maximum entry price per month")
    ap.add_argument("--role", choices=["monitor", "engine"], help="limit to one role")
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
    if args.role:
        picked = [t for t in picked if t["role"] == args.role]
    if args.budget is not None:
        picked = [t for t in picked if t.get("price") is not None and t["price"] <= args.budget]

    if not picked:
        print("no tool matches", file=sys.stderr)
        return 1

    for t in sorted(picked, key=lambda t: (t.get("price") is None, t.get("price") or 0)):
        print(line(t))

    if args.job and all(t["role"] == "engine" for t in picked):
        for m in (t for t in tools if t["role"] == "monitor"):
            print(f"\nto see whether your brand shows up in these answers: {line(m)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
