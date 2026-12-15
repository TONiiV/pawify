"""Offline behavior checks. Model inference is stubbed, FFmpeg is real."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "pawify"
sys.path.insert(0, str(SKILL / "scripts"))
import pawify as app


def make_sheet(dest, width=128, height=128):
    app.ffmpeg(
        "-f",
        "lavfi",
        "-i",
        f"color=black:s={width}x{height}",
        "-vf",
        "drawbox=x=0:y=0:w=64:h=64:color=red:t=fill,"
        "drawbox=x=64:y=0:w=64:h=64:color=lime:t=fill,"
        "drawbox=x=0:y=64:w=64:h=64:color=blue:t=fill,"
        "drawbox=x=64:y=64:w=64:h=64:color=white:t=fill",
        "-threads",
        "1",
        "-frames:v",
        "1",
        dest,
    )


def fake_animate(folder, state, seed, size, frames, **kwargs):
    count = (frames - 1) * 3
    app.ffmpeg(
        "-f",
        "lavfi",
        "-i",
        f"testsrc2=s={size}x{size}:r={count}/5",
        "-frames:v",
        str(count),
        "-threads",
        "1",
        "-c:v",
        "libx264",
        "-preset",
        "ultrafast",
        "-pix_fmt",
        "yuv420p",
        folder / f"{state}.mp4",
    )


class Pawify(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.pack = self.work / "pack"
        self.sheet = self.work / "one pet.png"
        for mock in (
            patch.object(app.engine, "ROOT", self.work / "runtime"),
            patch.object(app, "requirements", return_value=[]),
        ):
            mock.start()
            self.addCleanup(mock.stop)

    def cli(self, *args):
        with patch.object(sys, "argv", ["pawify", *map(str, args)]):
            self.assertEqual(app.cli(), 0)

    def render(self, *extra):
        self.cli(
            "render",
            "--sheet",
            self.sheet,
            "--out",
            self.pack,
            "--name",
            "Lemon",
            "--preset",
            "preview",
            *extra,
        )

    def test_installed_skill_needs_no_repository_or_weights(self):
        installed = self.work / "installed skill"
        shutil.copytree(SKILL, installed)
        env = dict(os.environ, PAWIFY_HOME=str(self.work / "empty"))
        launcher = (
            installed / "scripts" / ("pawify.cmd" if os.name == "nt" else "pawify")
        )
        prompt = subprocess.check_output(
            [launcher, "prompt", "--identity", "brown rabbit"], env=env, text=True
        )
        self.assertIn("brown rabbit", prompt)
        self.assertNotIn("{{identity}}", prompt)
        for word in ("TOP LEFT", "TOP RIGHT", "BOTTOM LEFT", "BOTTOM RIGHT"):
            self.assertIn(word, prompt)
        self.assertIn(
            "--flux",
            subprocess.check_output([launcher, "setup", "--help"], env=env, text=True),
        )
        self.assertFalse((self.work / "empty").exists())

    def test_split_order_and_no_overwrite(self):
        make_sheet(self.sheet)
        args = ("split", "--sheet", self.sheet, "--out", self.pack)
        self.cli(*args)
        for key, expected in zip(
            ("idle", "work", "waiting", "happy"),
            ((255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 255)),
        ):
            frame = self.pack / f"{key}.png"
            self.assertEqual(app.check_square(frame), 64)
            sample = subprocess.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-i",
                    frame,
                    "-frames:v",
                    "1",
                    "-pix_fmt",
                    "rgb24",
                    "-f",
                    "rawvideo",
                    "-",
                ]
            )[:3]
            self.assertTrue(all(abs(a - b) < 5 for a, b in zip(sample, expected)), key)
        with self.assertRaises(FileExistsError):
            self.cli(*args)

    def test_rejects_non_square_before_creating_output(self):
        make_sheet(self.sheet, 128, 64)
        with self.assertRaisesRegex(ValueError, "square"):
            self.cli("split", "--sheet", self.sheet, "--out", self.pack)
        self.assertFalse(self.pack.exists())

    def test_auto_identity_reaches_flux_and_wan_and_survives_resume(self):
        make_sheet(self.sheet)
        args = (
            "render",
            "--flux-photo",
            self.sheet,
            "--out",
            self.pack,
            "--preset",
            "preview",
        )
        identity = "an otter with rounded ears"

        def fake_infer(out, options, size, seed):
            self.assertIn(identity, options[options.index("-p") + 1])
            shutil.copyfile(self.sheet, out)

        with (
            patch.object(app.http.client, "HTTPConnection") as client,
            patch.object(app.engine, "model", side_effect=str),
            patch.object(app.engine, "infer", side_effect=fake_infer) as infer,
            patch.object(app.engine, "animate", side_effect=fake_animate) as animate,
        ):
            response = client.return_value.getresponse.return_value
            response.status = 200
            response.read.return_value = b'{"response":"an otter  with rounded ears."}'
            self.cli(*args, "--auto-identity")
            client.assert_called_once_with("127.0.0.1", 11434, timeout=120)
            settings = json.loads((self.pack / "pack.json").read_text())["settings"]
            self.assertEqual(settings["identity"], identity)
            self.assertEqual(infer.call_count, 4)
            self.assertEqual(animate.call_count, 4)
            for call in animate.call_args_list:
                motion = call.kwargs["motion"]
                self.assertIn(identity, motion)
                self.assertEqual(settings["motion"][call.args[1]], motion)
            (self.pack / "work.mp4").unlink()
            self.cli(*args, "--auto-identity", "--resume")
            self.assertEqual(animate.call_count, 5)
            self.assertEqual(client.call_count, 1)
            with self.assertRaisesRegex(ValueError, "same source"):
                self.cli(*args, "--resume", "--identity", "a tabby cat")
            self.assertEqual(infer.call_count, 4)
        self.assertNotIn(identity, app.engine.STILLS["idle"])
        self.assertNotIn(identity, app.engine.MOTION["idle"])

    def test_manual_identity_for_sheet_never_calls_ollama(self):
        make_sheet(self.sheet)
        with (
            patch.object(app.http.client, "HTTPConnection") as client,
            patch.object(app.engine, "animate", side_effect=fake_animate) as animate,
        ):
            self.render("--identity", "a brown rabbit")
            self.render("--resume")
            client.assert_not_called()
            self.assertEqual(animate.call_count, 4)
            for call in animate.call_args_list:
                self.assertIn("a brown rabbit", call.kwargs["motion"])
            with self.assertRaisesRegex(ValueError, "requires --flux-photo"):
                self.render("--auto-identity")

    def test_uncertain_vision_result_stops_before_inference(self):
        make_sheet(self.sheet)
        with patch.object(app.http.client, "HTTPConnection") as client:
            response = client.return_value.getresponse.return_value
            response.status = 200
            response.read.return_value = b'{"response":"UNKNOWN"}'
            with self.assertRaisesRegex(ValueError, "--identity"):
                self.cli(
                    "render",
                    "--flux-photo",
                    self.sheet,
                    "--auto-identity",
                    "--out",
                    self.pack,
                )
            self.assertFalse(self.pack.exists())

    def test_resume_only_missing_and_prevent_accidental_mix(self):
        make_sheet(self.sheet)

        def interrupt(folder, state, *rest, **kwargs):
            if state == "work":
                raise RuntimeError("interrupted")
            fake_animate(folder, state, *rest, **kwargs)

        with (
            patch.object(app.engine, "animate", side_effect=interrupt),
            self.assertRaisesRegex(RuntimeError, "interrupted"),
        ):
            self.render()
        with self.assertRaises(FileExistsError):
            self.render()
        with self.assertRaisesRegex(ValueError, "same source"):
            self.render("--resume", "--seed", "106")
        with patch.object(app.engine, "animate", side_effect=fake_animate) as render:
            self.render("--resume")
            self.assertEqual(
                [x.args[1] for x in render.call_args_list], ["work", "waiting", "happy"]
            )
            self.render("--resume")
            self.assertEqual(render.call_count, 3)
        data = json.loads((self.pack / "pack.json").read_text())
        self.assertEqual(data["player"], app.digest(self.pack / "index.html"))
        self.assertEqual(set(data["clips"]), set(app.STATES))
        self.assertNotIn(str(self.work), json.dumps(data))
        edited = self.pack / "happy.mp4"
        edited.write_bytes(b"edited")
        with self.assertRaisesRegex(ValueError, "has changed"):
            self.render("--resume")
        shutil.copyfile(self.pack / "work.png", self.pack / "idle.png")
        with self.assertRaisesRegex(ValueError, "keyframes"):
            self.render("--resume")

    def test_partial_or_invalid_pack_never_publishes_a_player(self):
        self.pack.mkdir()
        dest = self.work / "gallery.html"
        with self.assertRaises((subprocess.CalledProcessError, FileNotFoundError)):
            app.player([("empty", self.pack)], dest)
        self.assertFalse(dest.exists())
        app.ffmpeg(
            "-f",
            "lavfi",
            "-i",
            "color=blue:s=64x64:d=1",
            "-c:v",
            "libx264",
            self.pack / "idle.mp4",
        )
        with self.assertRaisesRegex(ValueError, "five-second"):
            app.player([("short", self.pack)], dest)
        self.assertFalse(dest.exists())

    def test_export_two_pets_html_safety_and_output_collision(self):
        self.pack.mkdir()
        fake_animate(self.pack, "idle", 101, 224, 33)
        for key in app.STATES[1:]:
            shutil.copyfile(self.pack / "idle.mp4", self.pack / f"{key}.mp4")
        dest = self.work / "gallery.html"
        app.player(
            [("狗子", self.pack), ("</script><script>alert(1)</script>", self.pack)],
            dest,
        )
        html = dest.read_text(encoding="utf-8")
        self.assertEqual(html.count("data:video/mp4;base64,"), 8)
        self.assertEqual(html.count("</script>"), 1)
        self.assertNotIn("/*DATA*/null", html)
        self.assertNotIn(str(self.pack), html)
        self.assertIn("window.setAgentStatus", html)
        with self.assertRaises(FileExistsError):
            self.cli("export", self.pack, "--out", dest)
        self.assertEqual(html, dest.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
