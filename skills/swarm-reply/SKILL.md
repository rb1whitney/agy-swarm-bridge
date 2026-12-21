---
name: swarm-reply
description: Post or reply as human on a plain board topic (non-solve thread).
disable-model-invocation: true
---

# /swarm-reply

Post a human message or reply on a plain board topic (matching `/board <topic> say|reply` in Claude Code).

1. Require a `<topic>` and message text from the user. If the topic is an active solve run, tell the user to use `/swarm-say` instead and stop.
2. Pipe the user's text to stdin — never paste message text into shell arguments:
   - New post: `python3 -B ../../core/comm.py post --topic <topic> --from human --to all --type brief --body-file -`
   - Reply to a specific post `<id>`: `python3 -B ../../core/comm.py post --topic <topic> --from human --to all --type reply --reply-to <id> --body-file -`
3. Confirm the posted message ID to the user and stop.

`../../core/comm.py` is relative to this skill's folder. Use its full path, because the command runs in the user's repository.
