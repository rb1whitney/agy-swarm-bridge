---
name: stats
description: Show how each agent (Claude Code, pi, Antigravity, Codex) has done in solves so far, with turns, time, failures and reviews.
---

# /swarm-bridge:stats

1. Run `python3 -B ../../core/swarm.py stats` from the user's repository folder.
   - Add `--here` for this repository only, or `--demos` to count demo runs too.
   - Add `--json` when you need every turn for your own work instead of showing it.
2. Show the output to the user as it is. If it says there are too few runs, do not rank the agents.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
