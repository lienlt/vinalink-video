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
        self.script = self.d / "script.txt"
        self.script.write_text("Lời đọc do người dùng cung cấp.")
        self.wav = self.d / "voice.wav"
        with wave.open(str(self.wav), "wb") as w:
            w.setparams((1, 2, 16000, 0, "NONE", ""))
            w.writeframes(bytes(3200))
        self.s = f.init(self.d, "fixture", self.script)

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

    def test_direct_intake(self):
        self.assertEqual([x["id"] for x in f.stages()], ["10","11","12","13"])
        with tempfile.TemporaryDirectory() as other:
            d = Path(other)
            with self.assertRaises(ValueError):
                f.init(d, "bad", self.script, self.script)
            state = f.init(d, "pilot", self.script, self.wav)
            self.assertEqual(f.status(state)["next"], "10")
            self.assertEqual(state["script"], f.file_ref(self.script))
            self.assertEqual(state["voice"], f.file_ref(self.wav))
            with self.assertRaises(ValueError):
                f.init(d, "pilot", self.script, self.wav)

    def test_empty_script_and_legacy(self):
        self.script.write_text("   ")
        with tempfile.TemporaryDirectory() as other, self.assertRaises(ValueError):
            f.init(Path(other), "bad", self.script)
        self.assertEqual(f.status({"material": {}})["status"], "HOLD")

    def test_voice_and_invalidation(self):
        self.assertEqual(self.reload()["status"], "AWAITING_USER_VOICE")
        first = f.stages()[0]
        with self.assertRaises(ValueError):
            self.submit(first, [self.wav])
        f.attach_voice(self.d, self.s, self.wav)
        for changes in (dict(QA={}), dict(episode_id="wrong"), dict(unresolved=["open"])):
            with self.assertRaises(ValueError):
                self.submit(first, [self.wav], **changes)
        with self.assertRaises(ValueError):
            self.submit(first, [self.script])
        self.submit(first, [self.wav])
        self.assertEqual(self.reload()["next"], "11")
        self.wav.write_bytes(self.wav.read_bytes() + b"changed")
        self.assertEqual(self.reload()["status"], "HOLD")
        f.attach_voice(self.d, self.s, self.wav)
        self.assertEqual(self.reload()["next"], "10")
        self.assertTrue((self.d / "history/10/001.json").exists())
        self.script.write_text("changed")
        self.assertEqual(self.reload()["status"], "HOLD")

    def test_render_evidence(self):
        f.attach_voice(self.d, self.s, self.wav)
        voice, direction, production, review = f.stages()
        self.submit(voice, [self.wav])
        plan = self.d / "storyboard.json"
        f.save(plan, dict(template="isometric", format="1920x1080"))
        with self.assertRaises(ValueError):
            self.submit(direction, [plan])
        f.save(plan, dict(template="isometric", format="1080x1920"))
        self.submit(direction, [plan])
        with self.assertRaises(ValueError):
            self.submit(production, [self.wav])
        report = self.d / "qa.json"
        state = {"records": {"12": {"files": [{"path": "film.mp4", "sha256": "fixture"}]}}}
        data = dict(sha256="stale", audio={"input_i": "-14"}, errors=[],
                    technical_status="TECHNICAL_CHECKS_CLEAR")
        f.save(report, data)
        with self.assertRaises(ValueError):
            f.check_delivery(state, review["id"], [f.file_ref(report)])
        f.save(report, dict(data, sha256="fixture"))
        f.check_delivery(state, review["id"], [f.file_ref(report)])

    def test_revision_cap(self):
        f.attach_voice(self.d, self.s, self.wav)
        for _ in range(3):
            self.submit(f.stages()[0], status="HOLD", QA={})
        with self.assertRaisesRegex(ValueError, "revision cap"):
            self.submit(f.stages()[0], [self.wav])

    def test_invalid_wav(self):
        with self.assertRaises(ValueError):
            f.attach_voice(self.d, self.s, self.script)
        self.wav.write_bytes(self.wav.read_bytes()[:-2])
        with self.assertRaises(ValueError):
            f.attach_voice(self.d, self.s, self.wav)
        self.assertEqual(self.reload()["status"], "AWAITING_USER_VOICE")

    def test_interrupted_save_and_writer_lock(self):
        with f.lock(self.d):
            with self.assertRaises(FileExistsError), f.lock(self.d):
                self.fail("second writer")
        with self.assertRaises(TypeError):
            f.save(self.d / "state.json", {"broken": object()})
        self.assertEqual(self.reload()["next"], "10")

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
                f.attach_voice(self.d, self.s, self.wav)
                self.submit(f.stages()[0], [self.wav])
                with urlopen(url + "/status", timeout=5) as r:
                    board = json.load(r)
                    self.assertEqual(board["current"]["next"], "11")
                    self.assertEqual(len(board["stages"]), len(f.stages()))
                with self.assertRaises(HTTPError) as error:
                    urlopen(Request(url, method="POST"), timeout=5)
                self.assertEqual(error.exception.code, 501)
            finally:
                proc.terminate()
