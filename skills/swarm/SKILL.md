---
name: swarm
description: Engage and steer a multi-agent swarm (single agent vs team, plan approval, build, diff, apply) interactively with one-click choices.
disable-model-invocation: true
---

# /swarm-bridge:swarm

Engage or steer a swarm run interactively. The user never has to type follow-up slash commands or copy topic slugs.

`../../core/swarm.py` is relative to this skill's folder. Always use its full path, running commands from the user's repository folder.

## Guardrails

- Never run `approve`, `apply`, `discard`, `change`, or `solve` without an explicit `ask_question` click or direct user reply in the current turn.
- Never paste user problem/change/answer text on the command line — always pipe via stdin (`-`).
- Never overwrite the user's saved regular team when they specify a one-off team for a run.

## Flow A — User gave a problem statement

1. Check saved team (`python3 -B ../../core/swarm.py team list`).
2. Always offer a 1-click choice via `ask_question`:
   - `(Recommended) Single agent — handle directly here (no swarm)`
   - If a regular team is saved: `Team: <saved team description>`
   - If no regular team is saved: `Team: agy leads & reviews, claude builds (agy,claude:sonnet,agy)` and `Team: agy only (agy,agy,agy)` (plus any saved presets).
   - Note that the user can type a custom or natural-language team (e.g., `"agy leads, claude builds"`) in **Other**.
3. Act on the user's selection:
   - **Single agent**: Work on the request directly in this session; create no worktree or swarm run.
   - **Team (saved, preset, or natural-language override)**: Resolve natural language into `<lead,builder[,reviewer]>` (default lead `agy`), then run `python3 -B ../../core/swarm.py solve --background --host agy --team <spec> -` piping the problem text to stdin. Read `topic=<name>`.
4. Launch `python3 -B ../../core/swarm.py wait <name>` as a background task so you wake automatically when the plan or questions are ready. Tell the user in one line who is working and that you will surface the plan as soon as it lands.

## Flow B — Bare `/swarm-bridge:swarm` (or waking from `wait`)

1. Run `python3 -B ../../core/swarm.py status --json`.
2. If no active/unfinished runs exist, use `ask_question`: `Start a new solve` (ask for problem text) or `Try a safe demo` (run `demo --background --host agy`).
3. If multiple unfinished runs exist, let the user pick one deterministically with `ask_question` (showing `<title> [<label>]`).
4. Inspect the selected run and present the exact deterministic next-step menu via `ask_question`:
   - **`asking`**: Show the questions cleanly, ask for the user's answer, pipe it to `answer <topic> --background --host agy -`, then background `wait <topic>`.
   - **`planned`**: Run `show <topic>` to display the plan, then `ask_question`:
     - `Build it` -> `approve --background --host agy <topic>` + background `wait <topic>`
     - `Build in parallel` (only when `split` is non-empty) -> `approve --parallel --background --host agy <topic>` + background `wait <topic>`
     - `Change plan` -> ask what to change, pipe to `change <topic> --background --host agy -` + background `wait <topic>`
     - `Drop it` -> `discard <topic>`
   - **`done`**: Run `show <topic>` to display the summary, then `ask_question`:
     - `Apply to checkout` -> `apply <topic>` (show undo command; never commit or push)
     - `See diff` -> run `diff <topic>`, display it, then re-present the `done` menu
     - `Change result` -> ask what to change, pipe to `change <topic> --background --host agy -` + background `wait <topic>`
     - `Drop it` -> `discard <topic>`
   - **`discussing` / `revising` / `building` (running)**: Show current step, then `ask_question`: `Wait for completion` | `Send remark` (pipe to `say <topic> -`) | `Cancel run` (`cancel <topic>`).
   - **`failed` / `cancelled`**: Show why it stopped, then `ask_question`: `Build again` (if `plan_id` exists) | `Drop it`.
