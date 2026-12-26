---
name: board
description: Open the live interactive swarm board immediately (toggle tabs, switch threads, and steer with single keys).
---

# /swarm-bridge:board

Open the live interactive board immediately. Ask zero questions.

`../../core/swarm.py` is relative to this skill's folder. Always use its full path, running commands from the user's repository folder.

1. If the user passed `web` or `dashboard` (or `dashboard --stop`), run `python3 -B ../../core/swarm.py dashboard --background --open` (or `--stop`) and show the URL/output in one line.
2. Otherwise run `python3 -B ../../core/swarm.py watch --window --host agy` immediately. It opens the live keyboard-driven board beside this session and returns at once (`Tab` toggles Overview / Discussion / Diff, `1`–`9` switches threads, single keys act on the run, `q` closes it).
3. Reply in one line confirming the board is open and stop. Never ask follow-up questions here.
