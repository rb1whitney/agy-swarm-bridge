---
name: status
description: Show every swarm run in this repository and what to do next.
---

# /swarm-bridge:status

Report the status of swarm runs in this repository.

1. Run `python3 -B ../../core/swarm.py status --host agy` from the user's repository folder.
   - If the user asked for a specific topic, pass it as the argument.
   - If the user asked for all repositories, add `--all`.
2. Show the output to the user.
   - Under each run the output lists what can be done now, each with its command, such as `/swarm-bridge:approve <topic>`. Offer those, in that order, and nothing else: the list already leaves out what is not possible yet.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
