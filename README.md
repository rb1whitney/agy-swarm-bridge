# Swarm Bridge for Antigravity

**Give one problem to Antigravity, Claude Code, pi and Codex together.** They agree on a plan, you approve it, one builds it in
a separate worktree, another reviews it, and nothing touches your checkout until you apply the diff.

[![ci](https://github.com/rb1whitney/agy-swarm-bridge/actions/workflows/ci.yml/badge.svg)](https://github.com/rb1whitney/agy-swarm-bridge/actions/workflows/ci.yml)
[![license](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)

## Install

Requires Python 3.11 or newer, `git`, and at least one of `agy`, `claude`, `pi` or `codex` on `PATH`.

It is tested on Linux with every change. macOS likely works too: it ran on a MacBook, and the tests run there weekly.

```sh
git clone https://github.com/rb1whitney/agy-swarm-bridge
agy plugin install ./agy-swarm-bridge
```

## First run in 60 seconds

1. Check your setup:

   ```text
   /swarm-bridge:team doctor
   ```

2. Run a safe demo on a throwaway project. Your own repository files are not involved:

   ```text
   /swarm-bridge:swarm
   ```

   It asks which of your agents should work on it with one-click choices. The agents use your own
   accounts. Then a live view opens beside agy, in a new terminal window or a tmux split.

3. Watch the agents talk in the view. When the plan is ready, you get a desktop notice and the view shows it. Press
   `b` to build it, `c` to ask for a change, or `x` to drop it.

4. When the result is ready, press `d` for the diff and `a` to apply it. `tab` switches between the overview, the
   discussion and the diff, and `q` closes the view.

The view only offers the keys that make sense right now. At the start of each turn agy also shows you a short card for
any run that changed, with its keys. Those cards go to you, not to the model, so they cost nothing.

To open the live view or inspect runs: `/swarm-bridge:board`.

Every solve starts with a one-click choice: **Single agent** (no swarm) or **Team** (your saved regular team, or pick one inline).

To configure teams, presets, retro lessons, models, or setup diagnostics: `/swarm-bridge:team`.

Next, fix a real bug: **[the usage guide](docs/usage.md)** walks through workflows on a small practice project.

## Commands

| Command | Who runs it | What it does |
| --- | --- | --- |
| `/swarm-bridge:swarm` | User only | Engage or steer a swarm interactively (single agent vs team, plan approval, build, diff, apply) |
| `/swarm-bridge:board` | User or model | Render runs, thread details, diffs, reports, and inline replies directly in chat (`[<#\|topic>] [diff\|report\|say <msg>\|all]`) |
| `/swarm-bridge:team` | User only | Interactively configure teams, named presets, retro lessons (`learn <topic> [words]`, `dismiss <topic>`), models, and diagnostics |

`/swarm-bridge:swarm` and `/swarm-bridge:team` set `disable-model-invocation: true`, so only you can invoke them.
`/swarm-bridge:board` is read-only. You never need to type follow-up slash commands or copy topic slugs; every step uses
one-click choices.

Started outside a project? agy keeps your request and asks which project to use. To name it yourself, put
`--in <folder>` before the problem. For one solve across several repositories, put `--repo <folder>` before it, once for
each.

You can also use the underlying CLI directly:

```sh
python3 -B core/swarm.py --help
python3 -B core/swarm.py report <topic>
python3 -B core/swarm.py proof <topic> [--verify-only|--json|--require-sig|--expect-root <sha256>]
```

Every solve records an in-flight SHA-256 hash-chained proof ledger (`<topic>.proof.jsonl`, unsigned by default; pass `--sign-proof` on `solve` to attach topic-bound HMAC signatures using `AGENT_COMM_KEY_FILE`).

## How it works

1. You run `/swarm-bridge:swarm` with a problem description (or bare to steer an active run).
2. Choose **Single agent** (handled directly here) or **Team** (saved regular team, preset, or natural-language override).
3. `core/swarm.py` creates a git worktree and branch (`solve/<topic>`) only after a team is chosen and runs discussion in the background.
4. When the plan is ready, you see it inline and pick **Build it**, **Build in parallel** (if split), **Change plan**, or **Drop it** with one click.
5. After building, testing, and review, pick **Apply to checkout**, **See diff**, **Change result**, or **Drop it** with one click.

The inbox hook (`hooks/inbox.py`) watches topics where `agy` is on the roster and not stopped. It reports unread message IDs and a read command only, never raw message bodies. On `Stop`, it checks what `agy` has actually read with its own cursor, not just what it was notified about.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `AGENT_COMM_ROOT` | `.agent/comm` | Board root directory (relative paths resolve against the repo) |
| `AGENT_COMM_TOPIC` | Roster discovery | Comma-separated topic names for `hooks/inbox.py` |
| `AGENT_COMM_HOOKS` | `1` | Set to `0` to turn off the inbox hook |
| `AGENT_COMM_STATE` | `~/.cache/agent-comm/state` | Run state and read cursors, kept off the board |
| `AGENT_COMM_KEY_FILE` | `~/.config/agent-comm/board.key` | Optional HMAC-SHA256 key for signing board posts |
| `SWARM_TEAM` | Saved config or auto | Override the default team (for example `agy,claude,pi`) |
| `SWARM_CONFIG` | `~/.config/agent-comm/swarm.json` | Where `/swarm-bridge:team` saves your default team |
| `SWARM_CHECK_SECONDS` | `1800` | Timeout in seconds for running the project's test command |
| `SWARM_TURN` | Unset | Set by `core/swarm.py` inside agent turns; silences the hook |

To choose your team persistently:

```text
/swarm-bridge:team agy,claude,pi
```

Use `auto` to go back to picking from installed agents.

## Troubleshooting

- Run `/swarm-bridge:team doctor` first. Add `--live` to give each agent of your team one tiny turn, to see that it is logged in and
  that the builder may edit files.
- If `git` reports uncommitted changes, note that a solve always starts from your last commit in a separate worktree.
- If `apply` says the patch does not fit your current files, nothing was changed. Commit or stash conflicting edits and retry, or merge from the worktree path shown in the error.
- If the board lives in a cloud-synced folder, set `AGENT_COMM_ROOT` to a local path.
- The inbox hook fails open on any error and prints a warning to stderr. It will not block or crash your session.

## Update

```sh
git -C agy-swarm-bridge pull
agy plugin install ./agy-swarm-bridge
```

agy keeps its own copy, so pulling alone changes nothing. Installing again replaces that copy.

## Uninstall

Remove the plugin from Antigravity:

```sh
agy plugin uninstall swarm-bridge
```

Optional cleanup:

- Saved runs and cursors live under `~/.cache/agent-comm/state` (or `AGENT_COMM_STATE`).
- Team config and signing key live under `~/.config/agent-comm` (or `SWARM_CONFIG` and `AGENT_COMM_KEY_FILE`).
- Per-repository boards live under `.agent/comm` (or `AGENT_COMM_ROOT`).

## Security

Agents run as you, with your logins, in a worktree next to your repository. Your checkout changes only when you apply,
and applying never commits. The problem you type reaches the agents over standard input, never inside a shell command.
In agy's auto mode the plugin's scripts run without a permission prompt, which is why the commands that act are
user-only. [SECURITY.md](SECURITY.md) says what is and is not protected.

## More

- [How it works](docs/how-it-works.md), with a diagram
- [Troubleshooting](docs/troubleshooting.md)
- [The board format](core/PROTOCOL.md)
- The same flow in [Claude Code](https://github.com/rb1whitney/claude-swarm-bridge) and [pi](https://github.com/rb1whitney/pi-swarm-bridge)

## Development

Run the test suite (stdlib `unittest` only):

```sh
python3 -B -m unittest discover -s tests
```

Run the shared core tests:

```sh
python3 -B -m unittest discover -s core/tests
```

Validate the plugin layout strictly:

```sh
agy plugin validate --strict .
```

## Proof ledger

Every solve records an in-flight, append-only SHA-256 hash-chained proof ledger (`<topic>.proof.jsonl`, mode `0600`,
`O_NOFOLLOW`, `flock`-locked) outside the agent-writable worktree. It binds `start`, `plan`, `approve`, baseline and
attempt checks (`pre_check_diff_sha256` captured before checks run, in-memory `log_sha256`), `review` requirements,
`done`, and `apply` so gaps stay visible instead of being hidden behind post-hoc prose.

- **Default (unsigned):** zero key setup; detects edits, deletions, and reordering.
- **Opt-in signing (`--sign-proof`):** attaches topic-bound HMAC-SHA256 signatures using `AGENT_COMM_KEY_FILE`.
- **Inspect or verify:**

```sh
python3 -B core/swarm.py proof <topic> [--verify-only|--json|--require-sig|--expect-root <sha256>]
# Solo (non-swarm) runs:
python3 -B core/proof.py append <ledger.proof.jsonl> --phase check --actor solo --cmd "pytest" --exit 0
python3 -B core/proof.py explain <ledger.proof.jsonl> [--require-sig --expect-root <sha256> --json]
```

Paste the rendered proof table and `Root: <sha256>` hash into pull requests, and pin `--expect-root <sha256>` to detect
tail truncation later. Local HMAC signing proves writer possession of `board.key` only; CI re-execution from the PR head
SHA remains the authoritative merge gate.

## Credit

The idea comes from the swarm in Google Antigravity. Geneviève Huskens, Staff DevRel Engineer at Google DeepMind, talks
about it in [How Google DeepMind Engineers Work With Coding Agents](https://www.youtube.com/watch?v=GAsBsy2cXGk) on Beyond
Coding. This project is independent: it is not made or endorsed by Google, Anthropic or the pi project.

## License

[Apache-2.0](LICENSE)
