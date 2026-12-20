---
name: design
description: Stage 4 of a feature — change the interface the reviewed stories need: the components' ports (interfaces and the value types they exchange), the glue that joins them, a new migration, and design/README.md with them. Only those files; the rest of the code may stop compiling. Then stop for review.
argument-hint: what to focus on
disable-model-invocation: true
---

# Stage 4: design

You are doing **only** the design stage of the process in `METHOD.md` (`.claude/skills/METHOD.md`). $ARGUMENTS

The design is what the maintainer decides on: **which component is responsible for what (`design/README.md` *Components*), how each can be driven and what it needs from outside (its ports), which component provides what another needs (the glue), and how the data is stored (the schema).** Everything behind it is decided by later stages. The ports, the glue and the migration are written as real code, in `src/ports/` and `src/glue/`, and they are the only code this stage changes, so its diff is the interface change and nothing else, and the maintainer reviews those two directories whole.

Read *Components and glue* in `METHOD.md`, its form (*The form of `design/README.md`*, below), and the project's `design/README.md` in full first: its *Overview* is every app, its components and the glue between them, and *Components* says, per component, what it is responsible for and not, its ports and what it keeps. What a component, its ports and the glue are in the project's language is in `AGENTS.md` *Workflow*, with the project's other values. If they do not say something this skill needs, ask the maintainer.

## The form of `design/README.md`
How the project is built, in this form and nothing else; the skills refer to its parts by name. It retells nothing of `METHOD.md`: a rule the method sets holds as written there, and changes there for every project.

- `# Design`, and under it one sentence: the project follows `METHOD.md` *Components and glue*, linked. After it, where the project has them, the rules every component keeps that the method does not set (how time is passed, what runs at once), in paragraphs or lists, with no heading.
- `## Overview`, and right under it one Mermaid diagram of every app and every component:
  - an app is a subgraph, a large box;
  - a component is a square box (`id[name]`), drawn in every app it is in, once per app: a component in three apps is three boxes. What keeps data (a database) is a component too, square like the rest;
  - a person who uses a user interface is a rounded box (`id(name)`) outside the apps, joined by a line (`---`) to the component whose interface they use;
  - a component's outbound port is a solid arrow to each component the glue makes it of, labelled with the number of functions it takes of it; a driver is a dotted arrow from the component it reads to the one it passes on to, labelled with its two functions, and a driver that only makes one call on a schedule is a dotted arrow from that component to itself, labelled with its schedule and the function; the glue across the network is a dotted arrow, labelled with the number of functions it carries. Two components that call each other have an arrow each way.
- `## Components`, and under it one `### <name>` per component, a card of these five, in this order:
  - **Responsible for:** what it decides, keeps or does;
  - **Not responsible for:** what a reader might expect of it, and which component does it;
  - **Inbound:** the functions of its inbound port, as a list;
  - **Outbound:** the functions of its outbound port, as a list, or none;
  - **Stateful:** No; or Yes, and what it keeps and how: where, under which names, in which shape. For a database, what it keeps, and its schema where *Workflow* has a schema snapshot: generated from the migrations and checked by a test, never edited by hand.

  After the five, what a reader of the component needs beyond them — how it is built inside, the steps to add a kind of thing to it — in paragraphs or lists, with no heading.

It describes the current design only, and only this stage changes it, with the ports and the glue it describes. `.claude/skills/design/scripts/design_format.py design/README.md src/components` checks this form, and that the components drawn, the cards and the directories of `src/components/` are the same.

## Input
The stories changed by stage 1, the user interface from stage 2 with its stubs (for a project with one), and their end-to-end tests from stage 3: the uncommitted diff (if empty, the last commits that touched the stories, or ask the maintainer which stories this is about). Read those stories in full, the ports of every component they concern, the glue that joins them, and the schema (in `design/README.md`, the card of the component that keeps it).

If the stories turn out incomplete or contradictory, **don't fix them silently**: stop, explain the problem, propose the change to the stories, and make it only once the maintainer agrees.

## Scope
Change these, and no other file:

1. **`design/README.md`, with the ports and the glue.** Decide, by *Components*, which component owns each changed story. Most stories fit what a component already does, and its card changes only by the functions its ports gain or lose. A card's *Responsible for* changes when a story needs a responsibility no component has; a new component gets a card and its boxes in the diagram; the diagram changes when the glue does (a new arrow, a new count of functions). A story that falls under a component's *Not responsible for* is not moved there silently: say so in the finish, with what you changed and why. Leave a generated schema alone: it is regenerated by the next stage.
2. **The ports.** The new and changed functions of each component's inbound port (what it offers) and outbound port (what it needs), and the value types they exchange, each component with its own copy of a type it shares with another, in its `src/ports/<name>/`, and nothing that is private to a component. Each function and type that serves a story carries a doc comment citing its id. The doc comment says what the caller can rely on (what a function returns, refuses, changes, whom it tells), not how it is done. A removed function or type is removed here.
3. **The glue.** For each new or changed function of an outbound port, the glue's function: one call of one provider's inbound function, with the converters its arguments and result need, in the form *Components and glue* allows. When the glue cannot carry a call so — no provider offers the function, or the copies of a value differ beyond their names — the ports change until it can: a provider gets the function, a copy gets the field. A component that a story makes react to another's event, or to a time, gets a driver: the event's source and the function it is passed to are the ports'. A removed outbound function takes its glue function, and any converter nothing else uses, with it.
4. **The migration.** When storage changes: a **new** migration, in the ports of the component that keeps the data (tables, columns, constraints, indexes, cascades, and the backfill of existing rows), never an edit of a released one. A table belongs to one component, as *Components* says; a new table is added to its owner there.

Everything else stays as it is, even where it no longer compiles against the new ports: implementors, callers, applications, adapters, unit tests, end-to-end tests, texts, the composition root. Making it compile again is the next stages' work.

## Exit check
1. The diff touches only `design/README.md`, `src/ports/`, `src/glue/` and, where it was missing, the architecture check.
2. The architecture check of *Workflow*: the ports and the glue keep the rules of *Components and glue*: the ports import nothing of the project, the glue nothing but the ports. If the project has none, or none for a language the code is in, write it first (`METHOD.md` *Components and glue*).
3. `.claude/skills/design/scripts/design_format.py design/README.md src/components` reports no break: fix each it reports, those this change did not make included.
4. Run the project's build command: the ports and the glue themselves must have no errors of their own (syntax, an unknown type, a field the copies do not share). The errors elsewhere are the change's reach; keep them for the finish.

## Finish
Show the diff, then a short list per changed story: which component owns it, which ports and types serve it, which tables and columns it stores. Name what the ports cannot show and you had to decide: which component provides each new outbound function, what drives a component that no other calls (a driver, its source, its schedule), and a rule the schema enforces. Then **what the change reaches**: from the build errors and a search for the changed names, the implementors and callers that no longer fit and the tests that use them, by component. Then **stop**. The next stage is `/unit-tests`, run by the maintainer after review.
