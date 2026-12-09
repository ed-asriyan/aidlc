# aidlc
A way of building software with an AI agent: every feature goes through seven reviewed stages, from the user stories to the approved screenshots ([`METHOD.md`](METHOD.md)), each a Claude Code skill started by the maintainer and stopping for review:

| Skill | Stage | Changes |
|---|---|---|
| `/stories` | 1. user stories | the stories document |
| `/ux` | 2. user experience | the user interface, for real: every screen, element and state the stories need, with stubs behind it; shown with `/screenshots` and reviewed by using it; nothing to do for a project without a user interface |
| `/e2e-tests` | 3. end-to-end tests | the end-to-end tests and their harness: each changed story played by a user against the whole running system, with the points where it compares a screen where the project has screenshot tests; the new tests fail |
| `/design` | 4. design | the ports, the glue, a new migration, and `design/README.md` when a component's responsibilities change; nothing else, even if the rest stops compiling |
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
design/README.md              how it is built: the components, what each is responsible for, offers and needs; the schema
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

Besides these, a project has the files its build and deployment need at the places their tools look for them: a `Dockerfile` and compose files, a workspace manifest, a platform's configuration. Where a platform wants the code at a path of its own, the deployment links it there.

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
- `design/README.md`, when a story gives a component a responsibility or an interaction it does not have, or needs a new component.

The rest of the code may stop compiling against the new ports. The agent stops with the diff and, per story, the component that owns it, the ports and the tables that serve it, which component provides each new outbound function, and what the change reaches: the code that no longer fits, which the next stages make fit. This is what the maintainer decides on: the ports and the glue are the design, everything behind them is the later stages'. A call the glue cannot carry as one call with same-named fields sends the design back, never into the glue.

### 6. Implementation: `/implement`
Started once the unit tests are reviewed: they compile against the ports, with stub bodies, and fail. The agent writes everything the design left out, until every unit and end-to-end test passes:

- inside each component, behind its inbound port: its application, its pure rules, its adapters of the outside world;
- in each app, the composition root;
- what *Workflow* says only the implementation writes (the texts, say), and the removal of code a removed feature no longer needs.

It changes no test, no port, no glue and no migration, and for a project with a user interface it changes nothing a person sees: what needs one of those stops it, and the maintainer decides. It stops with the implementation summarised per component, and the exit checks: the unit tests, the end-to-end tests (screenshots ignored), the lint, the glue check, and no stub left. The feature is then finished, or goes to `/finalize` for its screenshots; the agent commits only when asked.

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
How the project is built, in these sections; the skills refer to them by name:

- `## Overview` — what the system is; what a component, its ports, the glue, its drivers and the composition root are in the project's language ([`METHOD.md`](METHOD.md) *Components and glue*), and the rules the project adds for every change; and a Mermaid diagram of the components: a solid arrow from each component to each provider of its outbound port, labelled with what it needs and how many functions, and a dotted one for each driver, from the component it reads to the one it passes on to, labelled with the driver and its two functions. Two components that call each other have an arrow each way.
- `## Components` — one `### <name>` per component or bounded context, each with **Responsible for:**, **Not responsible for:**, **Inbound:** (what it offers) and **Outbound:** (what it needs, and which components provide it), and the tables it owns, if any.
- `## Source layout` — where each kind of code goes, in the layout of [`METHOD.md`](METHOD.md) *Components and glue* (`src/components/`, `src/apps/`): the components, their ports, each app's glue and composition root, migrations, tests. `/design` changes only the ports, the glue and the migrations, so this section has to say which files they are.
- `## Schema` — for a project with a database: the whole schema, generated from the migrations and checked by a test, never edited by hand.

It describes the current design only, and is changed by `/design` when a component's responsibilities or interactions change.

### `AGENTS.md`, section `## Workflow`
The project's values the skills use:

- **Stories:** the stories document, the story id format and its regex, how a story is written there.
- **UX:** which code is the user interface, how to run it locally and at which address, and how a screen or a state is reached; or that the project has no user interface.
- **Glue:** each app's glue, its drivers and its composition root, and the command that checks the rules of [`METHOD.md`](METHOD.md) *Components and glue* on the source.
- **Stub body:** what a body that is not implemented yet is (`todo!()`, `raise NotImplementedError`, …).
- **Schema snapshot:** where the generated whole schema is (usually `design/README.md` *Schema*), and the command that regenerates it.
- **Tests:** how a unit test cites its story, where a component's fakes of its outbound port are, the test helpers, the edge cases the stories have.
- **End-to-end tests:** where they and their harness live, how a test cites its story, how the harness starts the system (the production images, locally), plays a user and moves the clock, and the command that runs them; for a project with a user interface, its screenshot tests: where the approved screenshots are, the devices, the command that runs the tests with screenshots ignored, and the ones that take a new screenshot and take one again.
- **Not testable by nature:** per level (unit, end-to-end), what `/coverage` reports as such rather than as a gap.
- **Only the implementation writes:** the parts of the code that are never stubbed (texts, say), only written.
- **Commands:** build, compile the tests, test, run the end-to-end tests, lint, and the coverage script's arguments: `coverage/scripts/story_coverage.sh <stories file> <story id regex> <level>=<source dir>:<test file glob> …`.

The process itself — the seven stages, that each is reviewed, that no stage starts the next — and the components and glue every project is built of are [`METHOD.md`](METHOD.md), so an agent working outside a skill knows it. The project's `AGENTS.md` holds the rest: what the project is, its *Workflow*, its language, its migrations and its deployment.
