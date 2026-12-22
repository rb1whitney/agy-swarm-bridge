---
name: change
description: Say what to change in a swarm plan or a finished result.
disable-model-invocation: true
---

# /swarm-bridge:change

Send requested changes in the background, open the live view, and stop.

1. Identify the topic and the requested change text.
   - If the user did not say what to change, ask and stop.
   - If the user did not name a topic and more than one run fits, ask which topic and stop.
2. Run `python3 -B ../../core/swarm.py change <topic> --background --host agy -` from the user's repository folder, piping the user's change text to stdin. Never paste the change text into the command line.
3. Read the `topic=<name>` line from stdout.
4. Run `python3 -B ../../core/swarm.py watch --window --host agy`. It opens the live view beside this session and returns at once. Do not wait for the agents: the view shows their progress and tells the user when they are needed.
5. Tell the user, in one line, that the live view shows the new plan or result when it is ready. Then stop. Do not approve or apply anything on your own.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
