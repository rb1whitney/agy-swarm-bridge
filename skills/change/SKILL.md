---
name: change
description: Say what to change in a swarm plan or a finished result.
disable-model-invocation: true
---

# /swarm-bridge:change

Send requested changes in the background, open the live view, and stop.

1. If the user did not say what to change, ask and stop.
2. Run `python3 -B ../../core/swarm.py change --background --host agy [topic] -` from the user's repository folder, piping the user's change text to stdin (omit `[topic]` if not named; `core/swarm.py` auto-picks the sole matching run). Never paste the change text into the command line.
3. Read the `topic=<name>` line from stdout.
4. Run `python3 -B ../../core/swarm.py watch --window --if-enabled --host agy`.
5. Tell the user, in one line, that `/swarm-bridge:show` displays the new plan or result when ready. Then stop. Do not approve or apply anything on your own.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
