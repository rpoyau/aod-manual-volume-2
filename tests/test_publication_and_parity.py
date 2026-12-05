"""Surface hygiene, foundation binding, pure-num self-hosted dec / manual2-engine parity, and zero-raster PDF tests."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def _resolve_aod_root(root: Path) -> Path:
    env_aod = os.environ.get("AOD_ROOT", "").strip()
    candidates: list[Path] = []
    if env_aod:
        candidates.append(Path(env_aod))
    candidates.extend([root.parent / "aod", Path("/tmp/aod-upstream")])
    for cand in candidates:
        if (cand / "dec" / "src" / "dec.dec").is_file():
            return cand.resolve()
    raise AssertionError(
        "Upstream rpoyau/aod root containing dec/src/dec.dec not found via AOD_ROOT, ../aod, or /tmp/aod-upstream"
    )


def _ensure_dec_bin(root: Path, aod_root: Path) -> Path:
    env_bin = os.environ.get("AOD_DEC_BIN")
    if env_bin and Path(env_bin).is_file():
        return Path(env_bin).resolve()
    built = root / "_build" / "bin" / "dec"
    if built.is_file() and os.access(built, os.X_OK):
        return built
    seed_elf = Path("/tmp/dec-seed-linux-x86_64")
    if seed_elf.is_file():
        built.parent.mkdir(parents=True, exist_ok=True)
        proc = subprocess.run(
            ["/bin/sh", str(aod_root / "dec" / "bootstrap.sh"), str(seed_elf), str(built)],
            cwd=root,
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            raise AssertionError(f"dec/bootstrap.sh failed:\n{proc.stderr}")
        return built
    tmp_dec = Path("/tmp/dec_bin")
    if tmp_dec.is_file() and os.access(tmp_dec, os.X_OK):
        return tmp_dec
    raise AssertionError("Self-hosted dec binary not found at AOD_DEC_BIN, _build/bin/dec, /tmp/dec-seed-linux-x86_64, or /tmp/dec_bin")


def _ensure_built_dec_target(dec_bin: Path, root: Path, aod_root: Path, src_path: Path, out_name: str) -> Path:
    out_bin = root / "_build" / "bin" / out_name
    dec_sources = list((aod_root / "dec").rglob("*.dec")) + list((root / "manual2" / "dec").glob("*.dec"))
    newest_src = max(p.stat().st_mtime for p in dec_sources if p.is_file())
    if not out_bin.is_file() or out_bin.stat().st_mtime < newest_src:
        out_bin.parent.mkdir(parents=True, exist_ok=True)
        proc = subprocess.run(
            [str(dec_bin), "build", "-I", str(aod_root), str(src_path), "-o", str(out_bin)],
            cwd=root,
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0 or not out_bin.is_file():
            raise AssertionError(f"dec build failed for {src_path}:\n{proc.stdout}\n{proc.stderr}")
        out_bin.chmod(0o755)
    return out_bin


class TestPublicationAndParity(unittest.TestCase):
    def test_01_zero_duplicate_dec_zero_rust_and_zero_python_engine_surface(self) -> None:
        self.assertFalse((ROOT / "dec").exists(), "Duplicate local dec/ directory must not exist at repository root")
        self.assertFalse((ROOT / "crates").exists(), "Retired crates/ directory must not exist")
        self.assertFalse((ROOT / "manual2" / "engine").exists(), "Retired manual2/engine/ directory must not exist")
        self.assertFalse((ROOT / "manual2" / "dec" / "negative_controls").exists(), "Flattened negative_controls/ directory must not exist")

        rs_files = [
            p.relative_to(ROOT).as_posix()
            for p in ROOT.rglob("*.rs")
            if ".git" not in p.parts and "_build" not in p.parts and "build" not in p.parts
        ]
        self.assertEqual(rs_files, [], f"Forbidden .rs files in repository: {rs_files}")

        py_in_m2 = [
            p.relative_to(ROOT).as_posix()
            for p in (ROOT / "manual2").rglob("*.py")
        ]
        self.assertEqual(py_in_m2, [], f"Forbidden .py files inside manual2/: {py_in_m2}")

    def test_02_frozen_upstream_foundation_binding_passes(self) -> None:
        aod_root = _resolve_aod_root(ROOT)
        proc = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "verify_foundation_binding.py"),
                "--check",
                "--aod-root",
                str(aod_root),
                "--require-aod-root",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["status"], "PASS")
        self.assertEqual(data["upstream_aod_commit"], "94e279012123eb1fd2f4cb6f239f863988cd1109")
        self.assertEqual(data["upstream_aod_dec_commit"], "f8a01dd9e990ddb3d8339914828467b16ff2b46f")
        self.assertEqual(data["frozen_main_file_count"], 60)
        self.assertGreaterEqual(data["upstream_dec_file_count"], 18)
        self.assertTrue(data["upstream_dec_verified"])

    def test_03_pure_num_dec_audits_and_manual2_engine_double_run_determinism(self) -> None:
        aod_root = _resolve_aod_root(ROOT)
        dec_bin = _ensure_dec_bin(ROOT, aod_root)
        dec_fmt = _ensure_built_dec_target(dec_bin, ROOT, aod_root, aod_root / "dec" / "tools" / "dec_fmt.dec", "dec_fmt")
        dec_audit = _ensure_built_dec_target(dec_bin, ROOT, aod_root, aod_root / "dec" / "tools" / "dec_audit.dec", "dec_audit")
        engine_bin = _ensure_built_dec_target(dec_bin, ROOT, aod_root, ROOT / "manual2" / "dec" / "cli.dec", "manual2-engine")

        dec_files = sorted(ROOT / "manual2" / "dec" / p.name for p in (ROOT / "manual2" / "dec").glob("*.dec"))
        self.assertEqual(len(dec_files), 15)

        fmt_proc = subprocess.run(
            [str(dec_fmt), "check", *[str(p) for p in dec_files]],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(fmt_proc.returncode, 0, f"dec_fmt check failed:\n{fmt_proc.stdout}\n{fmt_proc.stderr}")

        for p in dec_files:
            aud_proc = subprocess.run([str(dec_audit), str(p), "strict_num"], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(aud_proc.returncode, 0, f"dec_audit strict_num failed on {p}:\n{aud_proc.stderr}")

        for pure_name in ("roster_1_118.dec", "calculus.dec"):
            pm_proc = subprocess.run(
                [str(dec_audit), str(ROOT / "manual2" / "dec" / pure_name), "pure_math"],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(pm_proc.returncode, 0, f"dec_audit pure_math failed on {pure_name}:\n{pm_proc.stderr}")

        with tempfile.TemporaryDirectory() as tmp:
            tmp_p = Path(tmp)
            r1 = tmp_p / "run1.json"
            r2 = tmp_p / "run2.json"
            for idx, out_r in ((1, r1), (2, r2)):
                wdir = tmp_p / f"work{idx}"
                wdir.mkdir(parents=True, exist_ok=True)
                p = subprocess.run(
                    [
                        str(engine_bin),
                        "--aod-root",
                        str(aod_root),
                        "--check-data",
                        "--verify-fixtures",
                        "--check-zero-float",
                        "--stage2-bin",
                        str(dec_bin),
                        "--work-dir",
                        str(wdir),
                        "--report",
                        str(out_r),
                    ],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(p.returncode, 0, f"manual2-engine failed:\n{p.stdout}\n{p.stderr}")
            b1 = r1.read_bytes()
            b2 = r2.read_bytes()
            self.assertEqual(b1, b2, "manual2-engine double-run report was not byte-for-byte deterministic")
            rep = json.loads(b1.decode("utf-8"))
            self.assertEqual(rep["schema"], "aod.manual2.dec.engine.report.v2")

        committed_rep = json.loads(
            (ROOT / "manual2" / "data" / "m1" / "matter1_engine_report.json").read_text(encoding="utf-8")
        )
        self.assertEqual(committed_rep["schema"], "aod.manual2.dec.engine.report.v2")

    def test_04_paired_typst_double_build_and_zero_raster_pdf_audit(self) -> None:
        aod_root = _resolve_aod_root(ROOT)
        dec_bin = _ensure_dec_bin(ROOT, aod_root)
        dec_audit_pdf = _ensure_built_dec_target(
            dec_bin, ROOT, aod_root, aod_root / "dec" / "tools" / "dec_audit_pdf.dec", "dec_audit_pdf"
        )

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

            pdf_aud = subprocess.run(
                [str(dec_audit_pdf), str(Path(tmp1) / "manual2.pdf"), str(Path(tmp2) / "manual2.pdf")],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(pdf_aud.returncode, 0, pdf_aud.stderr)
            aud_json = json.loads(pdf_aud.stdout.strip().splitlines()[0])
            self.assertEqual(aud_json["raster_violations"], 0)
            self.assertTrue(aud_json["deterministic_match"])
            self.assertEqual(aud_json["status"], "PASS")


if __name__ == "__main__":
    unittest.main()
