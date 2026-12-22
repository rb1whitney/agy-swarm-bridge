---
name: answer
description: Answer what the swarm agents asked before they plan.
disable-model-invocation: true
---

# /swarm-bridge:answer

1. Identify the topic and the user's answer.
   - If the user gave no answer, run `python3 -B ../../core/swarm.py show <topic>`, show the questions and stop. Never answer for the user.
2. Run `python3 -B ../../core/swarm.py answer <topic> --background --host agy -` from the user's repository folder, piping the user's answer to stdin. Never paste it into the command line.
3. Run `python3 -B ../../core/swarm.py watch --window`. It opens the live view beside this session and returns at once.
4. Tell the user, in one line, that the live view shows the plan when it is ready. Then stop. Do not approve anything on your own.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
