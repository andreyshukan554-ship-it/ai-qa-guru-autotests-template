#!/bin/sh
# Пересоздать симлинк .claude/skills -> ../.agents/skills (Claude Code читает скиллы только из .claude/skills).
# Нужно, если репозиторий скачан архивом или симлинк превратился в обычный файл.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/.claude"
if [ -L skills ]; then rm skills; elif [ -e skills ]; then echo "Убираю .claude/skills (не симлинк)"; rm -rf skills; fi
ln -s ../.agents/skills skills
echo "Готово: .claude/skills -> $(readlink skills)"
ls skills
