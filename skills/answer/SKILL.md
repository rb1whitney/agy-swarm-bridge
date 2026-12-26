---
name: answer
description: Say who should work on a swarm solve, or answer what its agents asked.
disable-model-invocation: true
---

# /swarm-bridge:answer

1. If the user gave no answer text, run `python3 -B ../../core/swarm.py show --host agy` (passing the topic if named), show the questions, and stop. Never answer for the user.
2. Run `python3 -B ../../core/swarm.py answer --background --host agy [topic] -` from the user's repository folder, piping the user's answer to stdin. Omit `[topic]` when the user did not name one (`core/swarm.py` auto-picks the sole waiting run). Never paste the answer into the command line.
   - If the output starts with `No swarm`, the user chose one agent: you. Skip the steps below and work on the request it prints, as if the user had just asked you for it.
3. Run `python3 -B ../../core/swarm.py watch --window --if-enabled --host agy`.
4. Tell the user, in one line, that agents are working and `/swarm-bridge:show` displays the plan when ready. Then stop. Do not approve anything on your own.

`../../core/swarm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
