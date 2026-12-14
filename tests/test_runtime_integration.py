"""Local fixtures only. No spoken audio or production approvals."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from urllib.request import urlopen, Request
from urllib.error import HTTPError
import wave

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import factory_runtime as f


class Integration(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.d = Path(temp.name)
        self.material = self.d / "material"
        self.material.write_text("fixture")
        self.s = f.init(self.d, "fixture", self.material)

    def reload(self):
        self.s = f.load(self.d / "state.json")
        return f.status(self.s)

    def submit(self, stage, files=(), **overrides):
        i = stage["id"]
        record = dict(contract=stage["output"], version="1", episode_id="fixture",
                      stage_id=i, status="PASS", input_refs=[], source_refs=[],
                      method_refs=[], payload={}, assumptions=[], evidence=[], unresolved=[],
                      QA=dict(reviewer="unit-test", checks=["fixture"], result="PASS"))
        record.update(overrides)
        path = self.d / "input.json"
        f.save(path, record)
        f.record(self.d, self.s, i, path, files)

    def test_revision_cap_preserves_history(self):
        first = f.stages()[0]
        for _ in range(3):
            self.submit(first, status="HOLD", QA={})
            self.assertEqual(self.reload()["status"], "HOLD")
        with self.assertRaisesRegex(ValueError, "revision cap"):
            self.submit(first)
        self.assertEqual(len(list((self.d / "history/01").glob("*.json"))), 3)
        self.assertEqual(self.reload()["status"], "HOLD")

    def prepare_hooks(self):
        stages = f.stages()
        self.assertEqual([x["name"] for x in stages[4:8]],
                         ["value", "hook-options", "evidence", "script"])
        for left, right in zip(stages[:7], stages[1:8]):
            self.assertEqual(left["output"], right["input"])
        self.submit(stages[0], [self.material])
        self.submit(stages[1], payload=dict(current="A", desired="B", gap="barrier"))
        self.submit(stages[2], payload=dict(ideas=[dict(id="a", text="first"), dict(id="b", text="second")]))
        self.submit(stages[3], payload=dict(idea_id="b"))
        self.submit(stages[4], payload=dict(value="an observable action"))
        self.hooks = [dict(id="h1", text="one"), dict(id="h2", text="two")]
        for bad in (self.hooks[:1], [self.hooks[0], dict(id="h2", text=" ONE ")], self.hooks * 2):
            with self.assertRaises(ValueError):
                self.submit(stages[5], payload=dict(hooks=bad))
        self.submit(stages[5], payload=dict(hooks=self.hooks))
        self.assertEqual(self.reload()["status"], "AWAITING_HUMAN_HOOK")

    def evidence(self, hook_id="h2"):
        self.submit(f.stages()[6], payload=dict(hook_id=hook_id),
                    evidence=[dict(claim_id="fixture", source="fixture", locator="1", verified=True)])

    def test_human_before_research_and_evidence_before_script(self):
        self.prepare_hooks()
        with self.assertRaises(ValueError):
            self.evidence()
        for key, reviewer in (("missing", "fixture"), ("h2", " ")):
            with self.assertRaises(ValueError):
                f.select_hook(self.d, self.s, key, reviewer)
        f.select_hook(self.d, self.s, "h2", "fixture")
        self.assertEqual(self.reload()["next"], "07")
        with self.assertRaises(ValueError):
            self.evidence("h1")
        with self.assertRaises(ValueError):
            self.submit(f.stages()[6], payload=dict(hook_id="h2"))
        with self.assertRaises(ValueError):
            self.submit(f.stages()[7], payload=dict(hook_id="h2", opening="two"))
        self.evidence()
        with self.assertRaises(ValueError):
            self.submit(f.stages()[7], payload=dict(hook_id="h2", opening="one"))
        f.invalidate(self.s, "05")
        self.assertNotIn("selected_hook", self.s)
        self.assertNotIn("07", self.s["records"])
        self.submit(f.stages()[4], payload=dict(value="changed"))
        self.submit(f.stages()[5], payload=dict(hooks=self.hooks))
        self.assertEqual(self.reload()["status"], "AWAITING_HUMAN_HOOK")

    def checkpoint(self):
        self.prepare_hooks()
        f.select_hook(self.d, self.s, "h2", "fixture")
        self.evidence()
        self.submit(f.stages()[7], payload=dict(hook_id="h2", opening="two"))
        self.submit(f.stages()[8], [self.material])
        self.assertEqual(self.reload()["status"], "AWAITING_USER_VOICE")

    def test_validation_resume_stale_input(self):
        first = f.stages()[0]
        for bad in (dict(episode_id="wrong"), dict(QA={}), dict(unresolved=["open"])):
            with self.assertRaises(ValueError):
                self.submit(first, **bad)
        self.submit(first, [self.material])
        self.assertEqual(self.reload()["next"], "02")
        self.material.write_text("changed")
        self.assertEqual(self.reload()["status"], "HOLD")
        self.assertEqual(self.reload()["next"], "01")
        raw = self.d / "raw-material"
        raw.chmod(0o600)
        raw.write_text("changed")
        self.assertEqual(self.reload()["reason"], "raw material changed")

    def test_voice_and_exact_attachment(self):
        self.checkpoint()
        stage = f.stages()[9]
        with self.assertRaises(ValueError):
            self.submit(stage, [self.material])
        wav = self.d / "fixture.wav"
        with wave.open(str(wav), "wb") as w:
            w.setparams((1, 2, 16000, 0, "NONE", ""))
            w.writeframes(bytes(3200))  # silence for file handling only
        content = wav.read_bytes()
        wav.write_bytes(content[:-2])
        with self.assertRaises(ValueError):
            f.attach_voice(self.d, self.s, wav)
        wav.write_bytes(content)
        f.attach_voice(self.d, self.s, wav)
        with self.assertRaises(ValueError):
            self.submit(stage, [self.material])
        self.submit(stage, [wav])
        self.assertEqual(self.reload()["next"], "11")
        wav.write_bytes(b"changed")
        self.assertEqual(self.reload()["status"], "AWAITING_USER_VOICE")

    def test_invalid_wav(self):
        self.checkpoint()
        with self.assertRaises(ValueError):
            f.attach_voice(self.d, self.s, self.material)
        self.assertEqual(self.reload()["status"], "AWAITING_USER_VOICE")

    def test_interrupted_save_and_writer_lock(self):
        with f.lock(self.d):
            with self.assertRaises(FileExistsError), f.lock(self.d):
                self.fail("second writer")
        with self.assertRaises(TypeError):
            f.save(self.d / "state.json", {"broken": object()})
        self.assertEqual(self.reload()["next"], "01")

    def test_board_read_only(self):
        # Bind to an ephemeral localhost port and print the chosen port.
        code = """
import factory_runtime as f, sys
server = f.HTTPServer
def bind(*args):
    http = server(*args)
    print(http.server_port, flush=True)
    return http
f.HTTPServer = bind
f.board(f.Path(sys.argv[1]), 0)
"""
        with subprocess.Popen([sys.executable, "-c", code, str(self.d)],
                              cwd=f.ROOT / "scripts", stdout=subprocess.PIPE, text=True) as proc:
            try:
                proc.stdout.readline()
                url = "http://127.0.0.1:" + proc.stdout.readline().strip()
                with urlopen(url, timeout=5) as r:
                    self.assertIn("KHAI MỞ", r.read().decode())
                self.submit(f.stages()[0])
                with urlopen(url + "/status", timeout=5) as r:
                    board = json.load(r)
                    self.assertEqual(board["current"]["next"], "02")
                    self.assertEqual(len(board["stages"]), len(f.stages()))
                with self.assertRaises(HTTPError) as error:
                    urlopen(Request(url, method="POST"), timeout=5)
                self.assertEqual(error.exception.code, 501)
            finally:
                proc.terminate()
