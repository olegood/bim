#!/usr/bin/env python3
"""Keep the card templates in note-types/ and in Anki the same: compare them, push the repo's text to Anki, or pull
Anki's text into the repo.

    python3 .claude/skills/bim-note-type/scripts/anki_note_type.py diff [type | all]
    python3 .claude/skills/bim-note-type/scripts/anki_note_type.py push [type | all] --token <token from diff>
    python3 .claude/skills/bim-note-type/scripts/anki_note_type.py pull [type | all] [--overwrite]

A note type is one folder: note-types/<folder>/front.html, back.html, styling.css. The folder name is the note type's
name in Anki, and the two HTML files are its one card template. A note-type.json in the folder says otherwise:

    {"name": "gio (and reversed card)", "templates": {"Card 1": ".", "Card 2": "card-2"}}

`name` is the note type's name in Anki, and `templates` maps each card template to the folder that holds its
front.html and back.html ("." is the note type's own folder). `all` is every folder in note-types/; a note type that
only Anki has is listed, and `pull <its name>` brings it in.

The comparison is exact, character for character. Only the template text is read and written: never fields, notes,
cards, or the LaTeX preamble.

- diff: prints what differs and, when a push is possible, the token that `push` needs. Changes nothing.
- push: writes the parts that differ to Anki, then reads them back to check. It refuses when the token no longer
  matches (either side changed since the diff), when the card templates on the two sides don't pair up, when a file
  is missing or empty, or when a front template would show no field. It never creates a note type and never adds,
  removes, or renames a card template or a field. The text it replaces is saved first, in
  backup/note-types/<timestamp>/ (not committed).
- pull: writes Anki's text into the repo files. It changes nothing in Anki and deletes no file. It refuses to
  overwrite a file with uncommitted changes, because git couldn't bring them back, unless --overwrite is given.

Exit code 0 when the run finishes, 1 when it refuses or Anki reports an error, 2 when Anki can't be reached.
Standard library only.
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import subprocess
import sys
import time
import urllib.error
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]  # .claude/skills/bim-note-type/scripts/<this file>
ROOT = REPO / "note-types"
BACKUP_DIR = REPO / "backup" / "note-types"
MANIFEST = "note-type.json"
sys.dont_write_bytecode = True  # no __pycache__ in scripts/
sys.path.insert(0, str(REPO / "scripts"))
from anki_mcp import call, unreachable  # noqa: E402  (the shared Anki helpers)

SIDES = (("Front", "front.html"), ("Back", "back.html"))
STYLING = "styling.css"
# What a template can show that is not a field of the note type.
SPECIAL_FIELDS = {"FrontSide", "Tags", "Type", "Deck", "Subdeck", "Card", "CardFlag"}
FIELD_REF = re.compile(r"\{\{([^{}]*)\}\}")


class Refused(Exception):
    """The run stops before it writes anything."""


# --- model -----------------------------------------------------------------------------------------

@dataclass
class Part:
    """One text of a note type: a side of a card template, or the styling."""
    label: str            # the file, relative to the note type's folder: front.html, card-2/back.html, styling.css
    path: Path
    template: str | None  # the card template's name in Anki; None for the styling
    side: str | None      # Front or Back; None for the styling
    repo: str | None      # None: no such file
    anki: str | None      # None: Anki has no such template, or no such note type

    @property
    def differs(self) -> bool:
        return self.repo is not None and self.anki is not None and self.repo != self.anki


@dataclass
class NoteType:
    folder: Path
    name: str                                # the note type's name in Anki
    in_anki: bool = True
    mapping: dict[str, str] = field(default_factory=dict)  # card template -> its folder ("." or a subfolder)
    manifest: dict | None = None             # note-type.json as it should be after a pull (None: no file needed)
    parts: list[Part] = field(default_factory=list)
    blockers: list[str] = field(default_factory=list)      # why nothing can be pushed
    warnings: list[str] = field(default_factory=list)

    @property
    def label(self) -> str:
        rel = self.folder.relative_to(REPO)
        return self.name if self.name == self.folder.name else f"{self.name} ({rel})"

    @property
    def changed(self) -> list[Part]:
        return [p for p in self.parts if p.differs]

    @property
    def in_sync(self) -> bool:
        return self.in_anki and not self.blockers and all(p.repo == p.anki for p in self.parts)


# --- files -----------------------------------------------------------------------------------------

def read_text(path: Path) -> str | None:
    """The file's text exactly as stored (no newline translation), or None when there is no file."""
    try:
        with open(path, encoding="utf-8", newline="") as f:
            return f.read()
    except FileNotFoundError:
        return None


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "note-type"


def folders() -> list[Path]:
    return sorted(p for p in ROOT.iterdir() if p.is_dir() and not p.name.startswith("."))


def load_manifest(folder: Path) -> dict:
    text = read_text(folder / MANIFEST)
    if text is None:
        return {}
    rel = (folder / MANIFEST).relative_to(REPO)
    try:
        data = json.loads(text)
    except ValueError as exc:
        raise Refused(f"{rel} is not valid JSON: {exc}") from exc
    if not isinstance(data, dict) or set(data) - {"name", "templates"}:
        raise Refused(f"{rel}: expected an object with `name` and/or `templates`")
    if "name" in data and (not isinstance(data["name"], str) or not data["name"].strip()):
        raise Refused(f"{rel}: `name` must be the note type's name in Anki")
    mapping = data.get("templates", {})
    ok = isinstance(mapping, dict) and all(
        isinstance(k, str) and isinstance(v, str) and (v == "." or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", v))
        for k, v in mapping.items())
    if not ok or len(set(mapping.values())) != len(mapping):
        raise Refused(f"{rel}: `templates` must map each card template to \".\" or to a subfolder of its own")
    return data


def manifest_for(folder: Path, name: str, mapping: dict[str, str]) -> dict | None:
    """The note-type.json this folder needs, or None when the defaults say it all."""
    data = {}
    if name != folder.name:
        data["name"] = name
    if len(mapping) > 1 or any(sub != "." for sub in mapping.values()):
        data["templates"] = mapping
    return data or None


def subfolder_for(template: str, taken: set[str]) -> str:
    base = slug(template)
    sub, n = base, 2
    while sub in taken:
        sub, n = f"{base}-{n}", n + 1
    return sub


# --- reading both sides ----------------------------------------------------------------------------

def field_refs(html: str) -> set[str]:
    """The names a template refers to: {{Front}}, {{#Back}}, {{type:Front}} -> Front, Back."""
    names = set()
    for raw in FIELD_REF.findall(html):
        ref = raw.strip()
        if not ref or ref[0] in "!=":  # a comment, a delimiter change
            continue
        name = ref.lstrip("#^/").rsplit(":", 1)[-1].strip()
        if name:
            names.add(name)
    return names


def load(folder: Path, anki_names: list[str], name: str | None = None) -> NoteType:
    """Read one note type from the repo folder and from Anki. `name` is given for a folder that doesn't exist yet."""
    data = load_manifest(folder)
    nt = NoteType(folder=folder, name=name or data.get("name", folder.name))
    listed = data.get("templates")  # None: the folder holds the note type's one card template
    nt.in_anki = nt.name in anki_names

    if nt.in_anki:
        templates = call("model_templates", {"model_name": nt.name})["templates"]
        css = call("model_styling", {"model_name": nt.name})["css"]
        fields = set(call("model_field_names", {"model_name": nt.name})["field_names"])
    else:
        templates, css, fields = {}, None, set()
        nt.blockers.append(f"Anki has no note type named \"{nt.name}\" (this skill never creates one)")

    # Pair the card templates of the two sides.
    if listed is None:
        if len(templates) <= 1:
            nt.mapping = {t: "." for t in templates} or {"": "."}
        else:
            taken: set[str] = set()
            for i, t in enumerate(templates):
                nt.mapping[t] = "." if i == 0 else subfolder_for(t, taken)
                taken.add(nt.mapping[t])
            nt.blockers.append(f"Anki has {len(templates)} card templates ({', '.join(templates)}) and the folder "
                               f"has no {MANIFEST}: pull writes one")
    else:
        nt.mapping = dict(listed)
        for t in templates:
            if t not in nt.mapping:
                nt.mapping[t] = subfolder_for(t, set(nt.mapping.values()))
                nt.blockers.append(f"card template \"{t}\" is in Anki but not in {MANIFEST}: pull adds it")
        for t in listed:
            if nt.in_anki and t not in templates:
                nt.blockers.append(f"card template \"{t}\" is in {MANIFEST} but not in Anki (this skill never adds "
                                   f"or renames a card template)")
    wanted = {t: s for t, s in nt.mapping.items() if t in templates}
    nt.manifest = manifest_for(folder, nt.name, wanted) if nt.in_anki else (data or None)

    for template, sub in nt.mapping.items():
        base = folder if sub == "." else folder / sub
        for side, filename in SIDES:
            label = filename if sub == "." else f"{sub}/{filename}"
            anki = templates.get(template, {}).get(side) if template else None
            nt.parts.append(Part(label, base / filename, template or None, side, read_text(base / filename), anki))
    nt.parts.append(Part(STYLING, folder / STYLING, None, None, read_text(folder / STYLING), css))

    for p in nt.parts:
        if p.repo is None and p.anki is not None:
            nt.blockers.append(f"{p.label} is missing in the repo: pull brings it in")
        elif p.repo is not None and not p.repo.strip() and p.differs:
            nt.blockers.append(f"{p.label} is empty in the repo: an empty file is never pushed")
        elif p.differs and p.side == "Front" and not field_refs(p.repo) - SPECIAL_FIELDS:
            nt.blockers.append(f"{p.label} shows no field of the note type: every card would be blank, and Anki "
                               f"offers blank cards for deletion (Tools → Empty Cards)")
        if p.differs and p.side:
            unknown = sorted(field_refs(p.repo) - SPECIAL_FIELDS - fields)
            if unknown:
                nt.warnings.append(f"{p.label} refers to {', '.join(unknown)}: not a field of \"{nt.name}\" "
                                   f"(fields: {', '.join(sorted(fields))})")
            if p.side == "Front":
                was, now = (field_refs(t) - SPECIAL_FIELDS for t in (p.anki, p.repo))
                if was != now:
                    nt.warnings.append(f"{p.label} changes the fields the front shows ({', '.join(sorted(was))} → "
                                       f"{', '.join(sorted(now))}): a card whose front comes out blank is offered "
                                       f"for deletion by Tools → Empty Cards")
    return nt


def select(what: str, anki_names: list[str], pulling: bool) -> list[NoteType]:
    """The note types the argument names: a folder, a note type's name, or `all` (every folder)."""
    found = folders()
    if what == "all":
        return [load(f, anki_names) for f in found]
    for f in found:
        if what in (f.name, load_manifest(f).get("name")):
            return [load(f, anki_names)]
    if what in anki_names:
        if not pulling:
            raise Refused(f"\"{what}\" is in Anki but has no folder in note-types/: `pull \"{what}\"` brings it in")
        folder = ROOT / slug(what)
        if folder.exists():
            raise Refused(f"{folder.relative_to(REPO)} already exists and holds another note type")
        return [load(folder, anki_names, name=what)]
    known = ", ".join(f.name for f in found)
    raise Refused(f"no note type \"{what}\": folders in note-types/ are {known}; Anki has {', '.join(anki_names)}")


def token(types: list[NoteType]) -> str:
    """A fingerprint of both sides of everything selected: push runs only on the state the diff showed."""
    state = [[nt.name, sorted(nt.blockers), [[p.label, p.template, p.repo, p.anki] for p in nt.parts]]
             for nt in types]
    return hashlib.sha256(json.dumps(state, ensure_ascii=False).encode()).hexdigest()[:12]


# --- diff ------------------------------------------------------------------------------------------

def part_state(p: Part) -> str:
    if p.repo is None and p.anki is None:
        return "missing on both sides"
    if p.repo is None:
        return "in Anki, not in the repo"
    if p.anki is None:
        return "in the repo, not in Anki"
    if p.repo == p.anki:
        return "same"
    ops = [line[:1] for line in difflib.ndiff(p.anki.splitlines(keepends=True), p.repo.splitlines(keepends=True))]
    return f"differs (lines only in Anki: {ops.count('-')}, only in the repo: {ops.count('+')})"


def unified(p: Part) -> list[str]:
    """The diff as a push would apply it: `-` lines are in Anki now, `+` lines are in the repo."""
    where = f"template \"{p.template}\" {p.side}" if p.side else "styling"
    lines = []
    for line in difflib.unified_diff(p.anki.splitlines(keepends=True), p.repo.splitlines(keepends=True),
                                     f"Anki: {where}", f"repo: {p.path.relative_to(REPO)}"):
        if line.endswith("\n"):
            lines.append(line.rstrip("\n").replace("\r", "␍"))
        else:
            lines += [line, "\\ No newline at end"]
    return lines


def print_diff(types: list[NoteType], anki_names: list[str], whole: bool) -> None:
    for nt in types:
        if nt.in_sync:
            print(f"{nt.label}: in sync ({len(nt.parts)} parts)")
            continue
        print(f"{nt.label}: {len(nt.changed)} of {len(nt.parts)} parts differ")
        width = max(len(p.label) for p in nt.parts)
        for p in nt.parts:
            print(f"  {p.label:<{width}}  {part_state(p)}")
        for b in nt.blockers:
            print(f"  can't push: {b}")
        for w in nt.warnings:
            print(f"  warning: {w}")
        for p in nt.changed:
            print()
            print("\n".join(unified(p)))
        print()
    if whole:
        names = {nt.name for nt in types}
        extra = [n for n in anki_names if n not in names]
        if extra:
            print(f"In Anki, not in the repo: {', '.join(extra)} (`pull <name>` brings one in)")
    if all(nt.in_sync for nt in types):
        print("No differences: the repo and Anki match.")
        return
    pushable = [nt for nt in types if nt.changed and not nt.blockers]
    blocked = [nt for nt in types if nt.blockers]
    if blocked:
        print(f"Push is blocked for: {', '.join(nt.folder.name for nt in blocked)} (see \"can't push\" above).")
    if pushable and not blocked:
        print(f"Push token: {token(types)}")
    elif pushable:
        print(f"To push the rest, diff and push one note type at a time: "
              f"{', '.join(nt.folder.name for nt in pushable)}.")


# --- push ------------------------------------------------------------------------------------------

def push(types: list[NoteType], given: str | None) -> None:
    blocked = [nt for nt in types if nt.blockers]
    if blocked:
        why = "; ".join(f"{nt.folder.name}: {b}" for nt in blocked for b in nt.blockers)
        raise Refused(f"nothing written. {why}")
    todo = [nt for nt in types if nt.changed]
    if not todo:
        print("Nothing to push: the repo and Anki match.")
        return
    if not given:
        raise Refused("nothing written. Run `diff` first and pass its token: push writes only what the diff showed.")
    if given != token(types):
        raise Refused("nothing written. The token doesn't match: the repo files or Anki changed since the diff "
                      "(or the diff was for another selection). Run `diff` again and show the user the new one.")

    saved = BACKUP_DIR / time.strftime("%Y%m%d-%H%M%S")
    for nt in todo:
        for p in nt.changed:
            write_text(saved / nt.folder.name / p.label, p.anki)
    print(f"Saved the text being replaced to {saved.relative_to(REPO)}/")

    full_sync = None
    for nt in todo:
        sides: dict[str, dict[str, str]] = {}
        for p in nt.changed:
            if p.side:
                sides.setdefault(p.template, {})[p.side] = p.repo
        if sides:
            result = call("update_model_templates", {"model_name": nt.name, "templates": sides})
            full_sync = result.get("will_force_full_sync", full_sync)
        css = next((p for p in nt.changed if p.side is None), None)
        if css:
            result = call("update_model_styling", {"model_name": nt.name, "css": css.repo})
            full_sync = result.get("will_force_full_sync", full_sync)

        templates = call("model_templates", {"model_name": nt.name})["templates"]
        now_css = call("model_styling", {"model_name": nt.name})["css"]
        for p in nt.changed:
            now = templates.get(p.template, {}).get(p.side) if p.side else now_css
            if now != p.repo:
                raise Refused(f"{nt.name} {p.label}: Anki doesn't hold the text that was sent. The earlier text is "
                              f"in {saved.relative_to(REPO)}/. Run `diff` to see what Anki holds now.")
            print(f"Pushed {nt.name}: {p.label}")

    print(f"will_force_full_sync: {json.dumps(full_sync)}")
    if full_sync:
        print("The next sync will be a full one-way sync. It is collection-wide and may come from an earlier change, "
              "not this one: the user decides the direction in Anki.")


# --- pull ------------------------------------------------------------------------------------------

def uncommitted(paths: list[Path]) -> list[Path]:
    """The files git couldn't bring back: changed since the last commit, or never committed."""
    if not paths:
        return []
    try:
        cmd = ["git", "-C", str(REPO), "status", "--porcelain", "-z", "--untracked-files=all", "--", *map(str, paths)]
        out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return paths  # can't tell, so treat them all as unsafe to overwrite
    dirty = {REPO / entry[3:] for entry in out.split("\0") if entry}
    return [p for p in paths if p in dirty]


def pull(types: list[NoteType], overwrite: bool) -> None:
    missing = [nt for nt in types if not nt.in_anki]
    if missing:
        raise Refused(f"nothing written. Not in Anki: {', '.join(nt.name for nt in missing)}")
    writes: list[tuple[Path, str]] = []
    for nt in types:
        writes += [(p.path, p.anki) for p in nt.parts if p.anki is not None and p.repo != p.anki]
        want = json.dumps(nt.manifest, indent=2, ensure_ascii=False) + "\n" if nt.manifest else None
        if want and want != read_text(nt.folder / MANIFEST):
            writes.append((nt.folder / MANIFEST, want))
        for p in nt.parts:
            if p.anki is None and p.repo is not None:
                print(f"Left alone: {p.path.relative_to(REPO)} (its card template is not in Anki)")
    if not writes:
        print("Nothing to pull: the repo and Anki match.")
        return
    at_risk = uncommitted([path for path, _ in writes if path.exists()])
    if at_risk and not overwrite:
        files = ", ".join(str(p.relative_to(REPO)) for p in at_risk)
        raise Refused(f"nothing written. These files have uncommitted changes that a pull would replace, and git "
                      f"couldn't bring them back: {files}. Commit or stash them, or pass --overwrite once the user "
                      f"agrees to lose them.")
    for path, text in writes:
        write_text(path, text)
        print(f"Wrote {path.relative_to(REPO)}")
    print("Nothing changed in Anki. Review with `git diff note-types/` (and `git status` for new files).")


# --- main ------------------------------------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    for cmd, text in (("diff", "compare the repo with Anki; change nothing"),
                      ("push", "write the repo's text to Anki"),
                      ("pull", "write Anki's text into the repo files")):
        p = sub.add_parser(cmd, help=text)
        p.add_argument("type", nargs="?", default="all", help="a folder in note-types/, a note type's name, or all")
        if cmd == "push":
            p.add_argument("--token", help="the push token the diff printed")
        if cmd == "pull":
            p.add_argument("--overwrite", action="store_true", help="replace files that have uncommitted changes")
    args = ap.parse_args()
    try:
        anki_names = call("model_names")["modelNames"]
        types = select(args.type, anki_names, pulling=args.command == "pull")
        if args.command == "diff":
            print_diff(types, anki_names, whole=args.type == "all")
        elif args.command == "push":
            push(types, args.token)
        else:
            pull(types, args.overwrite)
    except Refused as exc:
        print(f"Refused: {exc}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, ConnectionError, TimeoutError) as exc:
        print(f"Can't reach Anki ({exc}). {unreachable('compare the note types')}", file=sys.stderr)
        return 2
    except RuntimeError as exc:  # the add-on refused a call
        print(f"Anki reported an error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
