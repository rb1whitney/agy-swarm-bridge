---
name: solve
description: Have Antigravity, Claude Code, pi and Codex discuss a problem and bring you a plan.
disable-model-invocation: true
---

# /swarm-bridge:solve

Start a solve in the background only after confirming the problem and team setup.

1. If the user gave no problem text, ask what they want to solve in one plain sentence (no error tone) and mention that a single agent is the default unless a swarm is needed. Then stop.
2. Run `python3 -B ../../core/swarm.py solve --background --host agy -` from the user's repository folder, piping the user's problem text to stdin. Never paste the problem text into the command line.
   - If the user passed flags before the problem (`--team`, `--check`, `--no-check`, `--topic`, `--omnigent`), pass those flags before `-`.
3. Read the `topic=<name>` line from stdout.
4. Run `python3 -B ../../core/swarm.py status <name>`. If it says `waiting for your answer`, run `python3 -B ../../core/swarm.py show <name>`, show the user that text word for word, without a recommendation of your own, tell them to reply with `/swarm-bridge:answer`, and stop. Never choose for the user.
5. Run `python3 -B ../../core/swarm.py watch --window --if-enabled --host agy`. This only opens a window if the user enabled `watch_window`; otherwise it stays silent.
6. Tell the user, in one or two lines, who leads, builds and reviews (as `status` shows it), and that `/swarm-bridge:status` or `/swarm-bridge:watch` follows progress. Then stop. Do not approve, build, or apply anything on your own.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
