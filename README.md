# aidlc
**aidlc** is a method for building software with an AI coding agent, and the [Claude Code](https://claude.com/claude-code) skills that carry it out. It is for a person who keeps a product and has an agent write most of it: the person decides what the product should do and how it is built, and the agent writes the rest, one reviewed step at a time.

The trouble it answers: an agent asked for a feature in one go writes code that matches the request as it read it, and nobody can tell what else changed or what still works. Here a feature is never asked for in one go. It is described first, from several sides — what the people who use it see, what it looks like, what tests prove, what parts it is made of — each side written and reviewed on its own, and only then turned into code that has to agree with all of them.

In practice it is a folder of skills that a project adds as a git submodule ([*Using it in a project*](#using-it-in-a-project)). The maintainer types `/stories`, reviews what the agent wrote, types `/e2e-tests`, reviews, and so on through seven stages; the agent does one stage and stops. Why the stages are these and in this order is the idea below.

## Projections
A product has more dimensions than any text can hold. A description of it, in words, a picture or a test, is a projection: one side of it, seen from one direction, flattened onto one plane. A cylinder seen from the side is a rectangle and seen from above is a circle; neither is the cylinder, and neither alone tells it from a box or a ball, but the two together leave one shape it can be.

<p align="center"><img src="images/projections.svg" alt="One cylinder, seen from the side as a rectangle and from above as a circle" width="760"></p>

So the method describes a product from several sides at once, and the more sides agree, the less room is left for it to be something other than what was meant. The product itself is its code: what it does is what the code does. Every other artefact of a project is a projection of it:

| Projection | What it says of the product | |
|---|---|---|
| The stories | what it does, as the people who use it see it | wanted |
| The user experience | what it looks like: every screen, element and state | wanted, then held by its approved screenshots |
| The end-to-end tests | what it is guaranteed to do, played from outside against the running system | guaranteed |
| The design | what it is made of: its apps, their components, the ports of each and the glue between them | wanted, its form held by the compiler and the architecture check |
| The unit tests | what each component is guaranteed to do, alone | guaranteed |
| The implementation | the code: what it does in fact | the product itself |

A projection says either what is wanted or what is guaranteed, and the two can differ: the stories say what the product should do, the end-to-end tests what it is shown to do, and only what a test plays is shown. `/coverage` measures that gap, story by story.

The idea is close to Kruchten's [4+1 view model](https://en.wikipedia.org/wiki/4%2B1_architectural_view_model) ([the paper](https://arxiv.org/abs/2006.04975)), where several views of one architecture each answer one kind of concern, and scenarios tie them together. Here the projections are of the whole product, not of its architecture alone, half of them are guarantees a machine checks, and the stories play the scenarios' part: every test names the story it plays.

## A change, projection by projection
A new feature changes the product, so it changes every projection it shows in. They are changed one at a time, from the outside in, and each is reviewed by the maintainer before the next one starts ([`METHOD.md`](METHOD.md)):

1. the stories: what the product should now do;
2. the user experience: what it should now look like;
3. the end-to-end tests: the guarantee of the new stories, from outside; they know nothing of the code, so they come before the design, and they fail;
4. the design: what the product is now made of, the ports and the glue;
5. the unit tests: the guarantee of each component's part, against its ports alone; they fail;
6. the implementation: the code, until every test passes;
7. the approved screenshots: the user experience as built, held from then on.

Each projection is written against the ones before it alone, so none is fitted to the code after the fact: the change is done when every projection agrees with the code. Each stage is a Claude Code skill, started by the maintainer and stopping for review:

| Skill | Stage | Changes |
|---|---|---|
| `/stories` | 1. user stories | the stories document |
| `/ux` | 2. user experience | the user interface, for real: every screen, element and state the stories need, with stubs behind it; shown with `/screenshots` and reviewed by using it; nothing to do for a project without a user interface |
| `/e2e-tests` | 3. end-to-end tests | the end-to-end tests and their harness: each changed story played by a user against the whole running system, with the points where it compares a screen where the project has screenshot tests; the new tests fail |
| `/design` | 4. design | the ports, the glue, a new migration, and `design/README.md` with them; nothing else, even if the rest stops compiling |
| `/unit-tests` | 5. unit tests | stub bodies so the code compiles again, the regenerated schema, and the unit tests of each component alone; the new tests fail |
| `/implement` | 6. implementation | everything else; all unit and end-to-end tests pass, screenshots ignored |
| `/finalize` | 7. finalize | the approved screenshots: the ones the feature adds or changes, taken once it is implemented, judged by a subagent and shown; every other screen must be as it was; nothing to do for a project without screenshot tests |
| `/screenshots` | any time, read-only | nothing: sends screenshots of the user interface, on a computer and a phone, to the chat |
| `/coverage` | any time, read-only | nothing: reports the stories the tests do not really check, per level |

The skills hold nothing particular to one project: what they need from it is the two files below. A project without a user interface says so there, and `/ux`, `/finalize` and `/screenshots` then have nothing to do; one without screenshot tests skips their parts of `/e2e-tests` and `/implement`.

## A project's repository
Every project that uses the method is laid out the same way, so an agent finds each thing at the same place in all of them:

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
```

Besides these, a project has the files its build and deployment need at the places their tools look for them: a `Dockerfile` and compose files, a workspace manifest, a platform's configuration.

An app joins its components only through its glue, and the glue decides nothing ([`METHOD.md`](METHOD.md) *Components and glue*):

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

## The stages
What each stage does, as the maintainer sees it: what they start it with, what the agent changes, and what they review before starting the next.

### 4. Design: `/design`
Started once the end-to-end tests of the changed stories are reviewed. The agent decides, by `design/README.md` *Components*, which component owns each changed story, and writes the interface the stories need, as real code, and nothing else:

- in `src/components/<component>/ports.<ext>`, the new and changed functions of the component's inbound and outbound ports and the value types they exchange, each component with its own copy of a type it shares with another;
- in `src/apps/<app>/glue/`, for each new outbound function, the glue that carries it: one call of the provider's inbound function and the converters it needs; a driver, for a component that a story makes react to another's event or to a time;
- a new migration, when the stored data changes;
- `design/README.md`: the card of each component whose responsibilities or ports change, a card for a new component, and the diagram when the glue changes.

The rest of the code may stop compiling against the new ports. The agent stops with the diff and, per story, the component that owns it, the ports and the tables that serve it, which component provides each new outbound function, and what the change reaches: the code that no longer fits, which the next stages make fit. This is what the maintainer decides on: the ports and the glue are the design, everything behind them is the later stages'.

### 6. Implementation: `/implement`
Started once the unit tests are reviewed: they compile against the ports, with stub bodies, and fail. The agent writes everything the design left out, until every unit and end-to-end test passes:

- inside each component, behind its inbound port: its application, its pure rules, its adapters of the outside world;
- in each app, the composition root;
- what *Workflow* says only the implementation writes (the texts, say), and the removal of code a removed feature no longer needs.

It changes no test, no port, no glue and no migration, and for a project with a user interface it changes nothing a person sees: what needs one of those stops it, and the maintainer decides. It stops with the implementation summarised per component, and the exit checks: the unit tests, the end-to-end tests (screenshots ignored), the lint, the architecture check, and no stub left. The feature is then finished, or goes to `/finalize` for its screenshots.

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
