"""Guard the boundary between the upstream benchmark and channel QA."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import native_media as media


class NativeMediaTests(unittest.TestCase):
    def test_unrelated_landscape_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            engine = ws / "kit/engine"
            engine.mkdir(parents=True)
            (engine / "motion.js").touch()
            film = ws / "examples/internet-dns"
            film.mkdir(parents=True)
            media.save(film / "storyboard.json", dict(template="isometric", format="1920x1080"))
            with self.assertRaisesRegex(ValueError, "portrait"):
                media.render(film, benchmark=True)

    def test_landscape_never_clears_channel_qa(self):
        stream = dict(codec_type="video", width=1920, height=1080,
                      codec_name="h264", avg_frame_rate="60/1")
        info = dict(streams=[stream], format=dict(duration="4"))
        with patch.object(media, "probe", return_value=info), patch.object(media, "run") as run:
            run.return_value.stderr = ""
            self.assertIn("expected portrait 1080x1920", media.qa(__file__, native_landscape=True)["errors"])
            self.assertFalse(media.qa(__file__, picture_only=True, native_landscape=True)["errors"])
            self.assertIn("duration mismatch", media.qa(__file__, expected=8, picture_only=True,
                                                        native_landscape=True)["errors"])

    def test_dependency_change_invalidates_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            film = ws / "films/sample"
            film.mkdir(parents=True)
            source = film / "film.js"
            source.write_text("first")
            with patch.object(media, "run") as run:
                run.return_value.stdout = "fixture"
                key = media.fingerprint(ws, film)
                (film / "out").mkdir()
                (film / "out/log").write_text("progress")
                self.assertEqual(media.fingerprint(ws, film), key)
                source.write_text("second")
                self.assertNotEqual(media.fingerprint(ws, film), key)
