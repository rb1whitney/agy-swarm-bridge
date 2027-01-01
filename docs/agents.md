# Agent Guide — agy-swarm-bridge

Antigravity plugin `swarm-bridge`: one problem goes to several agents, the user approves the plan and applies the diff.

**IMPORTANT: Prefer retrieval-led reasoning over pre-training-led reasoning** for the plugin manifest, hooks, skills, the
board protocol and `core/`. Find the file in an index below and read it before you answer or edit. Code and `--help` win
over this guide.

## Skills Index

```text
[Skills Index]|root: .
|skills/swarm:{SKILL.md}
|skills/board:{SKILL.md}
|skills/team:{SKILL.md}
|skills/agent-board:{SKILL.md}
|swarm = /swarm-bridge:swarm, user-only (disable-model-invocation: true): turnkey solve, plan approval, build, diff, apply
|board = /swarm-bridge:board, user or model: strictly read-only inline board, thread, diff, report via render.py --read-only
|team = /swarm-bridge:team, user-only (disable-model-invocation: true): team compose, presets, retro learn/dismiss, doctor, stats
|agent-board = /swarm-bridge:agent-board, user or model: open board (lead, join, peer), receive loop, sig_status, bridge-native, proof ledger
|../../core/*.py paths in a SKILL.md start at the skill's folder and must stay inside this repo
```

## Repo Index

```text
[Repo Index]|root: .|every file in a listed folder is named here; tests/test_package.py checks it
|hooks:{inbox.py}
|core:{PROTOCOL.md,README.md,agents.py,comm.py,env.py,flow.py,manifest.json,message.schema.json,proof.py,record.py,render.py,report.py,retro.py,swarm.py,verify.py}
|tests:{test_inbox.py,test_package.py}
|docs:{agents.md,how-it-works.md,proof-ledger.md,troubleshooting.md,usage.md}
|.github/workflows:{ci.yml,core-sync.yml,macos.yml}
```

| Question | Read |
| --- | --- |
| Plugin manifest, description limits, suggested prompts | `plugin.json`, `tests/test_package.py` |
| Inbox hook (`SessionStart`/`PreInvocation`/`Stop`), card output | `hooks.json`, `hooks/inbox.py`, `tests/test_inbox.py` |
| Turnkey solve flow, `ask_question` menus, stdin discipline | `skills/swarm/SKILL.md`, `skills/team/SKILL.md` |
| Read-only board rendering | `skills/board/SKILL.md`, `core/render.py` |
| Open-board coordination, signatures, `bridge-native`, proof ledger | `skills/agent-board/SKILL.md`, `core/PROTOCOL.md`, `core/comm.py` |
| Solve workflow, agent turns, worktrees | `core/README.md` (tour), then `core/flow.py`, `core/agents.py`, `core/swarm.py` |
| Proof ledger and what it does not prove | `docs/proof-ledger.md`, `core/proof.py` |
| User-facing workflows and troubleshooting | `docs/usage.md`, `docs/how-it-works.md`, `docs/troubleshooting.md` |

## Invariants

- **Slash-command prefix:** Antigravity exposes plugin skills as `/swarm-bridge:<skill>`. Never write unprefixed slash
  commands for `swarm`, `board`, `team`, or `agent-board` in `README.md`, `plugin.json`, `docs/*.md`, `skills/*/SKILL.md`,
  or `hooks/*.py` (`tests/test_package.py` fails on bare names).
- **No root `AGENTS.md`:** `agy plugin validate --strict .` rejects a root `AGENTS.md` (warns plugins load rules from
  `rules/`, which would leak repo dev instructions into user workspaces). Keep repo agent guidance here in `docs/agents.md`.
- **Skill registration:** Any new skill under `skills/<name>/SKILL.md` must be added to `EXPECTED_SKILLS` in
  `tests/test_package.py`, `[Skills Index]` above, and the `README.md` Commands table. Add to `USER_ONLY_SKILLS` only if
  `disable-model-invocation: true`.
- **Read-only board:** `skills/board/SKILL.md` must invoke `render.py --read-only` and never use `ask_question` or post.
- **Stdin discipline:** User-supplied text (`solve`, `change`, `say`, `answer`, `learn <topic> -`) must always pass via
  stdin (`-`), never shell arguments.
- **Inbox hook (`hooks/inbox.py`):** Must fail open on error (stderr warning, exit `0`), report unread IDs only (never raw
  message bodies), stay silent when `SWARM_TURN` is set, and honor `AGENT_COMM_HOOKS=0`.
- **Approvals:** No flag that skips an approval or a hook in code, skills, docs, or CI, and no symlinks.
  `tests/test_package.py` scans every file git tracks or would track.

## Shared Core

`core/` is the same, byte for byte, in all three plugins (`core/manifest.json`, `.github/workflows/core-sync.yml`).
Python 3.11+ standard library only, nothing plugin-specific, and a docstring on every `cmd_*` and every function of 15
lines or more. After a change run `python3 -B core/verify.py --write` here, then
`python3 -B core/verify.py --from <this repo>` in each of the others.

| | `agy-swarm-bridge` | `claude-swarm-bridge` | `pi-swarm-bridge` |
| --- | --- | --- | --- |
| Runtime | Python hook and Markdown skills | TypeScript hooks module, `hooks/register.tsx` | TypeScript extension, `extensions/index.ts` |
| Manifest | `plugin.json` | `.claude-plugin/plugin.json`, `hooks/hooks.json` | `package.json` (`pi.extensions`, `pi.skills`, `files`) |
| User commands | `/swarm-bridge:swarm`, `:board`, `:team`, `:agent-board` | `swarm`, `swarm-board`, `swarm-team` slash commands, `/swarm-bridge:agent-board` | `swarm`, `swarm-board`, `swarm-team` slash commands |
| Model surface | `agent-board`, `board` | `agent-board`, read-only command forms, `swarm-team save` | `agent-board`, `swarm_read`, `swarm_post`, `swarm_wait` |
| Wake-up | `hooks/inbox.py`, `comm.py wait`, `bridge-native` | poll for topic `crew`; else `comm.py wait` or `Monitor` | status poll, `swarm_wait` |
| Agent guide | `docs/agents.md` (strict validation refuses root `AGENTS.md`) | `AGENTS.md` | `AGENTS.md` |
| Validation | `unittest`, `agy plugin validate --strict .` | `claude plugin validate --strict .`, `claude plugin test .`, `unittest` | `npm run typecheck`, `npm run test:extension`, `npm pack --dry-run`, `bench/run.py --check` |

## Verify

Run all of it before a commit or a pull request:

```sh
python3 -B core/verify.py
python3 -B -m unittest discover -s core/tests
python3 -B -m unittest discover -s tests
agy plugin validate --strict .
ruff check .
git ls-files -z '*.md' | xargs -0 markdownlint-cli2
```
