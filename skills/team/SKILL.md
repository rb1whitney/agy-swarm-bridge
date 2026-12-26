---
name: team
description: Interactively configure swarm teams, named presets, retro lessons, model capabilities, and setup diagnostics.
disable-model-invocation: true
---

# /swarm-bridge:team

Interactive configuration and learning hub for swarm teams, presets, retro lessons, and diagnostics. Always preserve existing presets and settings when modifying one setting.

`../../core/swarm.py` is relative to this skill's folder. Always use its full path, running commands from the user's repository folder.

## Fast Path (if arguments given)

- If the user passed direct arguments (e.g. `agy,claude:sonnet,agy`, `list`, `save <name> <spec>`, `use <name>`, `delete <name>`, `auto`, `window on|off`), run `python3 -B ../../core/swarm.py team --host agy <args>` and show the output.
- If the user passed `retro`, `capabilities`, `doctor`, or `stats`, run that matching `core/swarm.py` subcommand and show the output.

## Interactive Drill-Down Flow (bare `/swarm-bridge:team`)

1. Run `python3 -B ../../core/swarm.py team list` and `python3 -B ../../core/swarm.py retro --host agy`.
2. Show a concise 2–3 line summary of the current regular team, saved presets, `watch_window` state, and any pending retro lessons.
3. Present **Level 1** via `ask_question`:
   - `Switch regular team` -> **Level 2** (`ask_question`): saved presets, `agy,claude:sonnet,agy`, `agy,agy,agy`, `Clear regular team (ask every run)`, or custom/natural-language team in **Other**. Apply via `team <spec>` (or `team auto`), preserving all presets.
   - `Manage presets` -> **Level 2** (`ask_question`): `Save new preset` (ask for short name + team spec -> `team save <name> <spec>`), `Delete a preset` (pick from existing presets -> `team delete <name>`), `List presets`.
   - `Retro lessons` -> show kept lessons and any suggested lessons from recent runs; offer **Level 2** (`ask_question`): `Keep suggested lesson` (`learn <topic>`), `Add custom lesson` (ask for lesson text -> `learn <topic> <text>`), or `Back`.
   - `Diagnostics & models` -> **Level 2** (`ask_question`): `List available models (capabilities)`, `Check setup (doctor)`, `Live agent test (doctor --live)`, `Agent track record (stats)`, `Toggle auto-open watch window (window on|off)`.
4. Preserve all untouched settings in `~/.config/agent-comm/swarm.json`.
