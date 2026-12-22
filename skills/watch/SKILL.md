---
name: watch
description: Open the live swarm view beside this session, where the user follows runs and acts with one key.
---

# /swarm-bridge:watch

Open the live view of this repository's swarm runs in a new terminal window, or a tmux split when agy runs inside tmux. It updates by itself and shows a key for everything the user can do now: `b` build, `c` change, `d` diff, `a` apply, `x` drop, `tab` for the discussion. It never needs you.

1. Run `python3 -B ../../core/swarm.py watch --window --host agy` from the user's repository folder. It returns at once.
2. Tell the user the one line it printed, and stop. If it printed a command to run instead, give the user that command.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
