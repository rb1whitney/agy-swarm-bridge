---
name: doctor
description: Check that Python, agents, git repository, tests and board are ready for swarm runs.
---

# /swarm-bridge:doctor

Check the local setup for Swarm Bridge.

1. Run `python3 -B ../../core/swarm.py doctor --host agy` from the user's repository folder.
   - Add `--live` only if the user asked to try the agents for real: it costs one tiny turn per agent of the team.
2. Show the output to the user. Do not modify any files or configuration to fix warnings on your own.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
