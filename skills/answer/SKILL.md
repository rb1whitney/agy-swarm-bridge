---
name: answer
description: Say who should work on a swarm solve, or answer what its agents asked.
disable-model-invocation: true
---

# /swarm-bridge:answer

1. Identify the topic and the user's answer.
   - If the user gave no answer, run `python3 -B ../../core/swarm.py show <topic>`, show the questions and stop. Never answer for the user.
2. Run `python3 -B ../../core/swarm.py answer <topic> --background --host agy -` from the user's repository folder, piping the user's answer to stdin. Never paste it into the command line.
   - If the output starts with `No swarm`, the user chose one agent: you. Skip the steps below and work on the request it prints, as if the user had just asked you for it.
3. Run `python3 -B ../../core/swarm.py watch --window --if-enabled --host agy`.
4. Tell the user, in one line, that agents are working and `/swarm-bridge:status` or `/swarm-bridge:watch` shows the plan when ready. Then stop. Do not approve anything on your own.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
