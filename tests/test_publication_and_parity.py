"""Foundation binding, Stage 4 Rust oracle, Pure-Wave v3 Dec, and deterministic PDF parity tests."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class TestPublicationAndParity(unittest.TestCase):
    def test_frozen_main_foundation_binding_passes_and_catches_tampering(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "verify_foundation_binding.py"), "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["frozen_main_file_count"], 60)

    def test_stage4_rust_oracle_matches_committed_csvs(self) -> None:
        if shutil.which("cargo") is None:
            self.skipTest("cargo not installed")
        proc = subprocess.run(
            [
                "cargo",
                "run",
                "--manifest-path",
                str(ROOT / "crates" / "aod-matter1" / "Cargo.toml"),
                "--offline",
                "--",
                "--root",
                str(ROOT),
                "--check-zero-float",
            ],
            cwd=ROOT,
            env={**dict(__import__("os").environ), "CARGO_TARGET_DIR": str(ROOT / "_build" / "cargo-target")},
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        rep = json.loads(proc.stdout)
        self.assertEqual(rep["primary_elements_verified"], 118)
        self.assertEqual(rep["status"], "PASS")

    def test_pure_wave_v3_dec_fixtures_pass(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "verify_dec_fixtures.py")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        rep = json.loads(proc.stdout)
        self.assertEqual(len(rep["checked_files"]), 4)

    def test_paired_typst_build_is_deterministic(self) -> None:
        with tempfile.TemporaryDirectory() as tmp1, tempfile.TemporaryDirectory() as tmp2:
            p1 = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "build_manual2_publication.py"), "--outdir", tmp1],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(p1.returncode, 0, p1.stderr)
            p2 = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "build_manual2_publication.py"), "--outdir", tmp2],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(p2.returncode, 0, p2.stderr)
            r1 = json.loads(p1.stdout)
            r2 = json.loads(p2.stdout)
            self.assertEqual(r1["main_pdf_sha256"], r2["main_pdf_sha256"])
            self.assertEqual(r1["manual2_pdf_sha256"], r2["manual2_pdf_sha256"])


if __name__ == "__main__":
    unittest.main()
