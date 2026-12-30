---
name: board
description: Render the swarm board, thread details, diffs, and reports directly in chat (read-only, zero external windows).
---

# /swarm-bridge:board

Render the swarm board purely inline in chat. This skill is strictly read-only; never post to the board, open an external window, or ask follow-up questions here.

Supports only: bare (top 10 items), `all`, `<#|topic>`, `<#|topic> diff`, and `<#|topic> report` (one page of disputes, evidence, and gaps). Posting a reply is user-only via `/swarm-bridge:swarm`.

`../../core/render.py` is relative to this skill's folder. Always use its full path, running commands from the user's repository folder.

1. Validate and quote any user arguments before running: allow only a positive integer, a topic name (`[a-z0-9][a-z0-9_-]*`), `all`, `diff`, or `report`. Refuse any other argument (including `say` or `reply`).
2. Run `python3 -B ../../core/render.py --read-only --board-cmd /swarm-bridge:board --swarm-cmd /swarm-bridge:swarm --team-cmd /swarm-bridge:team board <validated quoted args if any>`.
3. Print the Markdown output verbatim and stop. Never open a separate terminal or browser, and never ask follow-up questions here.
