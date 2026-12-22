"""Tests for hooks/inbox.py: fail-open, topic discovery, opt-outs, Stop semantics, and hooks.json."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
HOOK = REPO_ROOT / "hooks" / "inbox.py"
COMM_PY = REPO_ROOT / "core" / "comm.py"
HOOKS_JSON = REPO_ROOT / "hooks.json"


def run_comm(root: Path, *args: str, stdin: str | None = None) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "AGENT_COMM_ROOT": str(root)}
    r = subprocess.run(
        [sys.executable, "-B", str(COMM_PY), *args],
        input=stdin,
        capture_output=True,
        text=True,
        env=env,
        timeout=30,
    )
    if r.returncode != 0:
        raise AssertionError(f"comm.py {' '.join(args)} failed ({r.returncode}): {r.stderr}")
    return r


class InboxHookTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="swarm-inbox-test-"))
        self.root = self.tmp / "board"
        self.root.mkdir()
        self.state = self.tmp / "state"
        self.state.mkdir()
        self.art = self.tmp / "art"
        self.art.mkdir()

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def post(self, topic: str = "t1", frm: str = "claude", to: str = "agy", body: str = "hello") -> None:
        run_comm(
            self.root,
            "post",
            "--topic",
            topic,
            "--from",
            frm,
            "--to",
            to,
            "--type",
            "brief",
            "--body",
            "-",
            stdin=body,
        )

    def call_hook(
        self,
        event: str,
        *,
        stdin: str | None = None,
        cwd: Path | None = None,
        hook_cwd: Path | None = None,
        drop_topic: bool = False,
        **extra_env: str,
    ) -> subprocess.CompletedProcess[str]:
        env = {k: v for k, v in os.environ.items() if k not in ("SWARM_TURN", "AGENT_COMM_HOOKS")}
        if drop_topic:
            env.pop("AGENT_COMM_TOPIC", None)
        env["AGENT_COMM_ROOT"] = str(self.root)
        env["AGENT_COMM_STATE"] = str(self.state)
        env.update(extra_env)
        payload = (
            stdin
            if stdin is not None
            else json.dumps({"cwd": str(cwd or self.root), "artifactDirectoryPath": str(self.art)})
        )
        return subprocess.run(
            [sys.executable, "-B", str(HOOK), event],
            input=payload,
            capture_output=True,
            text=True,
            env=env,
            cwd=hook_cwd,
            timeout=30,
        )

    def test_board_error_never_breaks_session(self) -> None:
        (self.root / "elsewhere").mkdir()
        (self.root / "t9").symlink_to(self.root / "elsewhere")
        for event, want in (("session-start", {}), ("pre-invocation", {}), ("stop", {"decision": "allow"})):
            with self.subTest(event=event):
                r = self.call_hook(event, AGENT_COMM_TOPIC="t9")
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(json.loads(r.stdout), want)
                self.assertIn("board read failed for t9", r.stderr)
                self.assertNotIn("Traceback", r.stderr)

    def test_invalid_stdin_and_event_still_exit_zero(self) -> None:
        r_bad_json = self.call_hook("pre-invocation", stdin="{not json")
        self.assertEqual(r_bad_json.returncode, 0, r_bad_json.stderr)
        self.assertEqual(json.loads(r_bad_json.stdout), {})

        r_bad_event = self.call_hook("unknown-event")
        self.assertEqual(r_bad_event.returncode, 0, r_bad_event.stderr)
        self.assertEqual(json.loads(r_bad_event.stdout), {})

    def fake_dashboard(self) -> None:
        """A dashboard info file as `swarm.py dashboard` leaves it, owned by a live process (this one)."""
        code = (
            "import json,os,sys; sys.path.insert(0, sys.argv[1]); import dashboard, env;"
            "p = dashboard.info_path(env.board_root(sys.argv[2]));"
            "p.write_text(json.dumps({'pid': os.getppid(), 'url': 'http://127.0.0.1:7420/#token=KEY-SHOULD-NOT-LEAK'}))"
        )
        env = {**os.environ, "AGENT_COMM_ROOT": str(self.root), "AGENT_COMM_STATE": str(self.state)}
        subprocess.run([sys.executable, "-B", "-c", code, str(REPO_ROOT / "core"), str(self.root)], env=env, check=True)

    def test_dashboard_is_named_without_its_key(self) -> None:
        self.fake_dashboard()
        r = self.call_hook("session-start", AGENT_COMM_TOPIC="t1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("http://127.0.0.1:7420/", r.stdout)
        self.assertNotIn("KEY-SHOULD-NOT-LEAK", r.stdout)
        self.post(to="agy")
        r = self.call_hook("pre-invocation", AGENT_COMM_TOPIC="t1")
        message = json.loads(r.stdout)["injectSteps"][0]["systemMessage"]["systemMessage"]
        self.assertIn("http://127.0.0.1:7420/", message)
        self.assertNotIn("KEY-SHOULD-NOT-LEAK", message)

    def test_plans_go_to_the_topic_docs_folder(self) -> None:
        self.post(to="agy")
        r = self.call_hook("pre-invocation", AGENT_COMM_TOPIC="t1")
        message = json.loads(r.stdout)["injectSteps"][0]["systemMessage"]["systemMessage"]
        self.assertIn(str(self.root / "t1" / "docs"), message)
        self.assertNotIn("dashboard", message)  # none is running

    def fake_run(self, phase: str = "planned") -> None:
        """A run's state file as swarm.py keeps it, on this test's board."""
        now = time.time()
        state = {"topic": "t9", "title": "fix the discount", "phase": phase, "step": "waiting for you",
                 "started": now - 60, "updated": now - 30, "root": str(self.root), "plan_id": "004", "plan": "p",
                 "team": [{"name": "claude-lead", "model": "haiku", "role": "lead"}], "objections": {}}
        folder = self.state / "swarm" / "solve"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "t9.json").write_text(json.dumps(state))

    def cards(self, r: subprocess.CompletedProcess[str]) -> list[str]:
        steps = json.loads(r.stdout).get("injectSteps", [])
        return [s["systemMessage"]["metadata"]["user_markdown"] for s in steps
                if s["systemMessage"].get("metadata", {}).get("user_markdown")]

    def test_a_run_that_needs_the_user_shows_a_card_once(self) -> None:
        self.fake_run()
        first = self.call_hook("pre-invocation", AGENT_COMM_TOPIC="t1", stdin=json.dumps(
            {"cwd": str(self.root), "artifactDirectoryPath": str(self.art), "invocationNum": 0}))
        self.assertEqual(first.returncode, 0, first.stderr)
        card = self.cards(first)
        self.assertEqual(len(card), 1)
        self.assertIn("**Swarm: plan ready**: fix the discount", card[0])
        self.assertIn("`b` build it", card[0])
        model_text = [s["systemMessage"]["systemMessage"] for s in json.loads(first.stdout)["injectSteps"]]
        self.assertEqual(model_text, [""])  # the model is told nothing
        again = self.call_hook("pre-invocation", AGENT_COMM_TOPIC="t1", stdin=json.dumps(
            {"cwd": str(self.root), "artifactDirectoryPath": str(self.art), "invocationNum": 0}))
        self.assertEqual(self.cards(again) if again.stdout.strip() != "{}" else [], [])

    def test_questions_for_the_user_show_a_card(self) -> None:
        self.fake_run("asking")
        path = self.state / "swarm" / "solve" / "t9.json"
        path.write_text(json.dumps({**json.loads(path.read_text()), "questions": ["Keep the old name?"],
                                    "repo": str(self.root), "worktree": str(self.root)}))
        shown = self.call_hook("pre-invocation", AGENT_COMM_TOPIC="t1", stdin=json.dumps(
            {"cwd": str(self.root), "artifactDirectoryPath": str(self.art), "invocationNum": 0}))
        self.assertEqual(shown.returncode, 0, shown.stderr)
        self.assertIn("waiting for your answer", self.cards(shown)[0])
        self.assertIn("`r` answer", self.cards(shown)[0])

    def test_without_an_artifact_folder_nothing_is_written_to_the_repository(self) -> None:
        self.fake_run()
        r = self.call_hook("pre-invocation", AGENT_COMM_TOPIC="t1",
                           stdin=json.dumps({"cwd": str(self.root), "invocationNum": 0}))
        self.assertEqual(len(self.cards(r)), 1, r.stderr)
        self.assertFalse((self.root / "scratch").exists())

    def test_cards_wait_for_the_start_of_a_turn(self) -> None:
        self.fake_run()
        mid = self.call_hook("pre-invocation", AGENT_COMM_TOPIC="t1", stdin=json.dumps(
            {"cwd": str(self.root), "artifactDirectoryPath": str(self.art), "invocationNum": 3}))
        self.assertEqual(json.loads(mid.stdout), {})

    def test_no_dashboard_and_nothing_unread_says_nothing(self) -> None:
        r = self.call_hook("session-start", AGENT_COMM_TOPIC="t1")
        self.assertEqual(json.loads(r.stdout), {})

    def test_reports_unread_ids_only_without_body(self) -> None:
        self.post(to="agy", body="SECRET-BODY-TEXT")
        r = self.call_hook("stop", AGENT_COMM_TOPIC="t1")
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        self.assertEqual(data["decision"], "continue")
        self.assertIn("001-claude", data["reason"])
        self.assertNotIn("SECRET-BODY-TEXT", r.stdout)

    def test_topics_come_from_roster_when_unset(self) -> None:
        self.post(to="agy", body="BODY-NOT-INJECTED")
        r0 = self.call_hook("pre-invocation", drop_topic=True)
        self.assertEqual(json.loads(r0.stdout), {})

        run_comm(self.root, "roster", "--topic", "t1", "--name", "agy", "--state", "waiting")
        r1 = self.call_hook("pre-invocation", drop_topic=True)
        msg = json.loads(r1.stdout)["injectSteps"][0]["systemMessage"]["systemMessage"]
        self.assertIn("001-claude", msg)
        self.assertIn("read --topic t1 --to agy --cursor agy --full", msg)
        self.assertNotIn("BODY-NOT-INJECTED", msg)

        # Second notification sees its own scratch cursor and stays quiet.
        r2 = self.call_hook("pre-invocation", drop_topic=True)
        self.assertEqual(json.loads(r2.stdout), {})

    def test_stopped_roster_is_not_watched(self) -> None:
        run_comm(self.root, "roster", "--topic", "t1", "--name", "agy", "--state", "stopped")
        self.post(to="agy")
        r = self.call_hook("stop", drop_topic=True)
        self.assertEqual(json.loads(r.stdout), {"decision": "allow"})

    def test_stop_holds_until_agy_reads_not_until_notified(self) -> None:
        run_comm(self.root, "roster", "--topic", "t1", "--name", "agy", "--state", "working")
        self.post(to="agy")
        self.assertEqual(json.loads(self.call_hook("stop", drop_topic=True).stdout)["decision"], "continue")
        self.assertIn("injectSteps", json.loads(self.call_hook("pre-invocation", drop_topic=True).stdout))
        self.assertEqual(json.loads(self.call_hook("stop", drop_topic=True).stdout)["decision"], "continue")

        env = {**os.environ, "AGENT_COMM_ROOT": str(self.root), "AGENT_COMM_STATE": str(self.state)}
        subprocess.run(
            [sys.executable, "-B", str(COMM_PY), "read", "--topic", "t1", "--to", "agy", "--cursor", "agy"],
            check=True,
            capture_output=True,
            text=True,
            env=env,
            timeout=30,
        )
        self.assertEqual(json.loads(self.call_hook("stop", drop_topic=True).stdout), {"decision": "allow"})

    def test_relative_root_resolves_against_repo(self) -> None:
        run_comm(self.root, "roster", "--topic", "t1", "--name", "agy", "--state", "working")
        self.post(to="agy")
        elsewhere = self.tmp / "elsewhere"
        elsewhere.mkdir()
        r = self.call_hook("stop", cwd=self.root, hook_cwd=elsewhere, drop_topic=True, AGENT_COMM_ROOT=".")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["decision"], "continue", r.stderr)

    def test_opt_outs_and_explicit_topics(self) -> None:
        self.post(to="agy")
        r_hooks_off = self.call_hook("stop", AGENT_COMM_TOPIC="t1", AGENT_COMM_HOOKS="0")
        self.assertEqual(json.loads(r_hooks_off.stdout), {"decision": "allow"})

        r_swarm_turn = self.call_hook("stop", AGENT_COMM_TOPIC="t1", SWARM_TURN="1")
        self.assertEqual(json.loads(r_swarm_turn.stdout), {"decision": "allow"})

        r_pre_swarm_turn = self.call_hook("pre-invocation", AGENT_COMM_TOPIC="t1", SWARM_TURN="1")
        self.assertEqual(json.loads(r_pre_swarm_turn.stdout), {})

        r_filtered = self.call_hook("stop", AGENT_COMM_TOPIC="t1, BAD TOPIC")
        self.assertEqual(json.loads(r_filtered.stdout)["decision"], "continue")

    def test_hooks_json_references_inbox_script(self) -> None:
        data = json.loads(HOOKS_JSON.read_text(encoding="utf-8"))
        self.assertEqual(len(data), 1)
        block = next(iter(data.values()))
        self.assertIs(block["enabled"], True)
        for event, arg in (("SessionStart", "session-start"), ("PreInvocation", "pre-invocation"), ("Stop", "stop")):
            (handler,) = block[event]
            self.assertEqual(handler["type"], "command")
            self.assertLessEqual(handler["timeout"], 10)
            parts = handler["command"].split()
            self.assertEqual(parts[-1], arg)
            script_path = (REPO_ROOT / parts[2]).resolve()
            self.assertEqual(script_path, HOOK.resolve())


if __name__ == "__main__":
    unittest.main()
