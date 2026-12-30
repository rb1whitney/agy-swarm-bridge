---
name: team
description: Compose and configure swarm teams inline with natural-language inference, presets, retro lessons, and diagnostics.
disable-model-invocation: true
---

# /swarm-bridge:team

Pure-inline team composition and learning hub. Always preserve existing presets and settings when modifying one setting. Learning (`learn`) and dismissing (`dismiss`) retro lessons are the user's decision only — never run them without an explicit user command or `ask_question` click. Never paste user lesson text on the command line — always pipe replacement words to `learn <topic> -` via stdin.

`../../core/swarm.py` and `../../core/render.py` are relative to this skill's folder. Always use their full paths, running commands from the user's repository folder.

## Fast Path (if direct subcommand given)

- If the user passed a direct subcommand (`list`, `save <name> <spec>`, `use <name>`, `delete <name>`, `auto`, or an explicit comma-separated spec like `agy,claude:sonnet,agy`), run `python3 -B ../../core/swarm.py team --host agy <args>` and show the output inline.
- If the user passed `retro`, `learn <topic>` (or `learn <topic> -` with custom lesson words piped via stdin), `dismiss <topic>`, `capabilities`, `doctor`, or `stats`, run that matching `core/swarm.py` subcommand and show the output inline.

## Interactive Compose Flow (bare `/swarm-bridge:team`, `compose`, or natural-language description)

1. Run `python3 -B ../../core/render.py --team-cmd /swarm-bridge:team team` and `python3 -B ../../core/swarm.py capabilities` (plus `retro --host agy` if helpful).
2. Show the concise inline summary of the current saved team, saved presets, and available installed agents/models.
3. If the user already described what they want in plain English (e.g. "opus lead, fast builder, agy reviewer" or "just solo agy"), skip straight to step 4. Otherwise present inline options via `ask_question`:
   - Saved presets (if any)
   - `Pair: agy leads & reviews, claude:sonnet builds (agy,claude:sonnet,agy)`
   - `Solo: agy only (agy,agy,agy)`
   - `Clear regular team (ask on every run)`
   - `Manage presets or retro lessons`
   - Remind the user they can pick **Other** to describe any custom team in plain English (roles, speed, models, or agents).
4. **Infer & save**: When the user describes a team in natural language:
   - Map their intent to a valid `lead,builder,reviewer` spec using only installed agents/models from `capabilities`.
   - State the inferred spec in one line (e.g. `Inferred team: claude:opus (lead) -> claude:haiku (build) -> agy (review)`).
   - Save via `python3 -B ../../core/swarm.py team --host agy <inferred_spec>`, preserving all existing presets.
5. If the user chose `Manage presets or retro lessons`, offer a single follow-up `ask_question` for `Save preset`, `Delete preset`, `Keep suggested retro lesson`, `Edit suggested retro lesson`, `Dismiss suggested retro lesson`, or `Run setup diagnostics (doctor)`.
