# Loading the skill

The pipeline runs without any skill: `python run_all.py` is enough. The skill only
adds a way to ask an assistant to run it and report from the files.

## What it is

`SKILL.md` is a small instruction file. An assistant that supports skills reads it
when the user's request matches its description, so the assistant knows to run
`run_all.py`, which files to read, and which claims not to overstate.

## DeepSeek Harness

```bash
mkdir -p ~/.dsh/skills/citation-audit        # Windows: %USERPROFILE%\.dsh\skills\citation-audit
cp skill/SKILL.md ~/.dsh/skills/citation-audit/
```

Restart the assistant, then ask in plain language, for example: *"Run the citation
audit and tell me which references fall outside the seed's topic set."* The skill
is picked up by its description; no command is typed.

## Any other assistant

Paste `SKILL.md` as the first message of a session, or attach it as a project
instruction file. It is self-contained: it names the commands, the files to read,
and the statements to avoid.

## What the skill does not do

It does not change any number. Every figure comes from the repository, and the
skill's only job is to make an assistant read the right file.
