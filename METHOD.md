# The method
How work on a project proceeds, the same for every project that has this repository at `.claude/skills`. What is particular to a project — what it is, where its stories, design and tests are, its commands — is its `AGENTS.md`, above all its *Workflow*; how it is built is its `design/README.md`. Read all three before making changes.

## How work proceeds
Every feature, however small, goes through the same stages, and each stage is reviewed by the maintainer before the next one starts:

1. **User stories.** Change the stories first, if the behaviour changes. They are a living document: they describe the current intended behaviour only; stories that no longer apply are removed, not kept as history (git has the history).
2. **User experience.** The user interface as the changed stories need it, built for real — every screen, element and state, with the stories' texts and its look finished — with stubs behind what later stages write. The maintainer reviews it by using it and from its screenshots. A story with no screen has no user experience.
3. **End-to-end tests.** Each changed story played from the outside against the running system, with the points where a screen is compared with its approved screenshot; they depend on the stories and the user interface of stage 2 alone, so they come before the design, and they fail.
4. **Design.** The ports (interfaces and the value types they exchange) of every component the stories reach, and the migration the stories need, and `design/README.md` when the stories give a component a new responsibility or interaction, or need a new component — which most stories do not. Those files only: the rest of the code may stop compiling against them. This is what the maintainer decides on; everything behind it is the later stages'.
5. **Unit tests.** The code compiles again with stub bodies where it no longer fits the ports, and unit tests are written against the ports and pure functions. They compile and fail.
6. **Implementation.** Code that makes the unit and end-to-end tests pass, screenshots ignored: the stubs of stage 2 filled and its temporary code removed, the user interface otherwise as stage 2 built it.
7. **Finalize.** Every end-to-end test run with its screenshots compared: the screenshots the changed stories add or change are taken, judged against the stories and stage 2's review by a subagent, and shown to the maintainer; any other screen that changed is a regression, back to stage 6.

A project without a user interface (its *Workflow* says so) has no stage 2 and no stage 7, and its end-to-end tests compare no screenshots: its features go through stages 1, 3, 4, 5 and 6.

A feature that reaches several components is one change: the stories, the design, the tests and the code of every component it touches, in one pull request.

If a later stage needs to deviate from an earlier one, the earlier stage's artefact is updated in the same change, and the maintainer is told.

Write only what is true now, in the stories, the design, code comments and test names. When something is removed or renamed, delete every mention of it: never write that a screen, command, rule or type "no longer exists", "was replaced by", "is gone" or "used to", and never explain a decision by the old state of things.

## The skills
Each stage is a skill in `.claude/skills/`, started by the maintainer: `/stories`, `/ux`, `/e2e-tests`, `/design`, `/unit-tests`, `/implement`, `/finalize`; `/screenshots` shows the user interface in the chat at any time. A skill does its own stage only, within the files it names, and stops for review; **never start the next stage on your own**, and never do a stage's work outside its skill. A stage with nothing to change says so instead of inventing work. `/coverage` checks, at any time, which stories the tests do not really cover.

The skills hold nothing particular to a project: what they need from it is its *Workflow* and `design/README.md` ([`README.md`](README.md) says what those hold). They are one set for every project, kept in this repository: a change to the method is made here, for every project, never in one project's copy.

## Language
Everything committed is in **English** — code, comments, docs, commit messages — whatever language the conversation with the maintainer happens in. What the product itself speaks is the project's `AGENTS.md`'s.

## General conventions
- A module's doc comment says what its code cannot: the rule it keeps that its callers rely on, the outside constraint it works around (a messenger's limit, an API's behaviour), why it is built the way it is. It cites the stories it serves. It does not retell the code.
- A diagram is drawn in Mermaid, never in ASCII art.
- Keep changes minimal and within the established structure; if a change seems to require breaking a rule of `design/README.md`, stop and ask rather than working around it.
