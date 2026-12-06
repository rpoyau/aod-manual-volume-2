"""R08 tests for Manual II CICode coupled one-round current, shared Main `aod.main.cadence_ratio` consumer, and R08 shorthand/lift controls."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from tests.test_publication_and_parity import _ensure_dec_bin, _resolve_aod_root_optional

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_DECL_SHA256 = "ecfa278a6b40717014dd172db7a2d135a9780517d1634687eda81a6921bbba88"


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _resolve_cicode_bin_optional() -> Path | None:
    env_bin = os.environ.get("CICODE_BIN", "").strip()
    if env_bin:
        cand = Path(env_bin)
        if not (cand.is_file() and os.access(cand, os.X_OK)):
            raise AssertionError(f"CICODE_BIN={env_bin!r} is not an executable binary")
        return cand.resolve()
    r08_cand = Path("/home/antigravity/rpoyau/r08_swarm_delivery/cicode/bin/cicode")
    if r08_cand.is_file() and os.access(r08_cand, os.X_OK):
        return r08_cand.resolve()
    found = shutil.which("cicode")
    return Path(found).resolve() if found else None


def _build_python_free_path(work_dir: Path) -> str:
    """Create a clean bin directory symlinking basic POSIX tools without python/python3."""
    bin_dir = work_dir / "no_python_bin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    for tool in ("sh", "mkdir", "cp", "rm", "cat", "cmp", "test", "env"):
        found = shutil.which(tool)
        if found:
            (bin_dir / tool).symlink_to(found)
    return str(bin_dir)


class TestR08CicodeAndCadenceImport(unittest.TestCase):
    def test_01_coupled_pr6_patch_byte_identity_and_main_declaration_pin(self) -> None:
        coupled = ROOT / "manual2" / "cicode" / "coupled"
        expected_shas = {
            "example.ci": "698adb8a985a9452d1aea4e9d82d7dda7145cec75986688b7fe80893f2d37a5c",
            "expanded.ci": "25f3cf9985ee1efca045ebd27272b98c93192f7dc7377452a87595134a43787f",
            "example.dec": "7f75bd9bd194b55601d9b99057e3b46cf1f1c08c2a35f3e28c63391aa913224b",
            "expected.stdout": "906fc049c30c8a781aab5f28a3eb0b82a739f1b831d1526d20fe9732f178349e",
            "manual_two_view.dec": "6666c3aa126ef7207cb94bb6fde46db7a65143197073380b4453aaf255813f8f",
        }
        for name, want_sha in expected_shas.items():
            p = coupled / name
            self.assertTrue(p.is_file(), f"Missing {p}")
            self.assertEqual(_sha256_file(p), want_sha, f"Byte drift in {p}")

        decl_json = json.loads((ROOT / "cicode" / "main" / "relational_cadence.declaration.json").read_text(encoding="utf-8"))
        self.assertEqual(decl_json["declaration_sha256"], EXPECTED_DECL_SHA256)
        self.assertEqual(
            _sha256_file(ROOT / "cicode" / "main" / "relational_cadence.ci"),
            "efadd4ed8141238b1e9c2107b3b7ae5764271d73fc4d3be411b894b9ebdf874c",
        )

        cadence_ci = (ROOT / "manual2" / "cicode" / "cadence" / "cadence_import.ci").read_text(encoding="utf-8")
        self.assertIn(
            f'use declaration aod.main.cadence_ratio from "../../../cicode/main/relational_cadence.ci" sha256 "{EXPECTED_DECL_SHA256}"',
            cadence_ci,
        )

    def test_02_native_dec_compilation_and_stdout_parity_for_coupled_and_cadence_and_nc06(self) -> None:
        aod_root = _resolve_aod_root_optional(ROOT)
        if aod_root is None:
            self.skipTest("Standalone checkout without AOD_ROOT")
        dec_bin = _ensure_dec_bin(ROOT, aod_root)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_p = Path(tmp)
            no_py_path = _build_python_free_path(tmp_p)
            env_no_py = {"PATH": no_py_path, "HOME": str(tmp_p)}

            # 1. Native coupled/example.dec
            c_dir = tmp_p / "coupled"
            c_dir.mkdir()
            for p in (
                ROOT / "manual2" / "dec" / "calculus.dec",
                ROOT / "manual2" / "dec" / "roster_1_118.dec",
                ROOT / "manual2" / "cicode" / "coupled" / "example.dec",
                ROOT / "manual2" / "cicode" / "coupled" / "manual_two_view.dec",
            ):
                shutil.copyfile(p, c_dir / p.name)
            b1 = subprocess.run(
                [str(dec_bin), "build", "-I", str(aod_root), str(c_dir / "example.dec"), "-o", str(c_dir / "example")],
                cwd=c_dir,
                env=env_no_py,
                capture_output=True,
                text=True,
            )
            self.assertEqual(b1.returncode, 0, b1.stderr)
            r1 = subprocess.run([str(c_dir / "example")], cwd=c_dir, env=env_no_py, capture_output=True, text=True)
            self.assertEqual(r1.returncode, 0, r1.stderr)
            self.assertEqual(
                r1.stdout,
                (ROOT / "manual2" / "cicode" / "coupled" / "expected.stdout").read_text(encoding="utf-8"),
            )

            # 2. Native cadence/cadence_import.dec
            cad_dir = tmp_p / "cadence"
            cad_dir.mkdir()
            for p in (
                ROOT / "manual2" / "dec" / "calculus.dec",
                ROOT / "manual2" / "dec" / "roster_1_118.dec",
                ROOT / "manual2" / "cicode" / "cadence" / "cadence_import.dec",
                ROOT / "manual2" / "cicode" / "cadence" / "manual_two_cadence_adapter.dec",
            ):
                shutil.copyfile(p, cad_dir / p.name)
            b2 = subprocess.run(
                [
                    str(dec_bin),
                    "build",
                    "-I",
                    str(aod_root),
                    str(cad_dir / "cadence_import.dec"),
                    "-o",
                    str(cad_dir / "cadence_import"),
                ],
                cwd=cad_dir,
                env=env_no_py,
                capture_output=True,
                text=True,
            )
            self.assertEqual(b2.returncode, 0, b2.stderr)
            r2 = subprocess.run(
                [str(cad_dir / "cadence_import")],
                cwd=cad_dir,
                env=env_no_py,
                capture_output=True,
                text=True,
            )
            self.assertEqual(r2.returncode, 0, r2.stderr)
            exp_cad = (ROOT / "manual2" / "cicode" / "cadence" / "expected.stdout").read_text(encoding="utf-8")
            self.assertEqual(r2.stdout, exp_cad)
            self.assertIn("isotope H A 1 window (1285,5689] ref_returns 1 outer_contacts 1 inner_contacts 6 signed_J 9 burden_C 9 storage_slot 0 status unavailable cadence null", r2.stdout)
            self.assertIn("control swap_h_inner_outer_contacts rejected_channel_spoof", r2.stdout)
            self.assertIn("control strip_h_unavailable_flag rejected_stripped_unavailable_flag", r2.stdout)
            self.assertIn("control altered_reference_window rejected_window_mismatch", r2.stdout)

            # 3. R08 Finding 5 parser & deficit-lift negative controls in nc06
            nc_elf = tmp_p / "nc06"
            b_nc = subprocess.run(
                [
                    str(dec_bin),
                    "build",
                    "-I",
                    str(aod_root),
                    str(ROOT / "manual2" / "dec" / "nc06_invalid_shorthand_or_endothermic_shed.dec"),
                    "-o",
                    str(nc_elf),
                ],
                cwd=ROOT,
                env=env_no_py,
                capture_output=True,
                text=True,
            )
            self.assertEqual(b_nc.returncode, 0, b_nc.stderr)
            for args in (
                [],
                ["even_yro"],
                ["odd_unmarked"],
                ["width_only_deficit"],
                ["two_field_with_l"],
                ["one_field_with_l"],
                ["two_field_zero_b"],
                ["leading_zeros"],
                ["unwitnessed_lift"],
                ["missing_recipient"],
            ):
                rc = subprocess.run([str(nc_elf), *args], cwd=tmp_p, env=env_no_py, capture_output=True).returncode
                self.assertNotEqual(rc, 0, f"nc06 failed to reject mode {args!r}")

    def test_03_rust_cicode_python_absent_aot_jit_and_stale_digest_rejection(self) -> None:
        cicode_bin = _resolve_cicode_bin_optional()
        aod_root = _resolve_aod_root_optional(ROOT)
        if cicode_bin is None or aod_root is None:
            self.skipTest("Rust cicode binary or AOD_ROOT unavailable")
        dec_bin = _ensure_dec_bin(ROOT, aod_root)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_p = Path(tmp)
            no_py_path = _build_python_free_path(tmp_p)
            env_no_py = {"PATH": no_py_path, "HOME": str(tmp_p)}
            self.assertIsNone(shutil.which("python3", path=no_py_path))

            stage = tmp_p / "stage"
            stage.mkdir()
            for p in (
                ROOT / "manual2" / "dec" / "calculus.dec",
                ROOT / "manual2" / "dec" / "roster_1_118.dec",
                ROOT / "manual2" / "cicode" / "coupled" / "manual_two_view.dec",
                ROOT / "manual2" / "cicode" / "cadence" / "manual_two_cadence_adapter.dec",
            ):
                shutil.copyfile(p, stage / p.name)

            # Coupled compile + AOT + JIT under Python-absent PATH
            exp_ci = tmp_p / "expanded.ci"
            out_dec = tmp_p / "example.dec"
            cp1 = subprocess.run(
                [
                    str(cicode_bin),
                    "compile",
                    str(ROOT / "manual2" / "cicode" / "coupled" / "example.ci"),
                    "--compact",
                    "--target",
                    "dec-native-manual",
                    "--expanded-out",
                    str(exp_ci),
                    "-o",
                    str(out_dec),
                ],
                cwd=ROOT,
                env=env_no_py,
                capture_output=True,
                text=True,
            )
            self.assertEqual(cp1.returncode, 0, cp1.stderr)
            self.assertEqual(exp_ci.read_bytes(), (ROOT / "manual2" / "cicode" / "coupled" / "expanded.ci").read_bytes())
            self.assertEqual(out_dec.read_bytes(), (ROOT / "manual2" / "cicode" / "coupled" / "example.dec").read_bytes())

            aot1 = subprocess.run(
                [
                    str(cicode_bin),
                    "run",
                    str(ROOT / "manual2" / "cicode" / "coupled" / "example.ci"),
                    "--backend",
                    "dec-aot",
                    "--dec-bin",
                    str(dec_bin),
                    "-I",
                    str(aod_root),
                    "--stage-dir",
                    str(stage),
                    "--json",
                ],
                cwd=ROOT,
                env=env_no_py,
                capture_output=True,
                text=True,
            )
            self.assertEqual(aot1.returncode, 0, aot1.stderr)
            aot1_doc = json.loads(aot1.stdout)
            self.assertEqual(
                aot1_doc["stdout"],
                (ROOT / "manual2" / "cicode" / "coupled" / "expected.stdout").read_text(encoding="utf-8"),
            )

            jit1 = subprocess.run(
                [
                    str(cicode_bin),
                    "jit",
                    str(ROOT / "manual2" / "cicode" / "coupled" / "example.ci"),
                    "--target",
                    "dec-native-manual",
                    "--dec-bin",
                    str(dec_bin),
                    "-I",
                    str(aod_root),
                    "--stage-dir",
                    str(stage),
                ],
                cwd=ROOT,
                env=env_no_py,
                capture_output=True,
                text=True,
            )
            self.assertEqual(jit1.returncode, 0, jit1.stderr)
            self.assertEqual(
                jit1.stdout,
                (ROOT / "manual2" / "cicode" / "coupled" / "expected.stdout").read_text(encoding="utf-8"),
            )

            # Cadence compile + AOT + JIT under Python-absent PATH
            cad_out = tmp_p / "cadence_import.dec"
            cp2 = subprocess.run(
                [
                    str(cicode_bin),
                    "compile",
                    str(ROOT / "manual2" / "cicode" / "cadence" / "cadence_import.ci"),
                    "--target",
                    "dec-cadence",
                    "-o",
                    str(cad_out),
                ],
                cwd=ROOT,
                env=env_no_py,
                capture_output=True,
                text=True,
            )
            self.assertEqual(cp2.returncode, 0, cp2.stderr)
            self.assertEqual(
                cad_out.read_bytes(),
                (ROOT / "manual2" / "cicode" / "cadence" / "cadence_import.dec").read_bytes(),
            )

            aot2 = subprocess.run(
                [
                    str(cicode_bin),
                    "run",
                    str(ROOT / "manual2" / "cicode" / "cadence" / "cadence_import.ci"),
                    "--backend",
                    "dec-aot",
                    "--dec-bin",
                    str(dec_bin),
                    "-I",
                    str(aod_root),
                    "--stage-dir",
                    str(stage),
                    "--json",
                ],
                cwd=ROOT,
                env=env_no_py,
                capture_output=True,
                text=True,
            )
            self.assertEqual(aot2.returncode, 0, aot2.stderr)
            self.assertEqual(
                json.loads(aot2.stdout)["stdout"],
                (ROOT / "manual2" / "cicode" / "cadence" / "expected.stdout").read_text(encoding="utf-8"),
            )

            jit2 = subprocess.run(
                [
                    str(cicode_bin),
                    "jit",
                    str(ROOT / "manual2" / "cicode" / "cadence" / "cadence_import.ci"),
                    "--target",
                    "dec-cadence",
                    "--dec-bin",
                    str(dec_bin),
                    "-I",
                    str(aod_root),
                    "--stage-dir",
                    str(stage),
                ],
                cwd=ROOT,
                env=env_no_py,
                capture_output=True,
                text=True,
            )
            self.assertEqual(jit2.returncode, 0, jit2.stderr)
            self.assertEqual(
                jit2.stdout,
                (ROOT / "manual2" / "cicode" / "cadence" / "expected.stdout").read_text(encoding="utf-8"),
            )

            # Stale declaration digest rejection control
            stale_dir = tmp_p / "manual2" / "cicode" / "cadence"
            stale_dir.mkdir(parents=True)
            (tmp_p / "cicode").symlink_to(ROOT / "cicode")
            stale_ci = stale_dir / "stale_import.ci"
            orig_ci = (ROOT / "manual2" / "cicode" / "cadence" / "cadence_import.ci").read_text(encoding="utf-8")
            stale_ci.write_text(
                orig_ci.replace(EXPECTED_DECL_SHA256, "0" * 64),
                encoding="utf-8",
            )
            stale_proc = subprocess.run(
                [str(cicode_bin), "compile", str(stale_ci), "--target", "dec-cadence", "-o", str(tmp_p / "bad.dec")],
                cwd=tmp_p,
                env=env_no_py,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(stale_proc.returncode, 0, "Stale declaration SHA-256 unexpectedly compiled!")


if __name__ == "__main__":
    unittest.main()
