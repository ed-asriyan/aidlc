# aidlc
**aidlc** is a method for building software with an AI coding agent, packaged as [Claude Code](https://claude.com/claude-code) skills. The maintainer decides what the product does and how it is built; the agent writes it, one reviewed stage at a time.

**Why.** Asked for a feature in one go, an agent writes code that matches the request as it read it, and no one can tell what else changed. Here a feature is first described from several sides — what users see, what it looks like, what tests prove, what it is made of — each reviewed on its own, and only then written as code that must agree with all of them.

**How.** Add this repository to a project as a git submodule ([below](#using-it-in-a-project)). Type `/stories`, review; `/ux`, review; and so on through seven stages. The agent does one stage and stops.

## Projections
A product has more dimensions than any description can hold. Every description — a story, a screenshot, a test, a diagram — is a projection: the product seen from one side. A cylinder is a rectangle from the side and a circle from above; neither alone is the cylinder, but together they leave only one shape it can be.

<p align="center"><img src="images/projections.svg" alt="One cylinder, seen from the side as a rectangle and from above as a circle" width="760"></p>

So every feature is described from several sides, and the code has to agree with all of them:

| Projection | What it says of the product | Kind |
|---|---|---|
| Stories | what it does, as its users see it | wanted |
| User experience | what it looks like: every screen and state (none if the product has no graphical interface) | wanted, then held by approved screenshots |
| End-to-end tests | what it is proven to do, from outside, on the running system | guaranteed |
| Design | what it is made of: components, their ports, the glue between them | wanted, its form held by the compiler and the architecture check |
| Unit tests | what each component is proven to do, alone | guaranteed |
| Implementation | the code: what it does in fact | the product itself |

Wanted and guaranteed can differ: only what a test plays is proven. `/coverage` shows the gap, story by story.

The idea is close to Kruchten's [4+1 view model](https://en.wikipedia.org/wiki/4%2B1_architectural_view_model), but its views are of the whole product rather than its architecture, half of them are checked by a machine, and the stories play the part of its scenarios: every test cites the story it plays.

## The stages
A feature changes every projection it shows in. They are changed one at a time, from the outside in: each stage is a skill the maintainer starts, and it stops for review before the next. Each is written against the ones before it only, so none is fitted to the code afterwards; the feature is done when all of them agree with the code. The rules are in [`METHOD.md`](METHOD.md).

### 1. Stories — `/stories`
The changed behaviour in `stories/README.md`, as a user sees it: what they do, with real values, and what they get back, word for word. The stories say what the product is meant to do now; what no longer applies is deleted.

### 2. User experience — `/ux`
The interface built for real — every screen, element and state the stories need, its texts and look finished — with stubs behind it. Reviewed by using it and with `/screenshots`. Skipped when the product has no graphical interface.

### 3. End-to-end tests — `/e2e-tests`
Each changed story played from outside, against the whole system as it is deployed, through the client a user has; where a story shows a screen, the test compares it with its approved screenshot. The tests know nothing of the code, so they come before the design. They fail: nothing is built yet.

### 4. Design — `/design`
How the feature is built, as real code and nothing else: the ports of each component it reaches, the glue between them, a migration if the stored data changes, and `design/README.md`. The rest of the code may stop compiling. This is the stage where the maintainer decides the architecture.

Every project is built the same way ([`METHOD.md`](METHOD.md) *Components and glue*). A component offers its functions as an inbound port and declares what it needs as an outbound port; it depends on no other component. An app's glue implements one component's outbound port with others' inbound ports, one call per function, and decides nothing; its composition root makes them all. The project's architecture check, in `src/architecture-test/`, keeps these rules on the source.

```mermaid
flowchart LR
  subgraph app["an app, in src/apps"]
    root["composition root"]
    glue["glue"]
  end
  a["component A"] -- "its outbound port" --> glue
  glue -- "B's inbound port" --> b["component B"]
  root -. "makes" .-> a
  root -. "makes" .-> b
  root -. "makes, starts its drivers" .-> glue
```

### 5. Unit tests — `/unit-tests`
Stub bodies, so the code compiles against the new ports, and unit tests of each component alone: through its inbound port, with fakes of its outbound port. They fail.

### 6. Implementation — `/implement`
Everything else, until every unit and end-to-end test passes, screenshots ignored. It changes no test, port, glue or migration: if the code needs one, it stops and the maintainer decides.

### 7. Finalize — `/finalize`
The screenshots the feature adds or changes, taken and judged against the stories by a subagent, then shown for approval. Any other screen that changed is a regression: back to stage 6. Skipped when the product has no graphical interface.

### Any time
`/screenshots` sends the interface's screenshots, on a computer and a phone, to the chat. `/coverage` lists the stories the tests do not really check.

## A project's repository
Every project is laid out the same way, so an agent finds each thing at the same place:

```
CLAUDE.md                     loads the method and the project's guide (@.claude/skills/METHOD.md, @AGENTS.md)
AGENTS.md                     what the project is, and its Workflow: the values the skills use
.claude/skills/               this repository, as a git submodule
.devcontainer/                the development container: the toolchain every command of Workflow needs
.github/workflows/            CI: the unit and end-to-end tests of every pull request; CD: every commit to master deployed
stories/README.md             what the system does, as the people who use it see it
design/README.md              how it is built: a diagram of the apps, their components and the glue; a card per component
e2e/                          the end-to-end tests: the stories played from outside against the running system
  tests/                      a test per story, citing its id
  …                           the harness: the system started as it is deployed, a user played, the clock moved
src/                          the code
  components/<component>/     a component: depends on no other component, not even on its types
    ports.<ext>               its inbound port, its outbound port and the value types they exchange;
                              nothing else of it is visible (src/ports.rs in a Rust crate, ports.ts in TypeScript)
    …                         its implementation, with its unit tests beside the code they test
  apps/<app>/                 a thing that runs and is deployed on its own: a binary, a website, a function
    <entry point>             the composition root: one instance of each component, the glue, the drivers started
    glue/                     each component's outbound port, made of the inbound ports that provide it;
                              the drivers that pass one component's events on to another; the converters
  architecture-test/          the architecture check: the rules of components and glue, on the source, per language
```

Besides these, a project keeps what its build and deployment need where their tools look for it (a `Dockerfile`, compose files, a workspace manifest).

## Using it in a project
Every project uses this repository as it is, as a git submodule at `.claude/skills`, so the method is one for all of them and changes in one place:

```sh
git submodule add https://github.com/ed-asriyan/aidlc .claude/skills   # once
git submodule update --init                                            # in a fresh clone
git submodule update --remote .claude/skills                           # take the method's latest, then commit it
```

The project's `CLAUDE.md` loads the method and the project's own guide:

```markdown
@.claude/skills/METHOD.md
@AGENTS.md
```

A change to the method — a skill, or `METHOD.md` — is made here, for every project, never in a project's copy; a project takes it by moving its submodule. What differs between projects is in their `AGENTS.md` *Workflow*, never in a skill.

## What a project provides

### `design/README.md`
How the project is built, in this form and nothing else; the skills refer to its parts by name. It retells nothing of [`METHOD.md`](METHOD.md): a rule the method sets holds as written there, and changes there for every project.

- `# Design`, and under it one sentence: the project follows [`METHOD.md`](METHOD.md) *Components and glue*, linked.
- `## Overview`, and right under it one Mermaid diagram of every app and every component:
  - an app is a subgraph, a large box;
  - a component is a square box (`id[name]`), drawn in every app it is in, once per app: a component in three apps is three boxes. What keeps data (a database) is a component too, square like the rest;
  - a person who uses a user interface is a rounded box (`id(name)`) outside the apps, joined by a line (`---`) to the component whose interface they use;
  - a component's outbound port is a solid arrow to each component the glue makes it of, labelled with the number of functions it takes of it; a driver is a dotted arrow from the component it reads to the one it passes on to, labelled with its two functions; the glue across the network is a dotted arrow, labelled with the number of functions it carries. Two components that call each other have an arrow each way.
- `## Components`, and under it one `### <name>` per component, a card of these five, in this order:
  - **Responsible for:** what it decides, keeps or does;
  - **Not responsible for:** what a reader might expect of it, and which component does it;
  - **Inbound:** the functions of its inbound port, as a list;
  - **Outbound:** the functions of its outbound port, as a list, or none;
  - **Stateful:** No; or Yes, and what it keeps and how: where, under which names, in which shape. For a database, what it keeps, and its schema where *Workflow* has a schema snapshot: generated from the migrations and checked by a test, never edited by hand.

It describes the current design only, and is changed by `/design` with the ports and the glue it describes.

### `AGENTS.md`, section `## Workflow`
The project's values the skills use:

- **Stories:** the stories document, the story id format and its regex, how a story is written there.
- **UX:** which code is the user interface, how to run it locally and at which address, and how a screen or a state is reached; or that the project has no user interface.
- **Components:** what a component is in the project's language (or each of its languages): the files of its ports, what it shows, how it is made, and where its tests from outside are.
- **Glue:** each app's glue, its drivers and its composition root, and the one command that runs the project's architecture check, `src/architecture-test/` ([`METHOD.md`](METHOD.md) *Components and glue*).
- **Stub body:** what a body that is not implemented yet is (`todo!()`, `raise NotImplementedError`, …).
- **Schema snapshot:** where the generated whole schema is (in `design/README.md`, the card of the component that keeps it), and the command that regenerates it.
- **Tests:** where the unit tests live, how a unit test cites its story, where a component's fakes of its outbound port are, the test helpers, the edge cases the stories have.
- **End-to-end tests:** where they and their harness live, how a test cites its story, how the harness starts the system (the production images, locally), plays a user and moves the clock, and the command that runs them; for a project with a user interface, its screenshot tests: where the approved screenshots are, the devices, the command that runs the tests with screenshots ignored, and the ones that take a new screenshot and take one again.
- **Not testable by nature:** per level (unit, end-to-end), what `/coverage` reports as such rather than as a gap.
- **Only the implementation writes:** the parts of the code that are never stubbed (texts, say), only written.
- **Commands:** build, compile the tests, test, run the end-to-end tests, lint, and the coverage script's arguments: `coverage/scripts/story_coverage.sh <stories file> <story id regex> <level>=<source dir>:<test file glob> …`.

The process itself — the seven stages, that each is reviewed, that no stage starts the next — and the components and glue every project is built of are [`METHOD.md`](METHOD.md), so an agent working outside a skill knows it. The project's `AGENTS.md` holds the rest: what the project is, its *Workflow*, its language, its migrations and its deployment.
