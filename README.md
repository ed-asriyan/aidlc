# aidlc
**aidlc** is a method for building software with an AI coding agent, packaged as [Claude Code](https://claude.com/claude-code) skills. The maintainer decides what the product does and how it is built; the agent writes it, one reviewed stage at a time.

**Why.** Asked for a feature in one go, an agent writes code that matches the request as it read it, and no one can tell what else changed. Here a feature is first described from several sides — what users see, what it looks like, what tests prove, what it is made of — each reviewed on its own, and only then written as code that must agree with all of them.

**How.** Add this repository to a project as a git submodule ([below](#using-it-in-a-project)). Type `/stories`, review; `/ui`, review; and so on through seven stages. The agent does one stage and stops.

## Projections
A product has more dimensions than any description can hold. Every description — a story, a screenshot, a test, a diagram — is a projection: the product seen from one side. A cylinder is a rectangle from the side and a circle from above; neither alone is the cylinder, but together they leave only one shape it can be.

<p align="center"><img src="images/projections.svg" alt="One cylinder, seen from the side as a rectangle and from above as a circle" width="760"></p>

So every feature is described from several sides, and the code has to agree with all of them:

| Projection | What it says of the product | Kind |
|---|---|---|
| Stories | what it does, as its users see it | wanted |
| User interface | what it looks like: every screen and state (none if the product has no graphical interface) | wanted, then held by approved screenshots |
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

### 2. User interface — `/ui`
The interface built for real — every screen, element and state the stories need, its texts and look finished — with stubs behind it, and `ui/README.md`, the rules every screen keeps: the colours, the type, the layout, the components. Reviewed by using it and with `/screenshots`. Skipped when the product has no graphical interface.

### 3. End-to-end tests — `/e2e-tests`
Each changed story played from outside, against the whole system as it is deployed, through the client a user has; where a story shows a screen, the test compares it with its approved screenshot. The tests know nothing of the code, so they come before the design. They fail: nothing is built yet.

### 4. Design — `/design`
How the feature is built, as real code and nothing else: the ports of each component it reaches, the glue between them, and `design/README.md`. The rest of the code may stop compiling. This is the stage where the maintainer decides the architecture, by reading the apps, `src/apps/`, and every component's `ports/`, whole.

Every project is built the same way ([`METHOD.md`](METHOD.md) *Components and glue*). A component offers its functions as an inbound port and declares what it needs as an outbound port, in a module of their own, its `ports/`, beside its `implementation/`, which depends on its own ports and on no other component. An app's glue implements one component's outbound port with others' inbound ports, one call per function, sees nothing but the ports, and decides nothing; its composition root makes them all. The project's architecture check, in `src/architecture-test/`, keeps these rules on the source.

```mermaid
flowchart LR
  subgraph app["an app, in src/apps: reviewed"]
    root["composition root"]
    glue["glue"]
  end
  subgraph a["component A"]
    pa["ports: reviewed"]
    ia["implementation"]
  end
  subgraph b["component B"]
    pb["ports: reviewed"]
    ib["implementation"]
  end
  ia -- "its outbound port" --> glue
  glue -- "B's inbound port" --> ib
  ia -. "depends on" .-> pa
  ib -. "depends on" .-> pb
  glue -. "names" .-> pa
  glue -. "names" .-> pb
  root -. "makes" .-> ia
  root -. "makes" .-> ib
  root -. "makes, starts its drivers" .-> glue
```

### 5. Unit tests — `/unit-tests`
Stub bodies, so the code compiles against the new ports, and unit tests of each component alone: through its inbound port, with fakes of its outbound port. They fail.

### 6. Implementation — `/implement`
Everything else, until every unit and end-to-end test passes, screenshots ignored. It changes no test, port or glue: if the code needs one, it stops and the maintainer decides.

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
ui/README.md                  how its user interface looks, on every screen (none if it has no graphical interface)
e2e/                          the end-to-end tests: the stories played from outside against the running system
  tests/                      a test per story, citing its id
  …                           the harness: the system started as it is deployed, a user played, the clock moved
src/                          the code
  apps/<app>/                 reviewed whole: a thing that runs and is deployed on its own (a binary, a website,
                              a function): its composition root, which makes one instance of each component
                              and starts the drivers, and its glue: each component's outbound port, made of the
                              inbound ports that provide it, the drivers, the converters; the glue names the
                              components' ports only
  components/<component>/     a component, its ports and its implementation and nothing else:
    ports/                    reviewed whole: its inbound port, its outbound port, the value types they exchange,
                              its configuration; imports nothing of the project
    implementation/           its implementation, with its unit tests: depends on its own ports and nothing else
                              of the project; shows nothing but its ports and new(config, outbound) -> inbound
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

A change to the method — a skill, or `METHOD.md` — is made here, for every project, never in a project's copy; a project takes it by moving its submodule. What differs between projects is in their `AGENTS.md` *Workflow*, never in a skill; each skill says which of its values it reads.
