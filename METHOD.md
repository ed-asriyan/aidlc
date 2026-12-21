# The method
How work on a project proceeds, the same for every project that has this repository at `.claude/skills`. What is particular to a project — what it is, where its stories, design and tests are, its commands — is its `AGENTS.md`, above all its *Workflow*; how it is built is its `design/README.md`. Read all three before making changes.

## How work proceeds
Every feature, however small, goes through the same stages, and each stage is reviewed by the maintainer before the next one starts:

1. **User stories.** Change the stories first, if the behaviour changes. They are a living document: they describe the current intended behaviour only; stories that no longer apply are removed, not kept as history (git has the history).
2. **User experience.** The user interface as the changed stories need it, built for real — every screen, element and state, with the stories' texts and its look finished — with stubs behind what later stages write. The maintainer reviews it by using it and from its screenshots. A story with no screen has no user experience.
3. **End-to-end tests.** Each changed story played from the outside against the running system, with the points where a screen is compared with its approved screenshot; they depend on the stories and the user interface of stage 2 alone, so they come before the design, and they fail.
4. **Design.** The ports (interfaces and the value types they exchange) of every component the stories reach, and the glue that joins them, in each component's `ports/` and each app, and `design/README.md` with them: the card of each component whose responsibilities or ports change, and the diagram when the glue does. Those files only: the rest of the code may stop compiling against them. This is what the maintainer decides on; everything behind it is the later stages'.
5. **Unit tests.** The code compiles again with stub bodies where it no longer fits the ports, and unit tests are written against each component alone, through its inbound port with fakes of its outbound port, and against pure functions. They compile and fail.
6. **Implementation.** Code that makes the unit and end-to-end tests pass, screenshots ignored: the stubs of stage 2 filled and its temporary code removed, the user interface otherwise as stage 2 built it.
7. **Finalize.** Every end-to-end test run with its screenshots compared: the screenshots the changed stories add or change are taken, judged against the stories and stage 2's review by a subagent, and shown to the maintainer; any other screen that changed is a regression, back to stage 6.

A project without a user interface (its *Workflow* says so) has no stage 2 and no stage 7, and its end-to-end tests compare no screenshots: its features go through stages 1, 3, 4, 5 and 6.

A feature that reaches several components is one change: the stories, the design, the tests and the code of every component it touches, in one pull request.

If a later stage needs to deviate from an earlier one, the earlier stage's artefact is updated in the same change, and the maintainer is told.

Write only what is true now, in the stories, the design, code comments and test names. When something is removed or renamed, delete every mention of it: never write that a screen, command, rule or type "no longer exists", "was replaced by", "is gone" or "used to", and never explain a decision by the old state of things.

## Components and glue
Every project is built the same way: its code is components, joined by glue. Its *Workflow* says what a component and the glue are in its language, and the command of its architecture check; its `design/README.md` is its apps, its components and the glue between them, in the form [`/design`](design/SKILL.md) gives, and retells none of the rules below.

The code is in `src/`, laid out the same in every project: the apps, each — a thing that runs and is deployed on its own — in `src/apps/<name>/`, its composition root and its glue; the components, each in `src/components/<name>/`, its ports in `ports/` and its implementation in `implementation/`, and nothing else; and the architecture check in `src/architecture-test/`. The maintainer reviews `src/apps/` whole and every component's `ports/`; the implementations are never reviewed line by line. A component may be in several apps; what apps share (the glue's types across the network, its tools) is a library of theirs in `src/apps/` too. Where a platform wants the code at a path of its own, the deployment links it there.

- **A component** offers one flat list of functions, its inbound port, and declares the functions it needs from outside as another, its outbound port, with the value types they exchange. Its ports are a module of their own, `ports/`: the two ports, the value types, what the component is made from (its configuration), and the form of `new` where the language can name it; nothing else, and nothing of the project: no function but what a value type's serialized form needs (a default value, a conversion it is read through), no import of the implementation or of anything else in `src/`. Its implementation, `implementation/`, depends on its own ports and on no other module of the project. Nothing of it is visible from outside but its ports and `new`: it is made as an instance from its configuration and an implementation of its outbound port (`new(config, outbound) -> inbound`), as many as are asked for, and `new` does nothing but hand them to the implementation. A component that needs nothing from outside has no outbound port, one that needs no configuration none.
- **A port never throws**, rejects or panics: what can fail gives a result that says so, and what is thrown behind a port is caught there.
- **A third party** — what the project uses and does not write: a database server, a messenger's client, a web service, the browser — is not a component and is not drawn: it is reached from inside a component, which proxies it.
- **No component depends on another**, not even on its ports: two components that exchange a value each declare their own copy of it.
- **The glue** implements a component's outbound port with the inbound ports of the components that provide it, and drives the components: its drivers pass one component's events on to another, or what one returns at each tick of a schedule. It decides nothing, and it names the components' ports only, never their implementations. Each of its functions is one call of one provider's function, its arguments and result passed through converters; a converter only moves each field and variant to the one of the same name in the other copy, written so that a field the copies do not share fails to build; a driver is a loop over one call, each item passed on by one call and its error logged.
- **Across the network**, when a component and a provider of its outbound port are in different apps, the glue is in two halves: in the component's app, its outbound function is one request; in the provider's app, that request is answered by one call of its inbound function. The request and its answer are the glue's types, which the two halves may share in a library of the apps; the components still share none.
- **The composition root** makes the instances and the glue, and starts the drivers, a scheduled one on its schedule; it is the only code that knows every component's `new`, and it decides nothing either.
- **Each component is tested alone**, through its inbound port, with fakes of its own outbound port; components meet only in the end-to-end tests.

**The architecture check** is the project's own code: in `src/architecture-test/`, one check per language of its code, each reading every module of `src/components/` and `src/apps/` written in that language and failing on every break of the rules above it can see on the source: among them, a component that is more or less than its `ports/` and its `implementation/`; ports that import anything of the project; an implementation that depends on anything of the project but its own ports; glue that names anything of a component but its ports. What is particular to the project (a component tested only end to end, a crate allowed in a pure component) is written in the check, not here. A skill that needs it and finds none, or finds one blind to a language the code is in, writes it first, as its first change.

So the design a maintainer reviews is `src/apps/`, whole, every component's `ports/` and `design/README.md`; nothing else of `src/`. A call the glue cannot carry as one call with same-named fields is a change to the ports, never a decision made in the glue.

## The skills
Each stage is a skill in `.claude/skills/`, started by the maintainer: `/stories`, `/ux`, `/e2e-tests`, `/design`, `/unit-tests`, `/implement`, `/finalize`; `/screenshots` shows the user interface in the chat at any time. A skill does its own stage only, within the files it names, and stops for review; **never start the next stage on your own**, and never do a stage's work outside its skill. A stage with nothing to change says so instead of inventing work. `/coverage` checks, at any time, which stories the tests do not really cover.

The skills hold nothing particular to a project: what they need from it is its *Workflow*, each skill naming the values it reads there, and `design/README.md`, in the form `/design` gives. They are one set for every project, kept in this repository: a change to the method is made here, for every project, never in one project's copy.

## Language
Everything committed is in **English** — code, comments, docs, commit messages — whatever language the conversation with the maintainer happens in. What the product itself speaks is the project's `AGENTS.md`'s.

## General conventions
- A module's doc comment says what its code cannot: the rule it keeps that its callers rely on, the outside constraint it works around (a messenger's limit, an API's behaviour), why it is built the way it is. It cites the stories it serves. It does not retell the code.
- A diagram is drawn in Mermaid, never in ASCII art.
- Keep changes minimal and within the established structure; if a change seems to require breaking a rule of *Components and glue*, or giving a component what its card in `design/README.md` says it is not responsible for, stop and ask rather than working around it.
