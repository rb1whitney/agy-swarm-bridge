---
name: team
description: Show or set which agents lead, build and review.
disable-model-invocation: true
---

# /swarm-bridge:team

Show or update the default swarm team.

1. Run `python3 -B ../../core/swarm.py team --host agy` from the user's repository folder.
   - If the user provided a team string (for example `claude,pi,agy` or `auto`), pass it as the argument.
2. Show the output to the user.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
