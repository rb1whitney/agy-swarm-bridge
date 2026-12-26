---
name: show
description: Show the current plan, questions, or finished result for a swarm solve.
---

# /swarm-bridge:show

Show the plan, pending questions, or result of a swarm run.

1. Run `python3 -B ../../core/swarm.py show --host agy` from the user's repository folder.
   - If the user named a topic, pass it after `--host agy`. Otherwise `core/swarm.py` auto-picks the sole run or lists numbered choices.
2. Show the output to the user and stop.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
