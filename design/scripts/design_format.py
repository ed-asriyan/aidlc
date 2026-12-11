#!/usr/bin/env python3
"""Checks the form of a project's design/README.md.

    design_format.py <design file> [<components dir>]

The document is, in this order and nothing else:

    # Design
    <one sentence: the project follows METHOD.md *Components and glue*, linked>
    <the rules every component keeps, if any: paragraphs or lists>
    ## Overview
    <one Mermaid flowchart of every app and every component>
    ## Components
    ### <name>                (one card per component)
    **Responsible for:** …
    **Not responsible for:** …
    **Inbound:** …
    **Outbound:** … or none.
    **Stateful:** No. or Yes. …
    <what a reader needs beyond them, if anything: paragraphs or lists>

In the diagram an app is a subgraph; a component is a square box, `id[name]`,
inside an app; a person is a rounded box, `id(name)`, outside the apps, joined
by `---` to a component. A solid arrow between components is labelled with a
number of functions; a dotted one, a driver or the glue across the network, is
labelled. The components the diagram draws are the cards, and, when the
components dir is given, its directories.

No headings but these.

Prints each break of this form, with its line and why, and exits 1 if there is
any.
"""
import os
import re
import sys

FIELDS = ["Responsible for", "Not responsible for", "Inbound", "Outbound", "Stateful"]
NAME = r"[A-Za-z0-9_-]+"
# A node with its shape: the id, the opening bracket(s), the label.
NODE = re.compile(
    r"\b(" + NAME + r")(\(\(|\[\[|\[\(|\[/|\[\\|\(\[|\{\{|\[|\(|\{|>)"
    r"(\"[^\"]*\"|[^\]\)\}]*)(\]\]|\)\)|\)\]|\]\)|/\]|\\\]|\}\}|\]|\)|\})"
)
LINKS = [
    ("solid", re.compile(r"^--\s*\"([^\"]*)\"\s*-->$")),
    ("solid", re.compile(r"^-->\s*\|([^|]*)\|$")),
    ("solid", re.compile(r"^-->$")),
    ("dotted", re.compile(r"^-\.\s*\"([^\"]*)\"\s*\.->$")),
    ("dotted", re.compile(r"^-\.->\s*\|([^|]*)\|$")),
    ("dotted", re.compile(r"^-\.->$")),
    ("line", re.compile(r"^---$")),
]


def unquote(label: str) -> str:
    label = label.strip()
    return label[1:-1] if label.startswith('"') and label.endswith('"') else label


def check_diagram(block: list[tuple[int, str]], err) -> dict[str, tuple[str, int]]:
    """Returns the components the diagram draws: name -> (first id, line)."""
    shapes: dict[str, tuple[str, str, bool, int]] = {}  # id -> shape, label, in app, line
    edges: list[tuple[int, str, str, str, str]] = []
    app = None
    header = False
    for n, raw in block:
        line = raw.strip()
        if not line or line.startswith("%%"):
            continue
        if not header:
            header = True
            if not re.match(r"(flowchart|graph) (LR|RL|TB|TD|BT)$", line):
                err(n, "the diagram is not a flowchart (`flowchart LR`)")
            continue
        sub = re.match(r"subgraph\s+(" + NAME + r")(\[.*\])?$", line)
        if sub:
            if app is not None:
                err(n, "a subgraph inside a subgraph: an app is one level")
            app = sub.group(1)
            continue
        if line == "end":
            if app is None:
                err(n, "`end` with no subgraph open")
            app = None
            continue
        if line.startswith(("classDef", "class ", "style ", "linkStyle", "click ", "direction ")):
            continue
        rest = line
        for m in NODE.finditer(line):
            node_id, opening, label, closing = m.groups()
            if opening == "[" and closing == "]":
                shape = "square"
            elif opening == "(" and closing == ")":
                shape = "round"
            else:
                err(n, f"{node_id}{opening}…{closing}: a box is square, `id[name]`, or rounded, `id(name)`")
                shape = "other"
            if node_id in shapes:
                if shapes[node_id][:2] != (shape, unquote(label)):
                    err(n, f"{node_id} is drawn again, differently")
            else:
                shapes[node_id] = (shape, unquote(label), app is not None, n)
            rest = rest.replace(m.group(0), node_id, 1)
        if re.fullmatch(NAME, rest):
            continue
        edge = re.fullmatch(r"(" + NAME + r")\s+(.+?)\s+(" + NAME + r")", rest)
        if not edge:
            err(n, f"`{line}` is neither a box nor one link between two boxes")
            continue
        a, link, b = edge.groups()
        kind = label = None
        for k, pattern in LINKS:
            m = pattern.match(link)
            if m:
                kind, label = k, (m.group(1).strip() if m.groups() else "")
                break
        if kind is None:
            err(n, f"`{link}` is no link of the diagram: `-- \"n\" -->`, `-. \"…\" .->` or `---`")
            continue
        edges.append((n, a, kind, label, b))
    if app is not None:
        err(block[-1][0] if block else 0, "a subgraph is not closed with `end`")

    for n, node_id, shape_ok in [(v[3], k, v[0]) for k, v in shapes.items()]:
        shape, label, in_app, _ = shapes[node_id]
        if shape == "square" and not in_app:
            err(n, f"component {label} is drawn outside an app (a subgraph)")
        if shape == "round" and in_app:
            err(n, f"person {label} is drawn inside an app")
    undrawn: set[str] = set()
    for n, a, kind, label, b in edges:
        ends = []
        for end in (a, b):
            if end not in shapes and end not in undrawn:
                undrawn.add(end)
                err(n, f"{end} is linked and never drawn as a box")
            ends.append(shapes.get(end, ("other",))[0])
        if "other" in ends:
            continue
        if kind == "line":
            if sorted(ends) != ["round", "square"]:
                err(n, "`---` joins a person to a component")
        else:
            if ends != ["square", "square"]:
                err(n, "an arrow joins two components")
            elif not label:
                err(n, f"the arrow {a} → {b} has no label")
            elif kind == "solid" and not re.fullmatch(r"[1-9][0-9]*", label):
                err(n, f'the arrow {a} → {b} is labelled "{label}", not its number of functions')

    components: dict[str, tuple[str, int]] = {}
    for node_id, (shape, label, _, n) in shapes.items():
        if shape == "square":
            components.setdefault(label, (node_id, n))
    for node_id, (shape, label, _, n) in shapes.items():
        if shape == "round" and not any(
            kind == "line" and node_id in (a, b) for _, a, kind, _, b in edges
        ):
            err(n, f"person {label} is joined to no component")
    return components


def check(lines: list[str], components_dir: str | None) -> list[tuple[int, str]]:
    errors: list[tuple[int, str]] = []

    def err(n: int, why: str) -> None:
        errors.append((n, why))

    in_code = False
    headings: list[tuple[int, int, str]] = []
    for n, line in enumerate(lines, 1):
        if line.lstrip().startswith("```"):
            in_code = not in_code
        elif not in_code and re.match(r"#{1,6} ", line):
            headings.append((n, len(line) - len(line.lstrip("#")), line[len(line) - len(line.lstrip("#")) + 1 :].strip()))

    if not lines or lines[0].rstrip() != "# Design":
        err(1, 'the document does not start with "# Design"')
    level2 = [(n, t) for n, lv, t in headings if lv == 2]
    if [t for _, t in level2] != ["Overview", "Components"]:
        err(level2[0][0] if level2 else 1,
            "the sections are not ## Overview, then ## Components, and nothing else: "
            + ", ".join("## " + t for _, t in level2))
    for n, lv, t in headings:
        if lv == 1 and n != 1:
            err(n, f'"# {t}": the document has one level-1 heading')
        if lv >= 4:
            err(n, f'"{"#" * lv} {t}": a card has no headings of its own')

    def section(title: str) -> tuple[int, int] | None:
        at = next((n for n, t in level2 if t == title), None)
        if at is None:
            return None
        end = next((n for n, lv, _ in headings if n > at and lv <= 2), len(lines) + 1)
        return at, end

    # The sentence under the title, then the rules every component keeps.
    first = level2[0][0] if level2 else len(lines) + 1
    for n, lv, t in headings:
        if 1 < n < first:
            err(n, f'"{"#" * lv} {t}": what is under # Design has no heading')
    intro = [l.strip() for l in lines[1 : first - 1] if l.strip()]
    if not intro:
        err(2, "under # Design is no sentence")
    elif "METHOD.md" not in intro[0] or "Components and glue" not in intro[0] or "](" not in intro[0]:
        err(2, "the sentence under # Design does not link METHOD.md *Components and glue*")
    elif re.search(r"[.!?] +[A-Z]", re.sub(r"\]\([^)]*\)", "]", intro[0]).rstrip(".")):
        err(2, "under # Design is more than one sentence")

    # The diagram.
    drawn: dict[str, tuple[str, int]] = {}
    overview = section("Overview")
    if overview:
        at, end = overview
        for n, lv, t in headings:
            if at < n < end:
                err(n, f'"{"#" * lv} {t}": ## Overview is its diagram alone')
        body = [(n, lines[n - 1]) for n in range(at + 1, end)]
        fences = [n for n, l in body if l.lstrip().startswith("```")]
        outside = [n for n, l in body if l.strip() and not (fences and fences[0] <= n <= fences[-1])]
        if len(fences) != 2 or lines[fences[0] - 1].strip() != "```mermaid":
            err(at, "## Overview is not one Mermaid diagram (```mermaid … ```)")
        else:
            for n in outside[:1]:
                err(n, "## Overview holds something besides its diagram")
            drawn = check_diagram([(n, lines[n - 1]) for n in range(fences[0] + 1, fences[1])], err)

    # The cards.
    cards: dict[str, int] = {}
    comps = section("Components")
    if comps:
        at, end = comps
        card_heads = [(n, t) for n, lv, t in headings if at < n < end and lv == 3]
        before = [n for n in range(at + 1, card_heads[0][0] if card_heads else end) if lines[n - 1].strip()]
        for n in before[:1]:
            err(n, "## Components holds something before its first card")
        for i, (n, title) in enumerate(card_heads):
            if not re.fullmatch(NAME, title):
                err(n, f'"### {title}": a card is headed by its component\'s name alone')
            if title in cards:
                err(n, f"component {title} has a second card")
            cards.setdefault(title, n)
            stop = card_heads[i + 1][0] if i + 1 < len(card_heads) else end
            found: list[tuple[int, str, str]] = []
            first_text = None
            in_code = False
            for m in range(n + 1, stop):
                line = lines[m - 1]
                if line.lstrip().startswith("```"):
                    in_code = not in_code
                if in_code or not line.strip():
                    continue
                field = re.match(r"\*\*([^*:]+):\*\*\s*(.*)$", line)
                if field:
                    found.append((m, field.group(1), field.group(2)))
                elif first_text is None and not found:
                    first_text = m
            if first_text is not None:
                err(first_text, f"card {title} holds something before **Responsible for:**")
            names = [f for _, f, _ in found]
            if names != FIELDS:
                err(n, f"card {title} has " + (", ".join(names) or "no field")
                    + "; a card has " + ", ".join(FIELDS) + ", in this order")
            for m, f, value in found:
                if f == "Stateful" and not re.match(r"(No|Yes)\.", value):
                    err(m, f'card {title}: **Stateful:** is "No." or "Yes." and what it keeps')
                if f == "Outbound" and value.lower().startswith("none") and value != "none.":
                    err(m, f'card {title}: an outbound port that is empty is "none."')

    # The components: drawn, carded and in the code.
    for name, (node_id, n) in drawn.items():
        if cards and name not in cards:
            err(n, f"component {name} is drawn and has no card")
    for name, n in cards.items():
        if drawn and name not in drawn:
            err(n, f"component {name} has a card and is not drawn")
    if components_dir:
        present = sorted(
            d for d in os.listdir(components_dir)
            if os.path.isdir(os.path.join(components_dir, d)) and not d.startswith(".")
        )
        for d in present:
            if d not in cards:
                err(comps[0] if comps else 1, f"{components_dir}/{d} has no card")
        for name, n in cards.items():
            if name not in present:
                err(n, f"component {name} is not a directory of {components_dir}")
    return sorted(set(errors))


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    path = sys.argv[1]
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    errors = check(lines, sys.argv[2] if len(sys.argv) == 3 else None)
    for n, why in errors:
        print(f"{path}:{n}: {why}")
    print(f"{len(errors)} breaks of the form", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
