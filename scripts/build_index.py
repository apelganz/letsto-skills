"""Build llms.txt: the index of all skills that AI assistants read first."""

from pathlib import Path

REPO = "apelganz/letsto-skills"
RAW = f"https://raw.githubusercontent.com/{REPO}/main"
ROOT = Path(__file__).resolve().parent.parent


def frontmatter(text: str) -> dict:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    meta = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" in line and not line.startswith((" ", "\t")):
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip().strip("\"'")
    return meta


def main() -> None:
    entries = []
    for skill_md in sorted((ROOT / "skills").glob("*/SKILL.md")):
        meta = frontmatter(skill_md.read_text(encoding="utf-8"))
        folder = skill_md.parent.name
        name = meta.get("name") or folder
        description = meta.get("description", "").replace("\n", " ")
        entries.append(f"- [{name}]({RAW}/skills/{folder}/SKILL.md): {description}")

    body = "\n".join(entries) if entries else "- (no skills yet)"
    out = f"""# Letsto Skills

> Public library of skills for Letsto designers. Each skill is a SKILL.md file
> with step-by-step instructions for one design task. Pick the skill that fits
> the task, read its SKILL.md in full from the link below, and follow it.
> Always read the files fresh: they are updated often.

How to use this library: {RAW}/AGENTS.md

## Skills

{body}
"""
    (ROOT / "llms.txt").write_text(out, encoding="utf-8")
    print(f"llms.txt: {len(entries)} skill(s)")


if __name__ == "__main__":
    main()
