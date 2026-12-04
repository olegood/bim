#!/usr/bin/env python3
"""Back up, compare, and restore Anki's 'Default' deck-options preset.

    python3 .claude/skills/bim-preset/scripts/anki_preset.py diff     # collection vs the backup (Anki may run)
    python3 .claude/skills/bim-preset/scripts/anki_preset.py dump     # overwrite the backup (Anki may run)
    python3 .claude/skills/bim-preset/scripts/anki_preset.py restore  # backup -> collection (Anki must be closed)

The backup (backup/anki-default-preset.json at the repo root) holds:
  - the preset in Anki's own deck-config format: daily limits, new cards, lapses, display order,
    FSRS, burying, audio, timers, auto advance, easy days, advanced;
  - the collection-wide switches on the Deck Options page;
  - the decks that use the preset and their "This deck" limit overrides.
Nothing else is read or written: no notes, cards, or scheduling.

Runtime: needs the `anki` Python package at the same version as the installed Anki.app, so that no
setting newer than the package is dropped. If the current interpreter doesn't have it, the script
re-runs itself through `uv run --with anki==<app version>`.
"""

import argparse
import json
import os
import plistlib
import shutil
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

PRESET_ID = 1  # 'Default'; Anki never deletes it
REPO = Path(__file__).resolve().parents[4]  # .claude/skills/bim-preset/scripts/<this file>
BACKUP = REPO / "backup" / "anki-default-preset.json"
sys.dont_write_bytecode = True  # no __pycache__ in scripts/
sys.path.insert(0, str(REPO / "scripts"))
from anki_mcp import anki_running  # noqa: E402  (the shared "is Anki running" check)

ANKI_APP = Path("/Applications/Anki.app")
ANKI_BASE = Path.home() / "Library/Application Support/Anki2"
COLLECTION_KEYS = [
    "fsrs",
    "fsrsHealthCheck",
    "loadBalancerEnabled",
    "applyAllParentLimits",
    "newCardsIgnoreReviewLimit",
]
DECK_KEYS = ["conf", "reviewLimit", "newLimit", "reviewLimitToday", "newLimitToday", "desiredRetention"]
VOLATILE = {"mod", "usn"}
BOOTSTRAP_ENV = "BIM_ANKI_PRESET_BOOTSTRAPPED"


# --- runtime -----------------------------------------------------------------------------------


def app_version() -> str:
    with open(ANKI_APP / "Contents/Info.plist", "rb") as f:
        return plistlib.load(f)["CFBundleShortVersionString"]


def same_version(a: str, b: str) -> bool:
    """'26.09.5' (anki package) and '26.9.5' (Anki.app) are the same release."""
    try:
        return [int(x) for x in a.split(".")] == [int(x) for x in b.split(".")]
    except ValueError:
        return a == b


def ensure_runtime() -> None:
    """Make sure `anki` at the app's version is importable, re-running under uv if it isn't."""
    want = app_version()
    try:
        from anki.buildinfo import version

        if same_version(version, want):
            return
        problem = f"anki {version} is importable but Anki.app is {want}"
    except ImportError:
        problem = "the anki package is not importable"
    if os.environ.get(BOOTSTRAP_ENV):
        sys.exit(f"error: {problem}, even under uv.")
    if not shutil.which("uv"):
        sys.exit(f"error: {problem}, and uv is not installed to fetch anki=={want}.")
    os.environ[BOOTSTRAP_ENV] = "1"
    cmd = ["uv", "run", "--quiet", "--no-project", "--with", f"anki=={want}", "python", "-I", __file__, *sys.argv[1:]]
    os.execvp("uv", cmd)


def collection_path(profile: str | None) -> Path:
    if profile:
        path = ANKI_BASE / profile / "collection.anki2"
        if not path.exists():
            sys.exit(f"error: no collection at {path}")
        return path
    found = sorted(ANKI_BASE.glob("*/collection.anki2"))
    if len(found) != 1:
        names = ", ".join(p.parent.name for p in found) or "none"
        sys.exit(f"error: pass --profile; profiles with a collection: {names}")
    return found[0]


def open_copy(path: Path, tmp: Path):
    """Open a private copy of the collection, so a running Anki is never touched."""
    from anki.collection import Collection

    for suffix in ("", "-wal"):
        src = Path(f"{path}{suffix}")
        if src.exists():
            shutil.copy2(src, tmp / src.name)
    return Collection(str(tmp / path.name))


# --- snapshot / diff / apply -------------------------------------------------------------------


def snapshot(col) -> dict:
    from anki.buildinfo import version

    return {
        "_about": "Anki 'Default' deck-options preset (id 1). Restore with the bim-preset skill.",
        "exported": date.today().isoformat(),
        "anki_version": version,
        "preset": col.decks.get_config(PRESET_ID),
        "collection": {k: col.get_config(k, None) for k in COLLECTION_KEYS},
        "decks": [
            {"id": d["id"], "name": d["name"], **{k: d[k] for k in DECK_KEYS if k in d}}
            for d in col.decks.all()
            if not d.get("dyn") and d.get("conf") == PRESET_ID
        ],
    }


def flatten(value, prefix=""):
    if isinstance(value, dict):
        out = {}
        for k, v in value.items():
            if k not in VOLATILE:
                out.update(flatten(v, f"{prefix}.{k}" if prefix else k))
        return out
    return {prefix: value}


def changes(current: dict, backup: dict) -> list[tuple[str, object, object]]:
    """(setting, current value, backup value) for every setting that differs."""
    cur = flatten(current["preset"], "preset") | flatten(current["collection"], "collection")
    bak = flatten(backup["preset"], "preset") | flatten(backup["collection"], "collection")
    cur_decks = {d["id"]: d for d in current["decks"]}
    for deck in backup["decks"]:
        now = cur_decks.get(deck["id"], {})
        for k in DECK_KEYS:
            bak[f"deck[{deck['name']}].{k}"] = deck.get(k)
            cur[f"deck[{deck['name']}].{k}"] = now.get(k)
    return [(k, cur.get(k), bak.get(k)) for k in sorted(cur.keys() | bak.keys()) if cur.get(k) != bak.get(k)]


def print_changes(diff, current_label="current", backup_label="backup") -> None:
    if not diff:
        print("No differences: the collection matches the backup.")
        return
    width = max(len(k) for k, _, _ in diff)
    print(f"{len(diff)} setting(s) differ ({current_label} -> {backup_label}):")
    for key, cur, bak in diff:
        print(f"  {key:<{width}}  {json.dumps(cur)} -> {json.dumps(bak)}")


def apply(col, backup: dict) -> list[str]:
    preset = dict(backup["preset"])
    current = col.decks.get_config(preset["id"])
    if current is None:
        raise RuntimeError(f"preset id {preset['id']} not found")
    preset["mod"], preset["usn"] = current["mod"], current["usn"]
    col.decks.update_config(preset)

    for key, value in backup["collection"].items():
        if value is None:
            col.remove_config(key)
        else:
            col.set_config(key, value)

    missing = []
    for saved in backup["decks"]:
        deck = col.decks.get(saved["id"], default=False)
        if not deck:
            missing.append(saved["name"])
            continue
        for key in DECK_KEYS:
            if key in saved:
                deck[key] = saved[key]
        col.decks.save(deck)
    return missing


# --- commands ----------------------------------------------------------------------------------


def load_backup() -> dict:
    if not BACKUP.exists():
        sys.exit(f"error: no backup at {BACKUP}; run `dump` first.")
    return json.loads(BACKUP.read_text())


def cmd_diff(args) -> None:
    backup = load_backup()
    with tempfile.TemporaryDirectory() as tmp:
        col = open_copy(collection_path(args.profile), Path(tmp))
        try:
            print_changes(changes(snapshot(col), backup))
        finally:
            col.close(downgrade=False)


def cmd_dump(args) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        col = open_copy(collection_path(args.profile), Path(tmp))
        try:
            snap = snapshot(col)
        finally:
            col.close(downgrade=False)
    if BACKUP.exists():
        print_changes(changes(json.loads(BACKUP.read_text()), snap), "old backup", "new backup")
    BACKUP.write_text(json.dumps(snap, indent=2, ensure_ascii=False) + "\n")
    print(f"Wrote {BACKUP}")


def cmd_restore(args) -> None:
    from anki.buildinfo import version
    from anki.collection import Collection

    if anki_running():
        sys.exit("error: Anki is running. Quit Anki (Cmd+Q) and run restore again.")
    backup = load_backup()
    if not same_version(str(backup.get("anki_version")), version):
        print(f"note: backup was made with Anki {backup.get('anki_version')}, restoring with {version}.")

    col = Collection(str(collection_path(args.profile)))
    try:
        before = snapshot(col)
        diff = changes(before, backup)
        print_changes(diff)
        if not diff:
            return
        undo = Path(tempfile.gettempdir()) / f"anki-default-preset.pre-restore-{time.strftime('%Y%m%d-%H%M%S')}.json"
        undo.write_text(json.dumps(before, indent=2, ensure_ascii=False) + "\n")
        missing = apply(col, backup)
        left = changes(snapshot(col), backup)
    finally:
        col.close(downgrade=False)

    print(f"Restored. Settings before the restore saved to {undo}")
    if missing:
        print(f"Decks in the backup but not in the collection (skipped): {', '.join(missing)}")
    if left:
        print_changes(left)
        sys.exit("error: some settings still differ after the restore.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--profile", help="Anki profile name (default: the only profile with a collection)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("diff", help="compare the collection with the backup (Anki may be running)")
    sub.add_parser("dump", help="overwrite the backup with the current settings (Anki may be running)")
    sub.add_parser("restore", help="write the backup into the collection (Anki must be closed)")
    args = parser.parse_args()
    ensure_runtime()
    {"diff": cmd_diff, "dump": cmd_dump, "restore": cmd_restore}[args.command](args)


if __name__ == "__main__":
    main()
