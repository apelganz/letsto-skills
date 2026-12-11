#!/usr/bin/env bash
# Installs or updates all Letsto skills for Codex and Claude Code.
# Safe to run again at any time: it pulls the latest version and re-copies.
#
# First run:
#   git clone https://github.com/apelganz/letsto-skills ~/.letsto-skills
#   bash ~/.letsto-skills/scripts/install.sh
# Update:
#   bash ~/.letsto-skills/scripts/install.sh
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MANIFEST_NAME=".letsto-skills-installed"

# 1. Pull the latest version (skipped when this is not a git clone).
if [ -d "$REPO_DIR/.git" ]; then
  if git -C "$REPO_DIR" pull --ff-only --quiet; then
    echo "Repository: updated to $(git -C "$REPO_DIR" log -1 --format='%h, %cd' --date=short)"
  else
    echo "Repository: could not pull, installing the local copy as is" >&2
  fi
fi

# 2. Collect skill names.
skills=()
for dir in "$REPO_DIR"/skills/*/; do
  [ -f "$dir/SKILL.md" ] && skills+=("$(basename "$dir")")
done
if [ "${#skills[@]}" -eq 0 ]; then
  echo "No skills found in $REPO_DIR/skills" >&2
  exit 1
fi

# 3. Copy into every agent that is present on this computer.
install_into() {
  local label="$1" target="$2"
  mkdir -p "$target"
  local manifest="$target/$MANIFEST_NAME"

  # Remove skills that were installed from here earlier but no longer exist.
  if [ -f "$manifest" ]; then
    while IFS= read -r old; do
      [ -z "$old" ] && continue
      case "$old" in */*|.*) continue ;; esac
      if [ ! -d "$REPO_DIR/skills/$old" ] && [ -d "$target/$old" ]; then
        rm -rf "${target:?}/$old"
        echo "  removed: $old"
      fi
    done < "$manifest"
  fi

  for name in "${skills[@]}"; do
    rm -rf "${target:?}/$name"
    cp -R "$REPO_DIR/skills/$name" "$target/$name"
  done
  printf '%s\n' "${skills[@]}" > "$manifest"
  echo "$label: ${#skills[@]} skill(s) -> $target"
}

installed_any=0
CODEX_DIR="${CODEX_HOME:-$HOME/.codex}"
if [ -d "$CODEX_DIR" ]; then
  install_into "Codex" "$CODEX_DIR/skills"
  installed_any=1
fi
if [ -d "$HOME/.claude" ]; then
  install_into "Claude Code" "$HOME/.claude/skills"
  installed_any=1
fi

if [ "$installed_any" -eq 0 ]; then
  echo "Neither Codex (~/.codex) nor Claude Code (~/.claude) was found on this computer." >&2
  exit 1
fi

echo "Skills: ${skills[*]}"
echo "Done. Restart Codex / Claude Code so the changes are picked up."
