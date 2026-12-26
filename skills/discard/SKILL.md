---
name: discard
description: Drop a swarm run along with its worktree and branch.
disable-model-invocation: true
---

# /swarm-bridge:discard

Discard a swarm run.

1. Run `python3 -B ../../core/swarm.py discard` from the user's repository folder (pass `<topic>` if the user named one; otherwise `core/swarm.py` auto-picks the sole open run or lists numbered choices).
2. Show the output (including any kept patch path) and stop.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
