---
name: team
description: Show or set which agents lead, build and review.
disable-model-invocation: true
---

# /swarm-bridge:team

Show or update the saved swarm team, named presets, or `watch_window` preference.

1. Run `python3 -B ../../core/swarm.py team --host agy` from the user's repository folder.
   - Forward any arguments the user provided (for example `agy,claude:sonnet,agy`, `auto`, `list`, `save <name> <spec>`, `use <name>`, `delete <name>`, `window on`, `window off`).
2. Show the output to the user.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
