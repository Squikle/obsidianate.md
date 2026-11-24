#!/bin/sh
# Install the obsidianate skill and /obsidianate command.
#
#   ./install.sh [--link] [--force] [opencode|claude|agents|all]
#   curl -fsSL https://raw.githubusercontent.com/Squikle/obsidianate.md/main/install.sh | sh
#
# Default target: opencode. Default mode: copy (rerun after `git pull` to update).
# --link  symlink instead of copy, so edits in the clone apply at once.
# --force replace an existing file or folder of the same name that is not from obsidianate.
set -eu

REPO_URL="https://github.com/Squikle/obsidianate.md.git"
NAME="obsidianate"
MODE=copy
FORCE=0
TARGET=opencode

for arg in "$@"; do
  case "$arg" in
    --link) MODE=link ;;
    --force) FORCE=1 ;;
    opencode|claude|agents|all) TARGET="$arg" ;;
    -h|--help) sed -n '2,9p' "$0"; exit 0 ;;
    *) echo "unknown argument: $arg" >&2; exit 2 ;;
  esac
done

# Find the repository: next to this script, or clone it (curl | sh).
SRC=""
if [ -f "$0" ]; then
  DIR=$(cd "$(dirname "$0")" && pwd)
  [ -f "$DIR/skills/$NAME/SKILL.md" ] && SRC="$DIR"
fi
if [ -z "$SRC" ]; then
  SRC="${OBSIDIANATE_HOME:-$HOME/.local/share/$NAME}"
  if [ -d "$SRC/.git" ]; then
    git -C "$SRC" pull --ff-only --quiet
  else
    git clone --quiet "$REPO_URL" "$SRC"
  fi
fi

place() { # place <source> <destination>
  src="$1"; dest="$2"
  mkdir -p "$(dirname "$dest")"
  if [ -L "$dest" ]; then
    rm "$dest"
  elif [ -e "$dest" ]; then
    # An earlier copy of this skill or command is replaced; anything else needs --force.
    if [ "$FORCE" -ne 1 ] && ! grep -qs -e "^name: $NAME\$" -e "Load the \`$NAME\` skill" "$dest" "$dest/SKILL.md"; then
      echo "skip  $dest exists and is not from $NAME (rerun with --force to replace)" >&2
      return 0
    fi
    rm -rf "$dest"
  fi
  if [ "$MODE" = link ]; then ln -s "$src" "$dest"; else cp -R "$src" "$dest"; fi
  echo "$MODE  $dest"
}

CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
install_opencode() {
  place "$SRC/skills/$NAME" "$CONFIG/opencode/skills/$NAME"
  place "$SRC/commands/$NAME.md" "$CONFIG/opencode/commands/$NAME.md"
}
install_claude() {
  place "$SRC/skills/$NAME" "$HOME/.claude/skills/$NAME"
  place "$SRC/commands/$NAME.md" "$HOME/.claude/commands/$NAME.md"
}
install_agents() {
  place "$SRC/skills/$NAME" "$HOME/.agents/skills/$NAME"
}

case "$TARGET" in
  opencode) install_opencode ;;
  claude) install_claude ;;
  agents) install_agents ;;
  all) install_opencode; install_claude ;;
esac
echo "done. Start a new session and run /$NAME."
