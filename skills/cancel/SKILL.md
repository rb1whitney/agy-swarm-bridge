---
name: cancel
description: Stop agents that are currently working on a swarm run.
disable-model-invocation: true
---

# /swarm-bridge:cancel

Cancel a running solve.

1. Run `python3 -B ../../core/swarm.py cancel` from the user's repository folder.
   - If the user named a topic, pass it as the argument. Otherwise let `core/swarm.py` pick the single running solve or ask which one.
2. Show the output and stop.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
