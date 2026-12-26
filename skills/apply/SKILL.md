---
name: apply
description: Put a finished swarm result into your checkout, uncommitted.
disable-model-invocation: true
---

# /swarm-bridge:apply

Apply a finished run's diff to the user's checkout without committing.

1. Run `python3 -B ../../core/swarm.py apply` from the user's repository folder.
   - Forward `--anyway` if the user passed it.
   - If the user named a topic, pass it as the argument. Otherwise let `core/swarm.py` pick the single finished run or list choices.
2. Show the command output (including the undo command) and stop. Never run `git commit` or `git push`.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
