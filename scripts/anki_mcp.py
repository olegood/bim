#!/usr/bin/env python3
"""The one place that knows how to reach Anki: through the AnkiMCP add-on, or as a private copy of the collection file.

Every skill that needs Anki runs `check` before anything else, and every script that reads Anki calls `call()`.
The server address comes from the `anki` entry in .mcp.json, so a port change there reaches everything.

What no add-on tool returns (a whole deck preset, the review log) is read from a copy of the collection file:
`collection_path()` finds the file and `copy_collection()` copies it, so a running Anki is never touched.

Usage (from anywhere):
    python3 scripts/anki_mcp.py check                         # status line + what to do next
    python3 scripts/anki_mcp.py check --for "fix cards"       # names the task in the "start Anki" message
    python3 scripts/anki_mcp.py check --exit-code             # exit 0 when Anki answers, 2 when it doesn't

`check` prints exactly one of three states on its first line:
    ANKI UP      the server answered a read-only list_decks call
    ANKI CLOSED  the Anki app isn't running
    ANKI NO-MCP  Anki is running, but the AnkiMCP server doesn't answer at the address in .mcp.json

Without --exit-code it always exits 0, so a skill can inject its output when it loads (a non-zero exit would abort
the skill). Standard library only.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DEFAULT_URL = "http://127.0.0.1:3141/"
SETUP_DOC = "docs/ANKI_MCP.md"
ANKI_BASE = Path.home() / "Library/Application Support/Anki2"


def server_url() -> str:
    """The `anki` server's URL from .mcp.json, or the add-on's default."""
    try:
        return json.loads((REPO / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]["anki"]["url"]
    except (OSError, ValueError, KeyError):
        return DEFAULT_URL


URL = server_url()


def call(name: str, arguments: dict | None = None, timeout: float = 120):
    """Call one AnkiMCP tool and return its structured result.

    Raises OSError when nothing answers (Anki closed or the server off), RuntimeError when the tool reports an error."""
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                       "params": {"name": name, "arguments": arguments or {}}}).encode()
    req = urllib.request.Request(URL, data=body, headers={
        "Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8")
    payloads = [line[5:].strip() for line in raw.splitlines() if line.startswith("data:")] or [raw]
    msg = json.loads(payloads[-1])
    if "error" in msg:
        raise RuntimeError(f"{name}: {msg['error']}")
    result = msg["result"]
    if result.get("isError"):
        raise RuntimeError(f"{name}: {result['content'][0]['text']}")
    return result.get("structuredContent") or json.loads(result["content"][0]["text"])


def anki_running() -> bool:
    """Whether the Anki app is running (macOS process name `Anki`)."""
    try:
        return subprocess.run(["pgrep", "-x", "Anki"], capture_output=True).returncode == 0
    except OSError:
        return False


def collection_path(profile: str | None = None) -> Path:
    """The profile's collection file. Without a profile name: the only profile that has a collection."""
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


def copy_collection(path: Path, tmp: Path) -> Path:
    """Copy the collection file and its -wal into tmp, and return the copy's path. Works while Anki runs.

    The copy holds every card: keep it in a temporary folder, delete it afterwards, and never write it into the
    repo."""
    for suffix in ("", "-wal"):
        src = Path(f"{path}{suffix}")
        if src.exists():
            shutil.copy2(src, tmp / src.name)
    return tmp / path.name


def status() -> tuple[str, str]:
    """(state, detail): state is UP, CLOSED, or NO-MCP."""
    try:
        decks = call("list_decks", timeout=10)
    except (OSError, ValueError, RuntimeError, KeyError) as exc:
        if isinstance(exc, urllib.error.HTTPError) or not isinstance(exc, OSError) or anki_running():
            return "NO-MCP", str(exc)
        return "CLOSED", str(exc)
    n = len(decks.get("decks", decks) if isinstance(decks, dict) else decks)
    return "UP", f"{n} deck(s)"


def unreachable(task: str = "go on") -> str:
    """The one-line message for a script that couldn't reach Anki."""
    state, _ = status()
    if state == "NO-MCP":
        return (f"Anki is running, but the AnkiMCP server doesn't answer at {URL}: check Tools → AnkiMCP Server "
                f"Settings… (see {SETUP_DOC}).")
    return f"Anki is closed: start Anki to {task} (see {SETUP_DOC})."


def check(task: str) -> str:
    state, detail = status()
    if state == "UP":
        return "\n".join([
            f"ANKI UP: the AnkiMCP server at {URL} answered ({detail}).",
            "Next: load the mcp__anki__* tools this skill uses with ToolSearch (they may be deferred), then go on. "
            "If ToolSearch finds no mcp__anki__ tools, or a call fails to connect, this session isn't connected to "
            "the server: tell the user \"Anki is running, but the `anki` MCP server isn't connected to this session: "
            "reconnect it from /mcp, then try again.\" and stop.",
        ])
    if state == "NO-MCP":
        return "\n".join([
            f"ANKI NO-MCP: Anki is running, but the AnkiMCP server doesn't answer at {URL} ({detail}).",
            f"Next: tell the user \"Anki is running, but its AnkiMCP server doesn't answer: check Tools → AnkiMCP "
            f"Server Settings… (see {SETUP_DOC}), then try again.\" and stop, unless this skill says how to go on "
            "without Anki.",
        ])
    return "\n".join([
        "ANKI CLOSED: the Anki app isn't running.",
        f"Next: tell the user \"Start Anki to {task} (see {SETUP_DOC}).\" and stop, unless this skill says how to go "
        "on without Anki.",
    ])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="report whether Anki answers, and what to do next")
    c.add_argument("--for", dest="task", default="go on", help="the task, for the 'start Anki to …' message")
    c.add_argument("--exit-code", action="store_true", help="exit 2 unless Anki answers")
    args = ap.parse_args()
    out = check(args.task)
    print(out)
    return 2 if args.exit_code and not out.startswith("ANKI UP") else 0


if __name__ == "__main__":
    sys.exit(main())
