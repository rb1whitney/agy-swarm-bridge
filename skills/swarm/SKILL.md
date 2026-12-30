---
name: swarm
description: Engage and steer a multi-agent swarm (single agent vs team, plan approval, build, diff, apply) interactively with one-click choices.
disable-model-invocation: true
---

# /swarm-bridge:swarm

Engage or steer a swarm run interactively. The user never has to type follow-up slash commands or copy topic slugs.

`../../core/swarm.py` and `../../core/render.py` are relative to this skill's folder. Always use their full paths, running commands from the user's repository folder.

## Guardrails

- Never run `approve`, `apply`, `discard`, `change`, `solve`, `learn`, `dismiss`, or `say` without an explicit `ask_question` click or direct user reply in the current turn. Learning, dismissing lessons, and posting on the board are the user's decision only.
- Never paste user problem/change/answer/lesson/reply text on the command line — always pipe via stdin (`-`).
- Never tell the user to commit a folder just to make a solve start: it may be their home folder, with secrets in it.
- Never overwrite the user's saved regular team when they specify a one-off team for a run.

## Flow A — User gave a problem statement

1. Check the project before anything else. It is the folder after a leading `--in <folder>` if the user gave one, otherwise the current folder:
   - Run `git -C <folder> rev-parse --show-toplevel` and `git -C <folder> rev-parse --verify HEAD`. Quote the folder.
   - If either fails, agents cannot work there. Keep the problem text, say why in one line, and use `ask_question` to ask which project to use, offering repositories the user named. Check the answer the same way, then go on with the kept problem; never make the user type it again.
   - Run every later command of this run from that project.
   - If the user gave `--repo <folder>` or wants changes in several repositories, check each one and pass `--repo <folder>` for every one of them to `solve`, including the current project: with `--repo`, only the named ones are used.
2. Check saved team (`python3 -B ../../core/swarm.py team list`).
3. Follow the uniform team-gate rule (forward any leading `--check <cmd>`, `--no-check`, or `--sign-proof` flag from the user to `swarm.py solve` instead of piping it as problem text; pass the `--check` command as one single-quoted argument, with every `'` in it written as `'\''`):
   - **If a regular team is saved**: start immediately with that saved team (`python3 -B ../../core/swarm.py solve --background --host agy -`, piping only the problem text to stdin; add `--sign-proof` if the user asks for HMAC-signed proof ledgers, which requires `board.key`) and name the team in one line.
   - **If no regular team is saved**: offer a 1-click choice via `ask_question`:
     - `(Recommended) Single agent — handle directly here (no swarm)`
     - `Team: agy leads & reviews, claude builds (agy,claude:sonnet,agy)`
     - `Team: agy only (agy,agy,agy)` (plus any saved presets; **Other** accepts a custom/natural-language team without overwriting saved config).
4. If `dirty_base` is true in `status <name> --json`, surface a clear note that uncommitted checkout changes are not part of the run.
5. Launch `python3 -B ../../core/swarm.py wait <name>` as a background task so you wake automatically when the plan or questions are ready. Tell the user in one line who is working and that you will surface the plan as soon as it lands.

## Flow B — Bare `/swarm-bridge:swarm` (or waking from `wait`)

1. Run `python3 -B ../../core/swarm.py status --json`.
2. If no active/unfinished runs exist, use `ask_question`: `Start a new solve` (ask for problem text), `Try a safe demo` (run `demo --background --host agy`, then immediately continue to the `asking` step for the returned topic so the user picks the team), or `Post to a board topic` (ask for topic and message, then pipe the message via stdin to `python3 -B ../../core/render.py --board-cmd /swarm-bridge:board --swarm-cmd /swarm-bridge:swarm --team-cmd /swarm-bridge:team board <topic> say -`, which posts as `human`).
3. If multiple unfinished runs exist, let the user pick one deterministically with `ask_question` (showing `<title> [<label>]`).
4. Inspect the selected run and present the exact deterministic next-step menu via `ask_question`:
   - **`asking`**: Show the questions cleanly, ask for the user's answer, pipe it to `answer <topic> --background --host agy -`, then background `wait <topic>`.
   - **`planned`**: Run `show <topic>` to display the plan, then `ask_question`:
     - `Build it` -> `approve --background --host agy <topic>` + background `wait <topic>`
     - `Build in parallel` (only when `split` is non-empty) -> `approve --parallel --background --host agy <topic>` + background `wait <topic>`
     - `Change plan` -> ask what to change, pipe to `change <topic> --background --host agy -` + background `wait <topic>`
     - `Drop it` -> confirm with `ask_question` (`Confirm drop of "<title>"` / `Cancel`) before running `discard <topic>`
   - **`done`**: Run `show <topic>` to display the summary, then `ask_question`:
     - `Apply to checkout` -> `apply <topic>` (show undo command; never commit or push). If `apply` stops because links lead out of the repository or files changed after review, show the exact message and run `apply --anyway <topic>` only after its own explicit `ask_question` click.
     - `See diff` -> run `diff <topic>`, display it, then re-present the `done` menu
     - `See report` -> run `report <topic>` (prints one page of quotes, disputes, ledger evidence, and gaps, and saves `<topic>.report.md`), display it, then re-present the `done` menu
     - `See proof` -> run `proof <topic>` (verifies hash-chained ledger and prints causal proof table + `Root: <sha256>`; pass `--require-sig` / `--expect-root <sha256>` when requested), then re-present the `done` menu
     - `Change result` -> ask what to change, pipe to `change <topic> --background --host agy -` + background `wait <topic>`
     - `Drop it` -> confirm with `ask_question` (`Confirm drop of "<title>"` / `Cancel`) before running `discard <topic>`
     - **Suggested lesson (when `actions` includes `learn`, including after `apply`)**: Show what went wrong and the suggested lesson from `show <topic>` / `learn.note`, then ask via `ask_question`:
       - `Keep` -> `learn <topic>`
       - `Edit` -> ask for replacement words, then pipe them to `learn <topic> -` via stdin
       - `Dismiss` -> `dismiss <topic>`
   - **`discussing` / `revising` / `building` (running)**: Show current step, then `ask_question`: `Wait for completion` | `Send remark` (pipe to `say <topic> -` for a run, or `python3 -B ../../core/render.py --board-cmd /swarm-bridge:board --swarm-cmd /swarm-bridge:swarm --team-cmd /swarm-bridge:team board <topic> say -` for a plain topic; posts as `human`) | `Cancel run` (`cancel <topic>`).
   - **`failed` / `cancelled`**: Show why it stopped, then `ask_question`: `Build again` (if `plan_id` exists) | `Drop it` (confirm with `ask_question` before running `discard <topic>`).
