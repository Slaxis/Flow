#!/bin/sh
# Installs the Flow skills for Claude Code on macOS or Linux: each folder of skills/ becomes a symlink in
# ~/.claude/skills pointing back at this folder, so an edit here is what the CLI loads. A skill of the
# same name that is a real folder (not a link) is moved to ~/.claude/skills-backup-<date> first.
# Linked, Flow checks for a new release once a day (skills/flow/scripts/update.py, a hook in settings.json).
#
#   curl -fsSL https://raw.githubusercontent.com/Slaxis/Flow/main/install.sh | sh
#                               from GitHub: clones Flow into ~/.claude/flow (or brings that clone up to
#                               date) and runs the installer of the clone. FLOW_HOME names another folder.
#   sh install.sh               from a folder of Flow: install or refresh
#   sh install.sh --copy        copy instead of linking
#   sh install.sh --uninstall   remove the links this folder made
set -eu

stop() { echo "$1" >&2; exit 1; }

find_python() {
    for name in python3 python; do
        if [ "$("$name" -c 'import sys; print(sys.version_info >= (3, 10))' 2>/dev/null </dev/null)" = "True" ]; then
            echo "$name"
            return 0
        fi
    done
    return 1
}

# Run by a pipe, the script is what `sh` reads from stdin: what is called here must not read it too.
from_github() {
    [ -z "$1" ] || stop "$1 runs from the folder of Flow: its own install.sh (by default, ~/.claude/flow)."
    command -v git >/dev/null || stop "Flow needs git: install it and run this again."
    find_python >/dev/null || stop "Flow needs Python 3.10 or newer: install it and run this again."
    clone="${FLOW_HOME:-$HOME/.claude/flow}"
    if [ -e "$clone/.git" ] && [ -e "$clone/skills/flow/VERSION" ]; then
        git -C "$clone" pull -q --ff-only </dev/null ||
            stop "$clone could not be brought up to date: git says why above. Nothing else changed."
    elif [ -e "$clone" ]; then
        stop "$clone exists and is not a clone of Flow. Move it, or name another folder in FLOW_HOME."
    else
        git clone -q --branch main "${FLOW_REPO:-https://github.com/Slaxis/Flow}" "$clone" </dev/null ||
            stop "the clone failed: git says why above."
    fi
    sh "$clone/install.sh" </dev/null
}

from_folder() {
    mode="$1"
    repo="$(cd "$(dirname "$0")" && pwd)/skills"
    target="$HOME/.claude/skills"
    backup="$HOME/.claude/skills-backup-$(date +%Y-%m-%d-%H%M)"
    mkdir -p "$target"

    others=0  # links of another folder of Flow: an uninstall leaves them, and the hook that updates that folder
    for skill in "$repo"/*/; do
        skill="${skill%/}"
        name="$(basename "$skill")"
        dest="$target/$name"
        if [ "$mode" = "--uninstall" ]; then
            if [ -L "$dest" ]; then
                # Its own link, or one that points nowhere (this folder was moved after it was installed).
                if [ ! -e "$dest" ] || [ "$(cd "$dest" 2>/dev/null && pwd -P)" = "$(cd "$skill" && pwd -P)" ]; then
                    rm "$dest"
                    echo "removed  $name"
                else
                    others=$((others + 1))
                    echo "kept     $name -> $(readlink "$dest") (the link of another folder)"
                fi
            fi
            continue
        fi
        if [ -L "$dest" ]; then
            rm "$dest"
        elif [ -e "$dest" ]; then
            mkdir -p "$backup"
            mv "$dest" "$backup/$name"
            echo "backup   $name -> $backup"
        fi
        if [ "$mode" = "--copy" ]; then
            cp -R "$skill" "$dest"
            echo "copied   $name"
        else
            ln -s "$skill" "$dest"
            echo "linked   $name -> $skill"
        fi
    done

    if [ "$mode" = "--uninstall" ] && [ "$others" -gt 0 ]; then
        echo "kept     the update hook: it is of the folder those links point to"
    elif python="$(find_python)"; then
        case "$mode" in "") hook=--install ;; *) hook=--remove ;; esac
        "$python" "$repo/flow/scripts/update.py" "$hook"
    elif [ "$mode" != "--uninstall" ]; then
        echo "missing  Python 3.10 or newer: Flow needs it. Install it and run this again."
    fi
    if [ "$mode" = "--uninstall" ]; then return 0; fi
    printf '\nFlow %s in %s. In Claude Code: /reload-skills, then /flow.\n' "$(cat "$repo/flow/VERSION")" "$target"
}

# The last lines: a download cut halfway runs nothing.
case "${1:-}" in ""|--copy|--uninstall) ;; *) echo "usage: sh install.sh [--copy | --uninstall]" >&2; exit 2 ;; esac
case "$0" in
    *install.sh) from_folder "${1:-}" ;;
    *) from_github "${1:-}" ;;
esac
