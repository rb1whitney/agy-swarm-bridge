---
name: swarm-doctor
description: Check that Python, agents, git repository, tests and board are ready for swarm runs.
---

# /swarm-doctor

Check the local setup for Swarm Bridge.

1. Run `python3 -B ../../core/swarm.py doctor --host agy` from the user's repository folder.
   - Only add `--live` if the user explicitly typed `--live` (live probing runs real agent turns and updates `swarm.json` cache).
2. Show the output to the user. Do not modify any files or configuration to fix warnings on your own.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
