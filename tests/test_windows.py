"""Offline tests for the standalone Windows launcher and renderer setup."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "pawify"
sys.path.insert(0, str(SKILL / "scripts"))
import engine
import setup_models


class WindowsSetup(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def test_bad_archive_rejected(self):
        archive = self.folder / "engine.zip"
        archive.write_bytes(b"bad")
        with (
            patch.object(subprocess, "run"),
            self.assertRaisesRegex(RuntimeError, "SHA256 mismatch"),
        ):
            setup_models.fetch("https://example.invalid", archive, "0" * 64)

    def test_both_packages_required_and_server_excluded(self):
        exe = self.folder / "engine" / "sd-cli.exe"
        exe.parent.mkdir()

        def package(url, archive, digest):
            self.assertEqual(digest, setup_models.WINDOWS_PACKAGES[archive.name])
            self.assertTrue(url.endswith(f"/{setup_models.RELEASE}/{archive.name}"))
            with zipfile.ZipFile(archive, "w") as bundle:
                if archive.name.startswith("cudart-"):
                    bundle.writestr("cudart64_12.dll", b"runtime")
                else:
                    for name in (exe.name, "sd-server.exe", *engine.WINDOWS_DLLS):
                        if name != "cudart64_12.dll":
                            bundle.writestr(name, b"engine")

        with (
            patch.object(engine, "ENGINE", exe),
            patch.object(setup_models, "ENGINE", exe),
            patch.object(setup_models, "fetch", side_effect=package) as fetch,
            patch.object(subprocess, "check_output", return_value=b"CUDA0\tGPU"),
        ):
            setup_models.install_windows(self.folder)
            setup_models.install_windows(self.folder)
            self.assertEqual(fetch.call_count, 2)
            self.assertFalse(exe.with_name("sd-server.exe").exists())

    def test_link_and_cross_volume_copy(self):
        source = self.folder / "cache"
        source.write_bytes(b"weights")
        dest = self.folder / "model"
        setup_models.link_windows(source, dest)
        self.assertTrue(source.samefile(dest))
        dest.unlink()
        with patch.object(os, "link", side_effect=OSError):
            setup_models.link_windows(source, dest)
        self.assertEqual(dest.read_bytes(), source.read_bytes())

    def test_cpu_only_is_not_ready(self):
        exe = self.folder / "sd-cli.exe"
        for name in (exe.name, *engine.WINDOWS_DLLS):
            exe.with_name(name).touch()
        with (
            patch.object(engine, "ENGINE", exe),
            patch.object(
                subprocess, "check_output", return_value=b"CPU\tProcessor\n"
            ) as devices,
        ):
            self.assertIn("CUDA0", engine.windows_missing()[0])
            devices.return_value = b"CUDA0\tGraphics card\r\n"
            self.assertFalse(engine.windows_missing())
            exe.with_name("cudart64_12.dll").unlink()
            self.assertIn("cudart64_12.dll", engine.windows_missing())

    @unittest.skipUnless(os.name == "nt", "requires cmd.exe")
    def test_standalone_launcher(self):
        installed = self.folder / "installed skill"
        shutil.copytree(SKILL, installed)
        home = self.folder / "empty"
        env = dict(os.environ, PAWIFY_HOME=str(home))
        launcher = installed / "scripts" / "pawify.cmd"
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
        self.assertFalse(home.exists())

    @unittest.skipUnless(os.name == "nt", "requires Windows byte-range locks")
    def test_lock_excludes_another_process(self):
        code = (
            "import engine; print('started', flush=True)\n"
            "with engine.render_lock(): print('acquired')"
        )
        with patch.object(engine, "ROOT", self.folder):
            with engine.render_lock() as options:
                self.assertEqual(options, {})
                child = subprocess.Popen(
                    [sys.executable, "-c", code],
                    cwd=SKILL / "scripts",
                    env=dict(os.environ, PAWIFY_HOME=str(self.folder)),
                    stdout=subprocess.PIPE,
                    text=True,
                )
                self.addCleanup(child.kill)
                self.assertEqual(child.stdout.readline().strip(), "started")
                with self.assertRaises(subprocess.TimeoutExpired):
                    child.wait(timeout=0.5)
            self.assertEqual(child.communicate(timeout=10)[0].strip(), "acquired")
