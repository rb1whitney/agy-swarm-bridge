---
name: approve
description: Build an approved swarm plan in a separate worktree and review the result.
disable-model-invocation: true
---

# /swarm-bridge:approve

Build the approved plan in the background, open the live view, and stop.

1. Run `python3 -B ../../core/swarm.py approve --background --host agy` from the user's repository folder.
   - If the user passed `--parallel`, forward `--parallel`.
   - If the user named a topic, add it after `--host agy`. Otherwise let `core/swarm.py` pick the single waiting plan or ask which one.
2. Read the `topic=<name>` line from stdout.
3. Run `python3 -B ../../core/swarm.py watch --window --if-enabled --host agy`.
4. Tell the user, in one line, that the build is running and `/swarm-bridge:status` or `/swarm-bridge:watch` shows the result when ready. Then stop. Do not apply or discard anything on your own.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
