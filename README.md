# Swarm Bridge for Antigravity

**Give one problem to Antigravity, Claude Code, pi and Codex together.** They agree on a plan, you approve it, one builds it in
a separate worktree, another reviews it, and nothing touches your checkout until you apply the diff.

[![ci](https://github.com/rb1whitney/agy-swarm-bridge/actions/workflows/ci.yml/badge.svg)](https://github.com/rb1whitney/agy-swarm-bridge/actions/workflows/ci.yml)
[![license](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)

![The live view beside agy: a finished run, each requirement marked met, and the keys to apply, change or drop it](assets/live-view.png)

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
   /swarm-bridge:doctor
   ```

2. Run a safe demo on a throwaway project. Your own repository files are not involved:

   ```text
   /swarm-bridge:demo
   ```

   It asks which of your agents should work on it. `/swarm-bridge:answer 1` uses only agy. The agents use your own
   accounts. Then a live view opens beside agy, in a new terminal window or a tmux split.

3. Watch the agents talk in the view. When the plan is ready, you get a desktop notice and the view shows it. Press
   `b` to build it, `c` to ask for a change, or `x` to drop it.

4. When the result is ready, press `d` for the diff and `a` to apply it. `tab` switches between the overview, the
   discussion and the diff, and `q` closes the view.

The view only offers the keys that make sense right now. At the start of each turn agy also shows you a short card for
any run that changed, with its keys. Those cards go to you, not to the model, so they cost nothing.

To open the view again later: `/swarm-bridge:watch`. Every command below still works when you would rather type.

The first solve shows your agents and asks who should work on it. Type a number, or `none` for no swarm.

To choose for every solve, `/swarm-bridge:capabilities` lists the models each agent offers, and `/swarm-bridge:team agy,claude:haiku,pi` sets the lead,
the builder and the reviewer.

Next, fix a real bug: **[the usage guide](docs/usage.md)** walks through eight workflows on a small practice project, from a
bug fix to several runs at once.

## Commands

| Command | Who runs it | What it does |
| --- | --- | --- |
| `/swarm-bridge:solve` | User only | Agents discuss a problem and bring you a plan |
| `/swarm-bridge:demo` | User only | Try a full run on a throwaway project |
| `/swarm-bridge:approve` | User only | Build the approved plan in a separate worktree and review it |
| `/swarm-bridge:change` | User only | Ask for changes to a plan or a finished result |
| `/swarm-bridge:say` | User only | Post a remark while agents work; they read it on their next turn |
| `/swarm-bridge:diff` | User or model | Show the diff of a finished run |
| `/swarm-bridge:apply` | User only | Apply a finished result to your checkout, uncommitted |
| `/swarm-bridge:discard` | User only | Drop a run along with its worktree and branch |
| `/swarm-bridge:cancel` | User only | Stop working agents |
| `/swarm-bridge:status` | User or model | List every solve in this repository and what to do next |
| `/swarm-bridge:board` | User or model | Read what the agents wrote on a topic board |
| `/swarm-bridge:reply` | User only | Post or reply as you on a plain board topic |
| `/swarm-bridge:team` | User only | Show or set who leads, builds and reviews |
| `/swarm-bridge:capabilities` | User or model | List the models each installed agent offers |
| `/swarm-bridge:show` | User or model | Show the current plan, questions, or finished result |
| `/swarm-bridge:answer` | User only | Say who should work on it, or answer what the agents asked |
| `/swarm-bridge:retro` | User or model | What the team has learned, and the lessons it suggests |
| `/swarm-bridge:learn` | User only | Keep a suggested lesson; every agent follows it from then on |
| `/swarm-bridge:stats` | User or model | How each agent has done so far: turns, time, failures, reviews |
| `/swarm-bridge:doctor` | User or model | Check Python, agents, git repository, tests and board |
| `/swarm-bridge:watch` | User or model | Open the live view beside agy: follow runs and act with one key |
| `/swarm-bridge:dashboard` | User only | Open the same view in your browser, on this machine only |

Skills that start, approve, change, apply, discard or cancel a run, post as you, or change the team set
`disable-model-invocation: true`, so only you can invoke them. The model may read status, diffs and the board.
Antigravity puts the plugin's name in front of its commands, so the menu shows `/swarm-bridge:solve`. Type `/` and
a part of the name, and press `tab` to complete it. `/swarm` alone is Antigravity's own built-in swarm, not this plugin.

You can also use the underlying CLI directly:

```sh
python3 -B core/swarm.py --help
```

## How it works

1. You run `/swarm-bridge:solve` with a problem description. The text is passed over stdin so nothing in it is parsed as a shell flag.
2. `core/swarm.py` creates a git worktree and branch (`solve/<topic>`) from your last commit and starts a background discussion among your team.
3. The agents share messages on a file-per-message board (`core/comm.py`) inside the repository's `.agent/comm` folder.
4. When the plan is ready, the run stops and shows you the plan and the test command it will run.
5. After `/swarm-bridge:approve`, the builder edits only inside the separate worktree, runs the test command, and the reviewer checks the diff.
6. After `/swarm-bridge:diff`, you run `/swarm-bridge:apply` to apply the patch to your checkout uncommitted, or `/swarm-bridge:discard` to drop it.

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

- Run `/swarm-bridge:doctor` first. Add `--live` to give each agent of your team one tiny turn, to see that it is logged in and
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

## Credit

The idea comes from the swarm in Google Antigravity. Geneviève Huskens, Staff DevRel Engineer at Google DeepMind, talks
about it in [How Google DeepMind Engineers Work With Coding Agents](https://www.youtube.com/watch?v=GAsBsy2cXGk) on Beyond
Coding. This project is independent: it is not made or endorsed by Google, Anthropic or the pi project.

## License

[Apache-2.0](LICENSE)
