#!/bin/sh
# Installs the Flow skills for Claude Code on macOS or Linux: each folder of skills/ becomes a symlink in
# ~/.claude/skills pointing back at this folder, so an edit here is what the CLI loads. A skill of the
# same name that is a real folder (not a link) is moved to ~/.claude/skills-backup-<date> first.
#
#   sh install.sh               install or refresh
#   sh install.sh --copy        copy instead of linking
#   sh install.sh --uninstall   remove the links this script made
set -eu

mode="${1:-}"
case "$mode" in ""|--copy|--uninstall) ;; *) echo "usage: sh install.sh [--copy | --uninstall]" >&2; exit 2 ;; esac

repo="$(cd "$(dirname "$0")" && pwd)/skills"
target="$HOME/.claude/skills"
backup="$HOME/.claude/skills-backup-$(date +%Y-%m-%d-%H%M)"
mkdir -p "$target"

for skill in "$repo"/*/; do
    skill="${skill%/}"
    name="$(basename "$skill")"
    dest="$target/$name"
    if [ "$mode" = "--uninstall" ]; then
        if [ -L "$dest" ]; then rm "$dest"; echo "removed  $name"; fi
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

[ "$mode" = "--uninstall" ] || printf '\nFlow %s in %s. In Claude Code: /reload-skills, then /flow.\n' "$(cat "$repo/flow/VERSION")" "$target"
