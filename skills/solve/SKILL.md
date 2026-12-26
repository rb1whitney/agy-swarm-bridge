---
name: solve
description: Have Antigravity, Claude Code, pi and Codex discuss a problem and bring you a plan.
disable-model-invocation: true
---

# /swarm-bridge:solve

Start a solve in the background. A saved regular team starts immediately; otherwise let the user pick with one click.

1. If the user gave no problem text, ask what they want to solve in one plain sentence and stop.
2. Run `python3 -B ../../core/swarm.py solve --background --host agy -` from the user's repository folder, piping the user's problem text to stdin. Never paste the problem text into the command line.
   - If the user passed flags before the problem (`--team`, `--check`, `--no-check`, `--topic`, `--omnigent`), pass those flags before `-`.
3. Read the `topic=<name>` line from stdout.
4. Run `python3 -B ../../core/swarm.py status <name> --json`.
   - If `phase` is `"asking"` and `choosing` is non-empty, present the `choosing` options to the user with `ask_question` (1-click choice; never dump raw model catalogs or force typing a topic slug). Once the user picks, pipe their exact choice to `python3 -B ../../core/swarm.py answer <name> --background --host agy -`. If the output starts with `No swarm`, handle the request directly as a single agent and stop.
   - If `phase` is `"asking"` with non-team questions, show the questions cleanly and ask the user to reply (no slug required when only one run is waiting).
5. Run `python3 -B ../../core/swarm.py watch --window --if-enabled --host agy`. This only opens a window if `watch_window` is enabled.
6. Tell the user, in one line, who leads, builds and reviews, and that `/swarm-bridge:show` displays the plan when ready. Then stop. Do not approve, build, or apply anything on your own.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
