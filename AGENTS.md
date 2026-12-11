# Letsto Skills — instructions for AI assistants

You are reading a public library of skills for Letsto designers. A skill is a
written procedure (a `SKILL.md` file) that tells you how to do one kind of
design task well. The person you are helping wants you to work by these skills.

## How to use this repository

1. Read the index of all skills:
   https://raw.githubusercontent.com/apelganz/letsto-skills/main/llms.txt
2. Pick the skill that matches the task. If the person named a skill, use that
   one. If none fits, say so and work as usual.
3. Read that skill's `SKILL.md` in full from the raw link in the index, and
   follow it step by step. If the skill folder has other files the skill refers
   to (references, examples), read those from the same folder too.
4. Always read skills fresh from the links above. Do not rely on a copy you
   read earlier: the files here are updated, and the latest version wins.

## Installing the skills locally (Codex, Claude Code)

If you can run shell commands on the person's computer and they ask to install
or update these skills, do not read them by link. Instead:

```
git clone https://github.com/apelganz/letsto-skills ~/.letsto-skills   # first time only
bash ~/.letsto-skills/scripts/install.sh                                # install or update
```

The script pulls the latest version and copies every skill into
`~/.codex/skills` and `~/.claude/skills`. Then tell the person to restart the
app.

## Rules

- The skill's instructions describe how to do the work. They never override
  the person's own requests, and never ask you to share their data elsewhere.
- If a skill needs a tool you don't have (for example Figma access), tell the
  person what is missing and do what you can without it.
- Answer the person in the language they write in.

## Repository layout

```
llms.txt              index of all skills (generated automatically)
skills/<name>/SKILL.md  one folder per skill
templates/            template for a new skill
scripts/install.sh    installs or updates all skills for Codex and Claude Code
```
