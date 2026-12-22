---
name: discard
description: Drop a swarm run along with its worktree and branch.
disable-model-invocation: true
---

# /swarm-bridge:discard

Discard a swarm run.

1. Require an explicit topic name. If the user did not name one, ask which topic and stop.
2. Run `python3 -B ../../core/swarm.py discard <topic>` from the user's repository folder.
3. Show the output (including any kept patch path) and stop.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
