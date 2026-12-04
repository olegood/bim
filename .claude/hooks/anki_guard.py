#!/usr/bin/env python3
"""PreToolUse guard for the Anki MCP server (mcp__anki__*).

Denies every call that destroys data in the Anki collection, whatever the
arguments, and the argument patterns that destroy data through otherwise
safe tools. Deterministic: no network, no Anki lookups, standard library only.
Fails closed: input it can't read is blocked.

Claude never deletes; it soft-deletes (docs/ANKI_SYSTEM.md › Deleting Cards).
"""
import json
import sys

PREFIX = "mcp__anki__"

# Tools whose purpose is to destroy something. Mirrored in .claude/settings.json
# (permissions.deny) and in every skill's `disallowed-tools`.
ALWAYS_DENY = {
    "delete_notes": "deletes notes",
    "delete_media_file": "deletes a media file",
    "model_field_remove": "removes a field and its content from every note of the note type",
    "change_note_type": "can drop field content when the new note type has fewer fields",
    "card_forget": "wipes the cards' review progress",
    "tag_clear_unused": "deletes tags from the collection",
}

SOFT_DELETE = (
    "Claude never deletes from Anki. To retire a note, soft-delete it: tag "
    "meta::delete-candidate::<reason>, card_set_flag flag 1, card_suspend "
    "(docs/ANKI_SYSTEM.md › Deleting Cards). The user deletes by hand."
)


def deny(reason: str) -> None:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": f"anki_guard: {reason} {SOFT_DELETE}",
        }
    }))
    sys.exit(0)


def blanked_fields(fields) -> list:
    """Names of fields set to an empty or whitespace-only value."""
    if not isinstance(fields, dict):
        return []
    return [k for k, v in fields.items() if isinstance(v, str) and not v.strip()]


def check(tool: str, args: dict) -> None:
    name = tool[len(PREFIX):]

    if name in ALWAYS_DENY:
        deny(f"{tool} is blocked: it {ALWAYS_DENY[name]}.")

    # A full sync in either direction overwrites one side of the collection.
    if name == "sync" and args.get("resolve") in ("upload", "download"):
        deny(f"sync resolve={args['resolve']} overwrites a whole collection; the user resolves full syncs in Anki.")

    # Emptying a note's fields is deletion by another route.
    if name == "update_note_fields":
        blank = blanked_fields(args.get("fields"))
        if blank:
            deny(f"update_note_fields would empty {', '.join(blank)} of note {args.get('id')}.")
    if name == "update_notes":
        for entry in args.get("notes") or []:
            if isinstance(entry, dict):
                blank = blanked_fields(entry.get("fields"))
                if blank:
                    deny(f"update_notes would empty {', '.join(blank)} of note {entry.get('id')}.")


def main() -> None:
    try:
        event = json.load(sys.stdin)
        tool = event.get("tool_name") or ""
        args = event.get("tool_input") or {}
        if not isinstance(args, dict):
            args = {}
    except Exception as exc:  # fail closed
        print(f"anki_guard: unreadable hook input ({exc}); blocking.", file=sys.stderr)
        sys.exit(2)

    if tool.startswith(PREFIX):
        check(tool, args)
    sys.exit(0)


if __name__ == "__main__":
    main()
