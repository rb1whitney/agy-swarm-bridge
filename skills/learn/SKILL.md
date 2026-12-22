---
name: learn
description: Keep the lesson a swarm retro suggested, so every agent follows it from now on.
disable-model-invocation: true
---

# /swarm-bridge:learn

1. Identify the topic. If the user named none, run `python3 -B ../../core/swarm.py retro --host agy` from the user's repository folder. If more than one lesson is suggested there, ask which and stop.
2. Run `python3 -B ../../core/swarm.py learn <topic>` from the user's repository folder.
   - If the user gave other words for the lesson, add `-` and pipe their words to stdin. Never paste them into the command line.
3. Show the output to the user.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
