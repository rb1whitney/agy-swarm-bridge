---
name: diff
description: Show the finished diff of a swarm run.
---

# /swarm-bridge:diff

Show the diff for a finished swarm run without changing any files.

1. Run `python3 -B ../../core/swarm.py diff` from the user's repository folder.
   - If the user named a topic, pass it as the argument. Otherwise let `core/swarm.py` pick the single finished run or ask which one.
2. Show the full diff output to the user.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
