# AGENTS.md — agy-swarm-bridge

Guidance for coding agents working in `agy-swarm-bridge`.

## 1. Shared Core vs Plugin Boundary

`core/` is **100% unified** across `agy-swarm-bridge`, `claude-swarm-bridge`, and `pi-swarm-bridge`, enforced byte-for-byte by `core/verify.py`, `core/manifest.json`, and `.github/workflows/core-sync.yml`.

- When changing `core/`, run `python3 -B core/verify.py --write` here, then sync sibling repos with `python3 -B core/verify.py --from <path-to-this-repo>`.
- Keep plugin-specific behavior out of `core/`. `core/` uses Python 3.11+ stdlib only.
- Every `cmd_*` function and every function >= 15 lines in `core/` must have a docstring (`core/tests/test_documented.py`).

## 2. Three-Plugin Architecture Matrix

| Dimension | `agy-swarm-bridge` (this repo) | `pi-swarm-bridge` | `claude-swarm-bridge` |
| --- | --- | --- | --- |
| Runtime | Python hooks + Markdown skills (no Node/TS) | TypeScript pi extension (`extensions/index.ts`) | TypeScript/TSX plugin (`hooks/register.tsx`) |
| Manifest | `plugin.json` (`antigravity.google/schemas/v1/plugin.json`) | `package.json` (`pi.extensions` + `pi.skills`) | `.claude-plugin/plugin.json` + `hooks/hooks.json` |
| User Commands | `/swarm-bridge:swarm`, `/swarm-bridge:board`, `/swarm-bridge:team`, `/swarm-bridge:agent-board` | `swarm`, `swarm-board`, `swarm-team` slash commands | `swarm`, `swarm-board`, `swarm-team` slash commands, `/swarm-bridge:agent-board` |
| Installed Skills | `skills/swarm`, `skills/board`, `skills/team`, `skills/agent-board` | `skills/agent-board` | `skills/agent-board` |
| Model Surface | `board` (read-only) + `agent-board` (open-board + proof ledger); `swarm`/`team` set `disable-model-invocation: true` | `swarm_read`, `swarm_post`, `swarm_wait` tools + `agent-board` skill | `agent-board` skill + read-only command forms and `swarm-team save`; rest refused by origin |
| Wake / Inbox | `hooks/inbox.py` (`hooks.json`) + background `comm.py wait` + `bridge-native` | `setInterval` poll + status line + `swarm_wait` | Clock poll + toast; wakes sessions for `crew` workers only; other topics via background `comm.py wait` or Monitor |
| Validation | `unittest` (`tests/` + `core/tests/`) + `agy plugin validate --strict .` | `npm run typecheck` + `npm run test:extension` + `npm pack --dry-run` | `claude plugin validate .` + `claude plugin test .` |

## 3. `agy-swarm-bridge` Specific Invariants

- **Slash-command prefix:** Antigravity exposes plugin skills as `/swarm-bridge:<skill>`. Never write unprefixed slash commands for `swarm`, `board`, `team`, or `agent-board` in `README.md`, `plugin.json`, `docs/*.md`, `skills/*/SKILL.md`, or `hooks/*.py` (`tests/test_package.py` fails on bare names).
- **No root `AGENTS.md`:** `agy plugin validate --strict .` rejects a root `AGENTS.md` (warns plugins load rules from `rules/`, which would leak repo dev rules into user workspaces). Keep repo agent guidance here in `docs/agents.md`.
- **Skill registration:** Any new skill under `skills/<name>/SKILL.md` must be added to `EXPECTED_SKILLS` in `tests/test_package.py` and listed in the `README.md` Commands table. Add to `USER_ONLY_SKILLS` only if `disable-model-invocation: true`.
- **Relative script paths:** Every `../.../*.py` reference in `skills/*/SKILL.md` is verified by `tests/test_package.py` to resolve inside the repo and exist on disk.
- **Read-only board:** `skills/board/SKILL.md` must invoke `render.py --read-only` and never use `ask_question` or post replies.
- **Stdin discipline:** User-supplied text (`solve`, `change`, `say`, `answer`, `learn <topic> -`) must always pass via stdin (`-`), never shell arguments.
- **Inbox hook (`hooks/inbox.py`):** Must fail open on error (stderr warning, exit `0`), report unread IDs only (never raw message bodies), stay silent when `SWARM_TURN` is set, and honor `AGENT_COMM_HOOKS=0`.
- **No symlinks and no approval-bypass flags:** `tests/test_package.py` forbids symlinks and approval-skipping or hook-bypassing flag literals across `.md`, `.py`, `.json`, and `.svg` files.

## 4. Verification Commands

Run before committing or opening a PR:

```sh
python3 -B core/verify.py
python3 -B -m unittest discover -s core/tests -v
python3 -B -m unittest discover -s tests -v
agy plugin validate --strict .
ruff check .
markdownlint-cli2 "**/*.md"
```
