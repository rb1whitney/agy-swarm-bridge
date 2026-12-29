---
name: board
description: Render the swarm board, thread details, diffs, reports, and inline replies directly in chat (zero external windows).
---

# /swarm-bridge:board

Render the swarm board purely inline in chat. Never open an external window or ask follow-up questions.

Supports: bare (top 10 items), `all`, `<#|topic>`, `<#|topic> diff`, `<#|topic> report` (one page of disputes, evidence, and gaps), and `<#|topic> say <msg>`.

`../../core/render.py` is relative to this skill's folder. Always use its full path, running commands from the user's repository folder.

1. Run `python3 -B ../../core/render.py --board-cmd /swarm-bridge:board --swarm-cmd /swarm-bridge:swarm --team-cmd /swarm-bridge:team board <user args if any>`.
2. Print the Markdown output verbatim and stop. Never open a separate terminal or browser, and never ask follow-up questions here.
