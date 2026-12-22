---
name: demo
description: See a full swarm run on a throwaway project without touching your files.
disable-model-invocation: true
---

# /swarm-bridge:demo

Run a safe demo in the background, open the live view, and stop.

1. Run `python3 -B ../../core/swarm.py demo --background --host agy` from the user's repository folder.
   - If the user passed `--team` or `--omnigent`, forward it.
2. Read the `topic=<name>` line from stdout.
3. Run `python3 -B ../../core/swarm.py status <name>`. If it says `waiting for your answer`, run `python3 -B ../../core/swarm.py show <name>`, show the user that text word for word, without a recommendation of your own, tell them to reply with `/swarm-bridge:answer`, and stop. Never choose for the user.
4. Run `python3 -B ../../core/swarm.py watch --window --host agy`. It opens the live view beside this session and returns at once. Do not wait for the agents: the view shows their progress and tells the user when they are needed.
5. Tell the user, in one or two lines, that the agents are on it, that the live view shows the plan when it is ready, and that `b` there builds it. Then stop. Do not approve or apply the demo on your own.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
