#!/usr/bin/env python3
"""PreToolUse guard for the Anki MCP server (mcp__anki__*).

Denies every call that destroys data in the Anki collection, whatever the
arguments, and the argument patterns that destroy data through otherwise
safe tools. Also denies the FSRS writes the add-on gets wrong: saving weights,
and setting the maximum interval. Deterministic: no network, no Anki lookups,
standard library only. Fails closed: input it can't read is blocked.

Claude never deletes; it soft-deletes (docs/ANKI_SYSTEM.md › Deleting Cards).
"""
import json
import re
import sys

PREFIX = "mcp__anki__"

# A field that holds only an image or a sound is not empty.
MEDIA = re.compile(r"<(img|audio|video|object|svg)\b|\[sound:", re.I)
NBSP = re.compile(r"&nbsp;|&#160;|&#xa0;|\xa0", re.I)  # the entity in its three spellings, and the character

# Tools whose purpose is to destroy something. Mirrored in .claude/settings.json
# (permissions.deny) and in every skill's `disallowed-tools`.
ALWAYS_DENY = {
    "delete_notes": "deletes notes",
    "delete_media_file": "deletes a media file",
    "model_field_remove": "removes a field and its content from every note of the note type",
    "change_note_type": "can drop field content when the new note type has fewer fields",
    "tag_clear_unused": "deletes tags from the collection",
}

SOFT_DELETE = (
    "Claude never deletes from Anki. To retire a note, soft-delete it: tag "
    "meta::delete-candidate::<reason>, card_set_flag flag 1, card_suspend "
    "(docs/ANKI_SYSTEM.md › Deleting Cards). The user deletes by hand."
)


# The add-on changes one FSRS setting correctly: the desired retention (docs/ANKI_MCP.md › The FSRS tools).
FSRS_BY_HAND = (
    "Through the add-on, Claude changes only the desired retention (set_fsrs_params with desired_retention). "
    "The user changes the rest in Anki's Deck Options (the bim-fsrs skill; docs/ANKI_MCP.md › The FSRS tools)."
)


def deny(reason: str, instead: str = SOFT_DELETE) -> None:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": f"anki_guard: {reason} {instead}",
        }
    }))
    sys.exit(0)


def shows_nothing(value) -> bool:
    """Whether a field value is empty: no text and no media, whatever markup is left (<br>, &nbsp;, <div></div>)."""
    if not isinstance(value, str):
        return False
    if MEDIA.search(value):
        return False
    text = re.sub(r"<[^>]*>", "", value)
    return not NBSP.sub(" ", text).strip()


def blanked_fields(fields) -> list:
    """Names of fields set to a value that shows nothing."""
    if not isinstance(fields, dict):
        return []
    return [k for k, v in fields.items() if shows_nothing(v)]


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
        # Patch mode (field_name + old_str + new_str) puts new_str in place of a snippet. With nothing to put
        # there it can cut a field down to nothing, and the guard can't see the field to rule that out.
        if args.get("old_str") is not None and shows_nothing(args.get("new_str") or ""):
            deny(f"update_note_fields would cut text out of {args.get('field_name')} of note {args.get('id')} and "
                 "put nothing in its place, which can empty the field.",
                 "To shorten a field, send its full new value in `fields`. " + SOFT_DELETE)
    if name == "update_notes":
        for entry in args.get("notes") or []:
            if isinstance(entry, dict):
                blank = blanked_fields(entry.get("fields"))
                if blank:
                    deny(f"update_notes would empty {', '.join(blank)} of note {entry.get('id')}.")

    # Weights saved through the add-on leave every card's stored memory state on the old weights (Anki's own
    # Optimize recomputes them), and set_fsrs_params also expects the wrong number of weights for FSRS-6.
    if name == "optimize_fsrs_params" and args.get("apply_results"):
        deny("optimize_fsrs_params apply_results=true saves weights without recomputing the cards' memory states.",
             FSRS_BY_HAND)
    if name == "set_fsrs_params":
        if args.get("fsrs_params"):
            deny("set_fsrs_params fsrs_params saves weights without recomputing the cards' memory states, and "
                 "checks them against the wrong count for FSRS-6.", FSRS_BY_HAND)
        # The tool reads a negative number as "not given". Its maxIvl is a key Anki ignores.
        cap = args.get("max_interval")
        if cap is not None and not (isinstance(cap, (int, float)) and not isinstance(cap, bool) and cap < 0):
            deny("set_fsrs_params max_interval writes a key Anki ignores: the maximum interval would not change.",
                 FSRS_BY_HAND)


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
