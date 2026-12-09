# AGENTS.md

## Repo shape - read first

- Personal archive of Coursera/Packt course material (`courses/`, `specializations/`, `certificates/`, PDFs) - not an application or monorepo.
- No root `package.json`, build, test, CI, linter, or `opencode.json`. There is no repo-wide verification step; work happens inside self-contained course subprojects.
- Run commands from the subproject that owns the files you touch - do not run them from the repo root.
- Paths contain spaces and parentheses. Quote them or use the shell `workdir`; unquoted `cd` into a course path breaks.

## Subprojects with real agent instructions

OpenCode loads the nearest `AGENTS.md`/`CLAUDE.md`, so read it before editing. The maintained ones:

- **Django blog** - in the OpenCode course folder (`courses/Agentic AI Development with OpenCode (Packt 2026)/`), the `Assets - OpenCode Development/MyProjects/` working copy (contains `manage.py`). Read its `AGENTS.md`. The sibling `Complete Project - OpenCode Development/` is the reference copy with its own `AGENTS.md`/`README.md`/`PLAN.md`.
- **Todo React app** - `courses/Intro to Agentic Coding with Claude Code (Packt 2026)/Module1/projects/Complete Projects - AI Dev with Claude/To Do List/react_project/`. Read its `AGENTS.md`, `CLAUDE.md`, and `docs/`. Do not confuse it with the `Starter Projects - .../To Do List/react_project/` lookalike in the same `Module1`.

Other course folders range from slides/notebooks to runnable demos; look for the nearest manifest or `CLAUDE.md` before assuming. Inside the OpenCode course folder, ignore `SKILL.md` (and `.opencode/skills/django-backend-engineer/`): it prescribes DRF, PostgreSQL, pytest, and CBVs, none of which the plain-Django/SQLite app uses.

## Git and large files

- `git status` is noisy by design: many tracked PDFs show as deleted while unrelated untracked course dirs exist. Never `git add -A`/`git add .`, `git clean`, or `git restore` wholesale - stage/restore explicit paths only.
- Git LFS is required: `.gitattributes` routes `*.zip` and a FIFA CSV through LFS (dozens of LFS objects). Confirm `git lfs` works before committing binaries; never rewrite or re-add those files.
- `.gitignore` only covers R artifacts. Some `__pycache__` files are already tracked. Don't commit `*.pyc`, `desktop.ini`, `db.sqlite3`, `node_modules/`, `.venv/`, or `.env`.
- PowerShell here blocks the `npm`/`npx` `.ps1` shims ("running scripts is disabled"); run Node CLIs with `cmd /c` (e.g. `cmd /c npx vitest run`).
