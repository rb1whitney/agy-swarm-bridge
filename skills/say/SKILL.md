---
name: say
description: Add a remark while swarm agents work; they read it on their next turn.
disable-model-invocation: true
---

# /swarm-bridge:say

Post a short remark to a topic on the swarm board.

1. If the user gave no remark text, ask and stop.
2. Run `python3 -B ../../core/swarm.py say [topic] -` from the user's repository folder, piping the user's remark to stdin (omit `[topic]` if not named; `core/swarm.py` auto-picks the sole active run). Never paste the remark text into the command line.
3. Show the posted message ID and tell the user the agents will read it on their next turn.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
