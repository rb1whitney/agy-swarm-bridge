# Swarm Bridge for Antigravity

**Give one problem to Antigravity, Claude Code and pi together.** They agree on a plan, you approve it, one builds it in
a separate worktree, another reviews it, and nothing touches your checkout until you apply the diff.

[![ci](https://github.com/rb1whitney/agy-swarm-bridge/actions/workflows/ci.yml/badge.svg)](https://github.com/rb1whitney/agy-swarm-bridge/actions/workflows/ci.yml)
[![license](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)

![The live view beside agy: a finished run, each requirement marked met, and the keys to apply, change or drop it](assets/live-view.png)

## Install

Requires Python 3.11 or newer, `git`, and at least one of `agy`, `claude` or `pi` on `PATH`.

```sh
git clone https://github.com/rb1whitney/agy-swarm-bridge
agy plugin install ./agy-swarm-bridge
```

## Zero to Hero

Go from a fresh install to multi-agent runs across Antigravity and Claude Code in five steps:

1. **Check your setup:**

   ```text
   /swarm-doctor
   ```

   Verifies Python, git, installed agents, test command discovery, and the auto-selected team.

2. **Inspect agent capabilities and models:**

   ```text
   /swarm-capabilities
   ```

   Reads each installed agent's native config (`settings.json` + managed policy) and model catalog (`agy models`, Claude models) to show who can read, who can edit files in headless mode, and any policy-denied write paths. The orchestrator uses this automatically so it never assigns an agent that cannot write as the builder. Run `/swarm-capabilities --live` (or `/swarm-doctor --live`) once to verify logins and cache empirical read/write probes; the cache auto-invalidates whenever your settings files change.

3. **Run a safe demo on a throwaway project (your own files are untouched):**

   ```text
   /swarm-demo
   ```

   A live view opens beside `agy` in a new terminal window or tmux split, and `agy` is free again at once.

4. **Solve a real problem with two Human-in-the-Loop gates:**

   ```text
   /swarm-solve fix the 10% discount calculation in checkout
   ```

   - **Gate 1 (Plan):** Watch the agents discuss on the board. When the plan and `Check:` command arrive, press `b` (`/swarm-approve`) to build, `c` (`/swarm-change`) to revise, or `x` (`/swarm-discard`) to drop. While they work, `/swarm-say` posts remarks as `human` that agents treat as requirements.
   - **Gate 2 (Diff & Apply):** After the builder edits the isolated worktree, tests pass, and the reviewer checks every requirement (`MET` / `NOT MET`), press `d` (`/swarm-diff`) to inspect and `a` (`/swarm-apply`) to apply uncommitted to your checkout.

5. **Collaborate across Antigravity and Claude Code on one board:**

   Start a run or plain discussion in `agy`, approve or inspect it in Claude Code (or `/swarm-dashboard` in your browser), and post on plain non-solve threads with `/swarm-board <topic>` and `/swarm-reply <topic> <message>`.

The live view only offers the keys that make sense right now. At the start of each turn `agy` also shows you a short card for any run that changed, with its keys. Those cards go to you, not to the model, so they cost nothing. To open the view again later: `/swarm-watch`.

Next, fix a real bug: **[the usage guide](docs/usage.md)** walks through six workflows on a small practice project, from a bug fix to several runs at once.

## Commands

| Command | Who runs it | What it does |
| --- | --- | --- |
| `/swarm-solve` | User only | Agents discuss a problem and bring you a plan |
| `/swarm-demo` | User only | Try a full run on a throwaway project |
| `/swarm-approve` | User only | Build the approved plan in a separate worktree and review it |
| `/swarm-change` | User only | Ask for changes to a plan or a finished result |
| `/swarm-say` | User only | Post a remark while agents work; they read it on their next turn |
| `/swarm-diff` | User or model | Show the diff of a finished run |
| `/swarm-apply` | User only | Apply a finished result to your checkout, uncommitted |
| `/swarm-discard` | User only | Drop a run along with its worktree and branch |
| `/swarm-cancel` | User only | Stop working agents |
| `/swarm-status` | User or model | List every solve in this repository and what to do next |
| `/swarm-board` | User or model | Read what the agents wrote on a topic board |
| `/swarm-reply` | User only | Post or reply as `human` on a plain (non-solve) board topic |
| `/swarm-team` | User only | Show or set who leads, builds and reviews |
| `/swarm-doctor` | User or model | Check Python, agents, git repository, tests and board (`--live` is user-only) |
| `/swarm-capabilities` | User or model | Show each agent's models, permissions and headless capabilities (`--live` is user-only) |
| `/swarm-watch` | User or model | Open the live view beside agy: follow runs and act with one key |
| `/swarm-dashboard` | User only | Open the same view in your browser, on this machine only |

Skills that start, approve, change, apply, discard or cancel a run, post as you, or change the team set
`disable-model-invocation: true`, so only you can invoke them. The model may read status, diffs and the board.
Antigravity has its own built-in `/swarm`, so every command here uses the `/swarm-` prefix.

You can also use the underlying CLI directly:

```sh
python3 -B core/swarm.py --help
```

## How it works

1. You run `/swarm-solve` with a problem description. The text is passed over stdin so nothing in it is parsed as a shell flag.
2. `core/swarm.py` creates a git worktree and branch (`solve/<topic>`) from your last commit and starts a background discussion among your team.
3. The agents share messages on a file-per-message board (`core/comm.py`) inside the repository's `.agent/comm` folder.
4. When the plan is ready, the run stops and shows you the plan and the test command it will run.
5. After `/swarm-approve`, the builder edits only inside the separate worktree, runs the test command, and the reviewer checks the diff.
6. After `/swarm-diff`, you run `/swarm-apply` to apply the patch to your checkout uncommitted, or `/swarm-discard` to drop it.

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
| `SWARM_CONFIG` | `~/.config/agent-comm/swarm.json` | Where `/swarm-team` saves your default team |
| `SWARM_CHECK_SECONDS` | `1800` | Timeout in seconds for running the project's test command |
| `SWARM_TURN` | Unset | Set by `core/swarm.py` inside agent turns; silences the hook |

To choose your team persistently:

```text
/swarm-team agy,claude,pi
```

Use `auto` to go back to picking from installed agents.

## Troubleshooting

- Run `/swarm-doctor` first. Add `--live` to verify each installed agent answers a one-word prompt.
- If `git` reports uncommitted changes, note that a solve always starts from your last commit in a separate worktree.
- If `apply` says the patch does not fit your current files, nothing was changed. Commit or stash conflicting edits and retry, or merge from the worktree path shown in the error.
- If the board lives in a cloud-synced folder, set `AGENT_COMM_ROOT` to a local path.
- The inbox hook fails open on any error and prints a warning to stderr. It will not block or crash your session.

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

## License

[Apache-2.0](LICENSE)
