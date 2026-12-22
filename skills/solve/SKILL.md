---
name: solve
description: Have Antigravity, Claude Code, pi and Codex discuss a problem and bring you a plan.
disable-model-invocation: true
---

# /swarm-bridge:solve

Start a solve in the background, open the live view, and stop.

1. Run `python3 -B ../../core/swarm.py solve --background --host agy -` from the user's repository folder, piping the user's problem text to stdin. Never paste the problem text into the command line.
   - If the user passed flags before the problem (`--team`, `--check`, `--no-check`, `--topic`, `--omnigent`), pass those flags before `-`.
   - If the user gave no problem text, ask what to solve and stop.
2. Read the `topic=<name>` line from stdout.
3. Run `python3 -B ../../core/swarm.py status <name>`. If it says `waiting for your answer`, run `python3 -B ../../core/swarm.py show <name>`, show the user that text word for word, without a recommendation of your own, tell them to reply with `/swarm-bridge:answer`, and stop. Never choose for the user.
4. Run `python3 -B ../../core/swarm.py watch --window --host agy`. It opens the live view beside this session and returns at once. Do not wait for the agents: the view shows their progress and tells the user when they are needed.
5. Tell the user, in one or two lines, who leads, builds and reviews (as `status` shows it), that the live view shows the plan when it is ready, and that `b` there builds it. Then stop. Do not approve, build, or apply anything on your own.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
