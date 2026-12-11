#!/usr/bin/env python3
"""Checks the form of a stories document and the shape of every story in it.

    story_format.py <stories file> <story id regex>

The document is, in this order and nothing else:

    # User stories
    <what this document is>
    ## Overview
    <the product in one paragraph>
    ## Roles
    - **<Role>** — <who they are>
    ## Conventions
    <the conventions the stories keep>
    ## <Term>                 (any number, none needed: a notion the stories use)
    ## A. <Epic>
    <what the epic covers>
    ### <Group>
    - **US-A1.** As a <role>, when <one action or event>, <what I get>.

Epics are lettered in alphabetical order; every epic has a description and its
stories in groups, every group at least one story. A story's id carries its
epic's letter, is defined once, and a variant (US-A1b, US-A1c, …) follows its
base story and the variants before it. Its role starts with one of the Roles.
Every id the document cites is defined in it.

A story is defined on one line, a list item, as a single sentence ending with
"." or, when the exact output follows on the next lines, ":". Under it come
only that output and notes; whether they hold a further action is for the
reader to judge, not for this script.

Prints each break of this form, with its line and why, and exits 1 if there is
any.
"""
import re
import sys

FIXED = ["Overview", "Roles", "Conventions"]
EPIC = re.compile(r"## ([A-Z])\. \S")


def strip_spans(text: str) -> str:
    """Drops what may hold sentences of its own: code, quotes, link targets."""
    text = re.sub(r"`[^`]*`", "`…`", text)
    text = re.sub(r"\]\([^)]*\)", "]", text)
    text = re.sub(r'"[^"]*"', '"…"', text)
    text = re.sub(r"“[^”]*”", "“…”", text)
    return text


def sentence_error(line: str, story_id: str, roles: list[str]) -> str | None:
    rest = re.match(r"\s*- \*\*" + re.escape(story_id) + r"\.\*\* (.*)$", line)
    if not rest:
        return "is not a list item starting with **<id>.**"
    sentence = rest.group(1).rstrip()
    role = re.match(r"As (a|an|the) (.*)", sentence)
    if not role:
        return 'does not start with "As a <role>"'
    if roles and not any(
        re.match(re.escape(r) + r"\b", role.group(2), re.IGNORECASE) for r in roles
    ):
        return "has a role that is not one of ## Roles (" + ", ".join(roles) + ")"
    plain = strip_spans(sentence)
    if ", when " not in plain:
        return 'has no ", when <action>," after the role'
    if not re.search(r"[.:][\"”`*_)]*$", sentence):
        return 'does not end with "." or ":"'
    head = plain.split(", when ", 1)[1]
    if ", " not in head:
        return 'has no ", <what I get>" after the action'
    if re.search(r"[.!?] +[A-Z*_]", plain.rstrip('"”`*_)')[:-1]):
        return "is more than one sentence"
    return None


def check(lines: list[str], id_regex: str) -> list[tuple[int, str]]:
    errors: list[tuple[int, str]] = []
    definition = re.compile(r"\s*- \*\*(" + id_regex + r")\.\*\*")
    mention = re.compile(r"\b(" + id_regex + r")\b")
    split_id = re.compile(r"(.*?\d+)([a-z]?)$")

    def err(n: int, why: str) -> None:
        errors.append((n, why))

    in_code = False
    headings: list[tuple[int, int, str]] = []
    for n, line in enumerate(lines, 1):
        if line.lstrip().startswith("```"):
            in_code = not in_code
        elif not in_code and re.match(r"#{1,6} ", line):
            headings.append((n, len(line) - len(line.lstrip("#")), line.rstrip()))

    if not lines or lines[0].rstrip() != "# User stories":
        err(1, 'the document does not start with "# User stories"')

    # The sections of the document, by their level-2 headings.
    sections = [(n, title) for n, level, title in headings if level == 2]
    names = [t[3:] for _, t in sections]
    first_epic = next((i for i, (_, t) in enumerate(sections) if EPIC.match(t)), len(sections))
    if names[: len(FIXED)] != FIXED:
        err(sections[0][0] if sections else 1,
            "the document's sections do not start with ## " + ", ## ".join(FIXED))
    for n, t in sections[first_epic:]:
        if not EPIC.match(t):
            err(n, f'"{t}" follows the epics, and is not one ("## <letter>. <Epic>")')
    if first_epic == len(sections):
        err(len(lines), "the document has no epic")
    for level in (1,):
        for n, lv, t in headings:
            if lv == level and n != 1:
                err(n, f'"{t}": the document has one level-1 heading')
    if headings and len(lines) > 1:
        intro = lines[1 : (sections[0][0] - 1 if sections else len(lines))]
        if not any(l.strip() for l in intro):
            err(1, "the document does not say what it is under its title")

    # Roles.
    roles: list[str] = []
    roles_at = next((n for n, t in sections if t == "## Roles"), None)
    if roles_at:
        end = next((n for n, _ in sections if n > roles_at), len(lines) + 1)
        for n in range(roles_at + 1, end):
            line = lines[n - 1].rstrip()
            if not line:
                continue
            role = re.match(r"- \*\*([^*]+)\*\* — \S", line)
            if role:
                roles.append(role.group(1))
            else:
                err(n, 'a line of ## Roles is not "- **<Role>** — <who they are>"')
        if not roles:
            err(roles_at, "## Roles names no role")

    # Epics, their groups and their stories.
    epic_letter = None
    last_letter = ""
    group_at = None
    group_stories = 0
    described = False
    defined: dict[str, int] = {}
    in_code = False
    heading_at = {n: (lv, t) for n, lv, t in headings}

    def close_group() -> None:
        if group_at is not None and group_stories == 0:
            err(group_at, f'"{heading_at[group_at][1]}" holds no story')

    for n, line in enumerate(lines, 1):
        if line.lstrip().startswith("```"):
            in_code = not in_code
        if n in heading_at:
            level, title = heading_at[n]
            if level <= 3:
                close_group()
                group_at, group_stories = None, 0
            if level == 2:
                epic = EPIC.match(title)
                epic_letter = epic.group(1) if epic else None
                described = False
                if epic:
                    if epic_letter <= last_letter:
                        err(n, f"epic {epic_letter} does not follow epic {last_letter} in alphabetical order")
                    last_letter = max(last_letter, epic_letter)
            elif level == 3:
                if epic_letter is None:
                    err(n, f'"{title}" is a group outside an epic')
                elif not described:
                    err(n, f"epic {epic_letter} has no description before its first group")
                    described = True
                group_at = n
            continue
        found = None if in_code else definition.match(line)
        if found:
            story_id = found.group(1)
            if story_id in defined:
                err(n, f"{story_id} is defined again (first at line {defined[story_id]})")
            defined.setdefault(story_id, n)
            if epic_letter is None:
                err(n, f"{story_id} is outside an epic")
            elif group_at is None:
                err(n, f"{story_id} is in epic {epic_letter} outside a group (### <Group>)")
            else:
                group_stories += 1
                if not story_id.startswith(f"US-{epic_letter}"):
                    err(n, f"{story_id} is in epic {epic_letter}")
            why = sentence_error(line, story_id, roles)
            if why:
                err(n, f"{story_id} {why}")
            base, variant = split_id.match(story_id).groups()
            if variant:
                before = base if variant == "b" else base + chr(ord(variant) - 1)
                if variant == "a":
                    err(n, f"{story_id}: a variant is lettered from b, its base story being {base}")
                elif before not in defined:
                    err(n, f"{story_id} is not after {before}")
        elif epic_letter is not None and group_at is None and line.strip():
            described = True
    close_group()

    in_code = False
    for n, line in enumerate(lines, 1):
        for cited in mention.findall(line):
            if cited not in defined:
                err(n, f"{cited} is cited and not defined")
    return sorted(errors)


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    path, id_regex = sys.argv[1], sys.argv[2]
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    errors = check(lines, id_regex)
    for n, why in errors:
        print(f"{path}:{n}: {why}")
    stories = sum(1 for l in lines if re.match(r"\s*- \*\*(" + id_regex + r")\.\*\*", l))
    print(f"{stories} stories, {len(errors)} breaks of the form", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
