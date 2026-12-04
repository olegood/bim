#!/usr/bin/env python3
"""How many cards bim-groom may reset today without swamping the review queue.

Every change to a card's Front or Back resets the card (card_forget), so each groomed card comes back as a new card
with its learning reviews. The budget keeps that load in proportion to the user's own review load, and keeps the
queue of waiting new cards within one day's new-card limit, so every reset card is shown within a day whatever the
deck's new-card gather order.

Inputs, all read-only:
- the Default preset's new cards/day, from backup/anki-default-preset.json (or --new-per-day)
- the cards in the deck, through the AnkiMCP add-on (cards_stats, find_notes)
- today's entries in backup/groom-log/ (each one's "cost": active new cards it introduced)

Usage (from the repo root, Anki running):
    python3 .claude/skills/bim-groom/scripts/groom_budget.py
    python3 .claude/skills/bim-groom/scripts/groom_budget.py --cap 8 --json

Exit code 0 with the budget (0 is a valid answer), 2 when Anki can't be reached. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
PRESET = REPO / "backup" / "anki-default-preset.json"
LOG_DIR = REPO / "backup" / "groom-log"
ANKI_MCP_URL = "http://127.0.0.1:3141/"


def call(name: str, arguments: dict):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                       "params": {"name": name, "arguments": arguments}}).encode()
    req = urllib.request.Request(ANKI_MCP_URL, data=body, headers={
        "Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        raw = resp.read().decode("utf-8")
    payloads = [line[5:].strip() for line in raw.splitlines() if line.startswith("data:")] or [raw]
    msg = json.loads(payloads[-1])
    if "error" in msg:
        raise RuntimeError(f"{name}: {msg['error']}")
    result = msg["result"]
    if result.get("isError"):
        raise RuntimeError(f"{name}: {result['content'][0]['text']}")
    return result.get("structuredContent") or json.loads(result["content"][0]["text"])


def count(query: str) -> int:
    return call("find_notes", {"query": query, "limit": 1})["total"]


def deck_load(deck: str) -> dict:
    """Active cards by state, and the steady-state reviews per day (sum of 1/interval over review cards)."""
    new = learning = review = 0
    due_today = 0
    per_day = 0.0
    offset = 0
    while True:
        page = call("cards_stats", {"deck": deck, "limit": 1000, "offset": offset})
        for c in page["cards"]:
            q = c["queue"]
            if q == 0:
                new += 1
            elif q in (1, 3):
                learning += 1
            elif q == 2:
                review += 1
                per_day += 1 / max(c.get("ivl") or 1, 1)
            if q >= 1 and c.get("dueToday"):
                due_today += 1
        if not page.get("hasMore"):
            break
        offset += 1000
    return {"new": new, "learning": learning, "review": review, "due_today": due_today, "baseline": per_day}


def groomed_today() -> int:
    stamp = date.today().strftime("%Y%m%d")
    total = 0
    for path in LOG_DIR.glob(f"*-{stamp}-*.json"):
        try:
            total += int(json.loads(path.read_text(encoding="utf-8")).get("cost", 1))
        except (ValueError, OSError):
            total += 1
    return total


def budget(deck: str, new_per_day: int, cap: int | None) -> dict:
    load = deck_load(deck)
    overdue = count(f'"deck:{deck}" prop:due<0 -is:suspended')
    used = groomed_today()
    baseline = load["baseline"]
    reasons = []

    # Daily cap: about a quarter of the usual daily reviews, since a new card costs roughly 3-5 reviews in its first
    # days. At least 2, at most half the new-card limit (the rest stays for fresh cards).
    auto_cap = max(2, min(new_per_day // 2, round(baseline / 4)))
    day_cap = cap if cap is not None else auto_cap
    reasons.append(f"daily cap {day_cap}" + ("" if cap is not None else
                   f" (≈ a quarter of your ~{baseline:.0f} reviews/day, at most half of {new_per_day} new/day)"))

    left = day_cap - used
    if used:
        reasons.append(f"{used} already groomed today")

    room = new_per_day - load["new"]
    if room < left:
        reasons.append(f"{load['new']} new cards already waiting; the queue stays within one day's limit "
                       f"({new_per_day}), so every reset card is shown tomorrow")
    left = min(left, room)

    if overdue >= max(5, round(baseline)):
        reasons.append(f"{overdue} overdue cards: catch up on reviews first")
        left = 0
    elif load["due_today"] > 1.5 * max(baseline, 1):
        reasons.append(f"{load['due_today']} cards due today, well above your usual ~{baseline:.0f}: half budget")
        left = left // 2

    return {
        "budget": max(0, left),
        "deck": deck,
        "new_per_day": new_per_day,
        "daily_cap": day_cap,
        "groomed_today": used,
        "waiting_new": load["new"],
        "learning": load["learning"],
        "due_today": load["due_today"],
        "overdue": overdue,
        "baseline_reviews_per_day": round(baseline, 1),
        "reasons": reasons,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--deck", default="default")
    ap.add_argument("--new-per-day", type=int, help="new cards/day (default: from the preset backup)")
    ap.add_argument("--cap", type=int, help="override the automatic daily cap")
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    args = ap.parse_args()

    new_per_day = args.new_per_day
    if new_per_day is None:
        new_per_day = json.loads(PRESET.read_text(encoding="utf-8"))["preset"]["new"]["perDay"]
    try:
        result = budget(args.deck, new_per_day, args.cap)
    except OSError as exc:
        print(f"Can't reach Anki at {ANKI_MCP_URL} ({exc}). Start Anki (see docs/ANKI_MCP.md).", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=1, ensure_ascii=False))
    else:
        print(f"Groom budget today: {result['budget']} card reset(s)")
        for r in result["reasons"]:
            print(f"  - {r}")
        print(f"  ({result['due_today']} due today, {result['overdue']} overdue, {result['waiting_new']} new waiting, "
              f"{result['learning']} in learning)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
