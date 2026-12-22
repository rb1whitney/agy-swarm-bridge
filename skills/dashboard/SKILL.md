---
name: dashboard
description: Open a web page with every swarm solve and board topic in this repository, on this machine only.
disable-model-invocation: true
---

# /swarm-bridge:dashboard

Open the swarm dashboard in the user's browser. It shows the same solves, plans, diffs and discussions as `/swarm-bridge:status` and `/swarm-bridge:board`, with buttons for what can be done now.

1. Run `python3 -B ../../core/swarm.py dashboard --background --open` from the user's repository folder.
   - If the user asked to stop it, run `python3 -B ../../core/swarm.py dashboard --stop` instead.
2. Tell the user it is open in their browser, or that it stopped.
   - The printed address carries the page's key. Give it only to the user, and never post it on the board or in a file.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
