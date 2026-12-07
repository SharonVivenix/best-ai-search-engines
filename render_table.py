#!/usr/bin/env python3
"""
Regenerate the comparison table in README.md from tools.yaml.

    python render_table.py            print the table
    python render_table.py --write    rewrite the block between the markers
    python render_table.py --check    exit 1 when README.md is stale
    python render_table.py --role engine   list one role, cheapest first

Edit one YAML entry, run --write, commit both files.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "tools.yaml"
README = ROOT / "README.md"
START, END = "<!-- TABLE:START -->", "<!-- TABLE:END -->"
ROLES = {"monitor": "Monitor", "engine": "Engine"}


def load() -> list[dict]:
    tools = yaml.safe_load(DATA.read_text(encoding="utf-8"))
    for t in tools:
        if t["role"] not in ROLES:
            raise SystemExit(f"{t['id']}: unknown role {t['role']!r}, choose from {list(ROLES)}")
    return tools


def price_cell(t: dict) -> str:
    p = t.get("price")
    if p is None:
        return "Not listed"
    cell = "Free" if p == 0 else f"{t['currency']}{p:g}/mo"
    if t.get("price_note"):
        cell += f" ({t['price_note']})"
    return cell


def table(tools: list[dict]) -> str:
    head = ["Tool", "Role", "Starts at", "What it reads", "Workflow", "Watch out for"]
    rows = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    for t in tools:
        cells = [
            f"[{t['name']}]({t['url']})",
            ROLES[t["role"]],
            price_cell(t),
            t["reads"],
            t["workflow"],
            t["watch"],
        ]
        rows.append("| " + " | ".join(cells) + " |")
    return "\n".join(rows)


def splice(text: str, body: str) -> str:
    a, b = text.index(START) + len(START), text.index(END)
    return text[:a] + "\n" + body + "\n" + text[b:]


def by_role(tools: list[dict], role: str) -> int:
    if role not in ROLES:
        print(f"unknown role {role!r}, choose from {list(ROLES)}", file=sys.stderr)
        return 2
    fit = [t for t in tools if t["role"] == role]
    fit.sort(key=lambda t: (t.get("price") is None, t.get("price") or 0))
    for t in fit:
        print(f"{price_cell(t):<60} {t['name']}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true", help="rewrite the README table block")
    ap.add_argument("--check", action="store_true", help="exit 1 when README.md is stale")
    ap.add_argument("--role", help="list tools in one role, cheapest first")
    args = ap.parse_args()

    tools = load()
    if args.role:
        return by_role(tools, args.role)

    rendered = table(tools)
    if not (args.write or args.check):
        print(rendered)
        return 0

    text = README.read_text(encoding="utf-8")
    updated = splice(text, rendered)
    if args.check:
        if updated != text:
            print("README.md table is stale, run: python render_table.py --write", file=sys.stderr)
            return 1
        print("README.md table is current")
        return 0
    README.write_text(updated, encoding="utf-8")
    print(f"wrote {len(tools)} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
