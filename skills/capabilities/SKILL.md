---
name: capabilities
description: List the models each installed agent (Claude Code, pi, Antigravity, Codex) offers, to pick a team or a model.
---

# /swarm-bridge:capabilities

1. Run `python3 -B ../../core/swarm.py capabilities` from the user's repository folder.
   - To show one agent only, add `claude`, `pi`, `agy` or `codex`.
   - Add `--json` when you need the list for your own work instead of showing it.
2. Show the output to the user. Each line can be used as it is in `/swarm-bridge:team` and `/swarm-bridge:solve --team`.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
