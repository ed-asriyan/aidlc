# Changing aidlc
This repository is a method, not a project: the skills that take a feature through its stages, and [`METHOD.md`](METHOD.md), the process they belong to. [`README.md`](README.md) says how a project uses this repository, as a git submodule at `.claude/skills`. Read this before changing it.

Every project that uses it takes what is changed here, so a change is made for all of them:
- A skill holds nothing particular to one project. What differs between projects is a value of their `AGENTS.md` *Workflow* — name it among the values the skill reads, and read it there — never a condition on a project's name or kind.
- A project without a user interface has no `ui/README.md`, no `/ui`, `/finalize` or `/screenshots` work and no screenshot tests: the skills that touch them say what they do then.
- Write only what is true now, in English, as `METHOD.md` says.
- `coverage/scripts/story_coverage.sh` and `stories/scripts/story_format.py` are run from a project's root, through `.claude/skills/`.
