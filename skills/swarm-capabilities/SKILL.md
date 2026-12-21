---
name: swarm-capabilities
description: Show each installed agent's models, config, permissions and headless capabilities.
---

# /swarm-capabilities

Inspect what each installed agent (`claude`, `agy`, `pi`) can do on this machine before starting a solve.

1. Run `python3 -B ../../core/swarm.py capabilities` from the user's repository folder.
   - Only add `--live` if the user explicitly typed `--live` (live probing runs real agent turns and caches results in `swarm.json`).
   - Add `--json` only if the user asked for JSON output.
2. Show the output to the user. Do not modify any files or settings on your own.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
