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


EXPECTED_UPSTREAM_AOD_COMMIT = "72877096dbc1b6758283ce70a4255c2279e4f683"
EXPECTED_UPSTREAM_AOD_TREE = "efa4a1d25ab95553a018964a56e0b7bc20c79c36"


def _resolve_aod_root_optional(root: Path) -> Path | None:
    if os.environ.get("AOD_STANDALONE_ONLY", "").strip() == "1":
        return None
    env_aod = os.environ.get("AOD_ROOT", "").strip()
    if env_aod:
        cand = Path(env_aod)
        if not (cand / "dec" / "src" / "dec.dec").is_file():
            raise AssertionError(f"AOD_ROOT={env_aod!r} lacks dec/src/dec.dec")
        return cand.resolve()
    for cand in (
        Path("/tmp/aod-upstream"),
        root.parent / "wt-r04-aod-integrated",
        root.parent / "aod",
    ):
        if (cand / "dec" / "src" / "dec.dec").is_file():
            if (cand / ".git").exists():
                hp = subprocess.run(
                    ["git", "-C", str(cand), "rev-parse", "HEAD"],
                    capture_output=True,
                    text=True,
                )
                if hp.returncode != 0 or hp.stdout.strip() != EXPECTED_UPSTREAM_AOD_COMMIT:
                    continue
            return cand.resolve()
    return None


def _resolve_aod_root(root: Path) -> Path:
    found = _resolve_aod_root_optional(root)
    if found is not None:
        return found
    raise unittest.SkipTest("Standalone checkout (AOD_ROOT unset and no matching sibling rpoyau/aod checkout)")


def _ensure_dec_bin(root: Path, aod_root: Path) -> Path:
    env_bin = os.environ.get("AOD_DEC_BIN")
    if env_bin and Path(env_bin).is_file():
        return Path(env_bin).resolve()
    built = root / "_build" / "bin" / "dec"
    if built.is_file() and os.access(built, os.X_OK):
        return built
    r08_dec = Path("/home/antigravity/rpoyau/r08_swarm_delivery/aod_compiler/dec_r08")
    if r08_dec.is_file() and os.access(r08_dec, os.X_OK):
        return r08_dec.resolve()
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
    raise AssertionError("Self-hosted dec binary not found at AOD_DEC_BIN, _build/bin/dec, r08_swarm_delivery, /tmp/dec-seed-linux-x86_64, or /tmp/dec_bin")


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

        py_in_m2 = sorted(
            p.relative_to(ROOT).as_posix()
            for p in (ROOT / "manual2").rglob("*.py")
        )
        self.assertEqual(
            py_in_m2,
            ["manual2/evidence/applications/metrology_m3_evaluation.py"],
            f"Unexpected .py files inside manual2/: {py_in_m2}",
        )

    def test_02_frozen_upstream_foundation_binding_passes(self) -> None:
        aod_root = _resolve_aod_root_optional(ROOT)
        cmd = [sys.executable, str(ROOT / "scripts" / "verify_foundation_binding.py"), "--check"]
        env = dict(os.environ)
        if aod_root is not None:
            cmd.extend(["--aod-root", str(aod_root), "--require-aod-root"])
        else:
            env.pop("AOD_ROOT", None)
        proc = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["status"], "PASS")
        self.assertEqual(data["upstream_aod_commit"], EXPECTED_UPSTREAM_AOD_COMMIT)
        self.assertEqual(data["expected_upstream_aod_commit"], EXPECTED_UPSTREAM_AOD_COMMIT)
        self.assertEqual(data["expected_upstream_aod_tree"], EXPECTED_UPSTREAM_AOD_TREE)
        self.assertEqual(data["upstream_aod_dec_commit"], "f8a01dd9e990ddb3d8339914828467b16ff2b46f")
        self.assertEqual(data["frozen_main_file_count"], 60)
        self.assertEqual(data["upstream_main_declaration_count"], 2)
        self.assertEqual(
            data["cadence_ratio_declaration_sha256"],
            "ecfa278a6b40717014dd172db7a2d135a9780517d1634687eda81a6921bbba88",
        )
        self.assertGreaterEqual(data["upstream_dec_file_count"], 18)
        if aod_root is not None:
            self.assertTrue(data["upstream_dec_verified"])
            self.assertEqual(data["observed_upstream_aod_commit"], EXPECTED_UPSTREAM_AOD_COMMIT)
            self.assertEqual(data["observed_upstream_aod_tree"], EXPECTED_UPSTREAM_AOD_TREE)

    def test_03_pure_num_dec_audits_and_manual2_engine_double_run_determinism(self) -> None:
        aod_root = _resolve_aod_root(ROOT)
        dec_bin = _ensure_dec_bin(ROOT, aod_root)
        dec_fmt = _ensure_built_dec_target(dec_bin, ROOT, aod_root, aod_root / "dec" / "tools" / "dec_fmt.dec", "dec_fmt")
        dec_audit = _ensure_built_dec_target(dec_bin, ROOT, aod_root, aod_root / "dec" / "tools" / "dec_audit.dec", "dec_audit")
        engine_bin = _ensure_built_dec_target(dec_bin, ROOT, aod_root, ROOT / "manual2" / "dec" / "cli.dec", "manual2-engine")

        dec_files = sorted(ROOT / "manual2" / "dec" / p.name for p in (ROOT / "manual2" / "dec").glob("*.dec"))
        self.assertEqual(len(dec_files), 19)
        cicode_dec_files = sorted((ROOT / "manual2" / "cicode").rglob("*.dec"))
        self.assertEqual(len(cicode_dec_files), 4)
        all_dec_files = dec_files + cicode_dec_files

        fmt_proc = subprocess.run(
            [str(dec_fmt), "check", *[str(p) for p in all_dec_files]],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(fmt_proc.returncode, 0, f"dec_fmt check failed:\n{fmt_proc.stdout}\n{fmt_proc.stderr}")

        for p in all_dec_files:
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

    def test_05_hostile_qext_csv_header_and_cell_mutations_fail_closed(self) -> None:
        import csv
        import hashlib
        import io

        aod_root = _resolve_aod_root(ROOT)
        dec_bin = _ensure_dec_bin(ROOT, aod_root)
        engine_bin = _ensure_built_dec_target(dec_bin, ROOT, aod_root, ROOT / "manual2" / "dec" / "cli.dec", "manual2-engine")

        def _sha256_bytes(data: bytes) -> str:
            return hashlib.sha256(data).hexdigest()

        def _swap_csv_headers(raw_csv: str, col_a: str, col_b: str) -> str:
            lines = raw_csv.splitlines(keepends=True)
            hdr = next(csv.reader([lines[0]]))
            ia = hdr.index(col_a)
            ib = hdr.index(col_b)
            hdr[ia], hdr[ib] = hdr[ib], hdr[ia]
            buf = io.StringIO()
            csv.writer(buf, lineterminator="\n").writerow(hdr)
            return buf.getvalue() + "".join(lines[1:])

        def _mutate_csv_cell(raw_csv: str, key_col: str, key_val: str, target_col: str, new_val: str) -> str:
            reader = csv.reader(io.StringIO(raw_csv))
            hdr = next(reader)
            ki = hdr.index(key_col)
            ti = hdr.index(target_col)
            rows = list(reader)
            mutated = False
            for r in rows:
                if r[ki] == key_val:
                    self.assertNotEqual(r[ti], new_val)
                    r[ti] = new_val
                    mutated = True
            self.assertTrue(mutated, f"Row {key_col}={key_val!r} not found")
            buf = io.StringIO()
            writer = csv.writer(buf, lineterminator="\n")
            writer.writerow(hdr)
            writer.writerows(rows)
            return buf.getvalue()

        def _make_workspace(
            case_dir: Path,
            qext_overrides: dict[str, str] | None = None,
            heavy_overrides: dict[str, dict] | None = None,
            app_overrides: dict[str, str] | None = None,
        ) -> Path:
            ws = case_dir / "ws"
            (ws / "manual2" / "data" / "qext").mkdir(parents=True, exist_ok=True)
            (ws / "manual2" / "data" / "m1" / "heavy_metals").mkdir(parents=True, exist_ok=True)
            (ws / "manual2" / "data" / "m1" / "applications").mkdir(parents=True, exist_ok=True)
            (ws / "typst").symlink_to(ROOT / "typst")
            (ws / "cicode").symlink_to(ROOT / "cicode")
            (ws / "manual2" / "dec").symlink_to(ROOT / "manual2" / "dec")
            (ws / "manual2" / "evidence").symlink_to(ROOT / "manual2" / "evidence")
            (ws / "manual2" / "data" / "qext" / "sources").symlink_to(ROOT / "manual2" / "data" / "qext" / "sources")

            for p in (ROOT / "manual2" / "data" / "m1").glob("*.csv"):
                (ws / "manual2" / "data" / "m1" / p.name).symlink_to(p)

            a_ovr = app_overrides or {}
            for p in (ROOT / "manual2" / "data" / "m1" / "applications").iterdir():
                dst = ws / "manual2" / "data" / "m1" / "applications" / p.name
                if p.name in a_ovr:
                    dst.write_text(a_ovr[p.name], encoding="utf-8")
                else:
                    dst.symlink_to(p)

            rep_obj = json.loads((ROOT / "manual2" / "data" / "m1" / "matter1_engine_report.json").read_text(encoding="utf-8"))

            q_ovr = qext_overrides or {}
            for qname in ("qext_isotope_anchors_1_118.csv", "qext_companion_targets.csv", "qext_precision_records.csv"):
                dst = ws / "manual2" / "data" / "qext" / qname
                if qname in q_ovr:
                    raw_b = q_ovr[qname].encode("utf-8")
                    dst.write_bytes(raw_b)
                    rep_obj["generated_csv_sha256"][f"manual2/data/qext/{qname}"] = _sha256_bytes(raw_b)
                else:
                    dst.symlink_to(ROOT / "manual2" / "data" / "qext" / qname)

            h_ovr = dict(heavy_overrides or {})
            hm_bytes: dict[str, bytes] = {}
            for hname in ("protocol.json", "frg_shells.json", "coupled_heavy.json", "mass_covariance.json", "qext_observations.json"):
                if hname in h_ovr:
                    hm_bytes[hname] = (json.dumps(h_ovr[hname], indent=2, sort_keys=True) + "\n").encode("utf-8")
                else:
                    hm_bytes[hname] = (ROOT / "manual2" / "data" / "m1" / "heavy_metals" / hname).read_bytes()

            if "frg_shells.json" in h_ovr or "coupled_heavy.json" in h_ovr or "qext_observations.json" in h_ovr:
                qo_obj = json.loads(hm_bytes["qext_observations.json"].decode("utf-8"))
                qo_obj["frozen_frg_shells_sha256"] = _sha256_bytes(hm_bytes["frg_shells.json"])
                qo_obj["frozen_coupled_heavy_sha256"] = _sha256_bytes(hm_bytes["coupled_heavy.json"])
                hm_bytes["qext_observations.json"] = (json.dumps(qo_obj, indent=2, sort_keys=True) + "\n").encode("utf-8")

            hm_rep_obj = json.loads((ROOT / "manual2" / "data" / "m1" / "heavy_metals" / "report.json").read_text(encoding="utf-8"))
            if h_ovr:
                for hname, hb in hm_bytes.items():
                    hm_rep_obj["artifact_sha256"][hname] = _sha256_bytes(hb)
            hm_bytes["report.json"] = (
                (json.dumps(hm_rep_obj, indent=2, sort_keys=True) + "\n").encode("utf-8")
                if h_ovr
                else (ROOT / "manual2" / "data" / "m1" / "heavy_metals" / "report.json").read_bytes()
            )

            for hname, hb in hm_bytes.items():
                (ws / "manual2" / "data" / "m1" / "heavy_metals" / hname).write_bytes(hb)
                rep_obj["heavy_metals_json_sha256"][hname] = _sha256_bytes(hb)

            (ws / "manual2" / "data" / "m1" / "matter1_engine_report.json").write_text(
                json.dumps(rep_obj, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            return ws

        def _run_check_data(ws: Path, out_report: Path) -> subprocess.CompletedProcess[str]:
            return subprocess.run(
                [
                    str(engine_bin),
                    "--root",
                    str(ws),
                    "--aod-root",
                    str(aod_root),
                    "--check-data",
                    "--report",
                    str(out_report),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )

        prec_orig = (ROOT / "manual2" / "data" / "qext" / "qext_precision_records.csv").read_text(encoding="utf-8")
        comp_orig = (ROOT / "manual2" / "data" / "qext" / "qext_companion_targets.csv").read_text(encoding="utf-8")
        anc_orig = (ROOT / "manual2" / "data" / "qext" / "qext_isotope_anchors_1_118.csv").read_text(encoding="utf-8")
        cov_reg_orig = (ROOT / "manual2" / "data" / "m1" / "applications" / "elements_1_118_coverage_register.csv").read_text(encoding="utf-8")
        coup_orig = json.loads((ROOT / "manual2" / "data" / "m1" / "heavy_metals" / "coupled_heavy.json").read_text(encoding="utf-8"))

        with tempfile.TemporaryDirectory() as tmp:
            tmp_p = Path(tmp)
            clean_ws = _make_workspace(tmp_p / "clean")
            clean_proc = _run_check_data(clean_ws, tmp_p / "build" / "clean.json")
            self.assertEqual(clean_proc.returncode, 0, f"Baseline symlinked workspace must pass:\n{clean_proc.stderr}")

            coup_mut = json.loads(json.dumps(coup_orig))
            coup_mut["cases"][0]["outer_commit"] += 1

            hostile_cases: list[tuple[str, dict[str, str], dict[str, dict], dict[str, str]]] = [
                (
                    "swap_prec_x_disp_unit",
                    {"qext_precision_records.csv": _swap_csv_headers(prec_orig, "x_disp", "unit")},
                    {},
                    {},
                ),
                (
                    "swap_comp_mass_binding_headers",
                    {"qext_companion_targets.csv": _swap_csv_headers(comp_orig, "ame_mass_excess_kev", "ame_binding_per_a_kev")},
                    {},
                    {},
                ),
                (
                    "mutate_prec_unit_hz_to_kev",
                    {"qext_precision_records.csv": _mutate_csv_cell(prec_orig, "record_id", "QEXT-H1-HFS", "unit", "keV")},
                    {},
                    {},
                ),
                (
                    "swap_anc_ame_nubase_locator_headers",
                    {"qext_isotope_anchors_1_118.csv": _swap_csv_headers(anc_orig, "ame_locator", "nubase_locator")},
                    {},
                    {},
                ),
                (
                    "mutate_coupled_heavy_outer_commit",
                    {},
                    {"coupled_heavy.json": coup_mut},
                    {},
                ),
                (
                    "duplicate_z_in_coverage_register",
                    {},
                    {},
                    {"elements_1_118_coverage_register.csv": _mutate_csv_cell(cov_reg_orig, "z", "2", "z", "1")},
                ),
            ]

            for name, q_ovr, h_ovr, a_ovr in hostile_cases:
                ws = _make_workspace(tmp_p / name, qext_overrides=q_ovr, heavy_overrides=h_ovr, app_overrides=a_ovr)
                proc = _run_check_data(ws, tmp_p / "build" / f"{name}.json")
                self.assertNotEqual(proc.returncode, 0, f"Hostile mutation {name} unexpectedly passed --check-data!")

            zf_ws = _make_workspace(tmp_p / "zf_float_in_report")
            bad_rep = json.loads((zf_ws / "manual2" / "data" / "m1" / "matter1_engine_report.json").read_text(encoding="utf-8"))
            bad_rep["injected_float"] = 1.25
            (zf_ws / "manual2" / "data" / "m1" / "matter1_engine_report.json").write_text(
                json.dumps(bad_rep, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            zf_proc = subprocess.run(
                [
                    str(engine_bin),
                    "--root",
                    str(zf_ws),
                    "--aod-root",
                    str(aod_root),
                    "--check-zero-float",
                    "--report",
                    str(tmp_p / "build" / "zf_bad.json"),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(zf_proc.returncode, 0, "Injected float in matter1_engine_report.json passed --check-zero-float!")

    def test_06_foundation_binding_same_tree_different_commit_and_declaration_tamper(self) -> None:
        import shutil

        with tempfile.TemporaryDirectory() as tmp:
            tmp_p = Path(tmp)

            # (a) Local hand-edit to cicode/main/relational_cadence.ci MUST fail --check
            tampered_root = tmp_p / "tampered_vol2"
            tampered_root.mkdir()
            for item in ("CANONICAL_VERSION.txt", "refs.bib", "typst", "figures_jpg", "manual2"):
                (tampered_root / item).symlink_to(ROOT / item)
            (tampered_root / "cicode" / "main").mkdir(parents=True)
            shutil.copyfile(
                ROOT / "cicode" / "main" / "relational_cadence.declaration.json",
                tampered_root / "cicode" / "main" / "relational_cadence.declaration.json",
            )
            (tampered_root / "cicode" / "main" / "relational_cadence.ci").write_text(
                (ROOT / "cicode" / "main" / "relational_cadence.ci").read_text(encoding="utf-8") + "\n# local edit\n",
                encoding="utf-8",
            )
            env_clean = dict(os.environ)
            env_clean.pop("AOD_ROOT", None)
            tamper_proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "verify_foundation_binding.py"),
                    "--root",
                    str(tampered_root),
                    "--check",
                ],
                cwd=ROOT,
                env=env_clean,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(tamper_proc.returncode, 0, "Hand-edited relational_cadence.ci unexpectedly passed!")

            aod_root = _resolve_aod_root_optional(ROOT)
            if aod_root is None:
                return

            # (b) Exported tree (no .git) records checkout_kind="exported_tree" and observed_upstream_aod_commit=None
            exported = tmp_p / "exported_aod"
            exported.mkdir()
            for sub in ("CANONICAL_VERSION.txt", "refs.bib", "typst", "figures_jpg", "cicode", "dec"):
                (exported / sub).symlink_to(aod_root / sub)
            exp_proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "verify_foundation_binding.py"),
                    "--check",
                    "--aod-root",
                    str(exported),
                ],
                cwd=ROOT,
                env=env_clean,
                capture_output=True,
                text=True,
            )
            self.assertEqual(exp_proc.returncode, 0, exp_proc.stderr)
            exp_json = json.loads(exp_proc.stdout)
            self.assertEqual(exp_json["checkout_kind"], "exported_tree")
            self.assertIsNone(exp_json["observed_upstream_aod_commit"])
            self.assertIsNone(exp_json["observed_upstream_aod_tree"])
            self.assertEqual(exp_json["expected_upstream_aod_commit"], EXPECTED_UPSTREAM_AOD_COMMIT)

            # (c) Same-tree-different-commit control: identical tree SHA but synthetic commit SHA MUST fail closed by default!
            rebound = tmp_p / "rebound_aod"
            subprocess.run(["git", "clone", "--shared", "--no-checkout", str(aod_root), str(rebound)], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(rebound), "checkout", "--quiet", EXPECTED_UPSTREAM_AOD_COMMIT], check=True)
            git_env = {
                **env_clean,
                "GIT_AUTHOR_NAME": "Control",
                "GIT_AUTHOR_EMAIL": "control@example.org",
                "GIT_AUTHOR_DATE": "2026-12-06T00:00:00Z",
                "GIT_COMMITTER_NAME": "Control",
                "GIT_COMMITTER_EMAIL": "control@example.org",
                "GIT_COMMITTER_DATE": "2026-12-06T00:00:00Z",
            }
            new_sha = subprocess.run(
                ["git", "-C", str(rebound), "commit-tree", EXPECTED_UPSTREAM_AOD_TREE, "-m", "same-tree rebound control"],
                env=git_env,
                capture_output=True,
                text=True,
                check=True,
            ).stdout.strip()
            self.assertNotEqual(new_sha, EXPECTED_UPSTREAM_AOD_COMMIT)
            subprocess.run(["git", "-C", str(rebound), "checkout", "--quiet", new_sha], check=True)

            reb_fail = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "verify_foundation_binding.py"),
                    "--check",
                    "--aod-root",
                    str(rebound),
                ],
                cwd=ROOT,
                env=env_clean,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(reb_fail.returncode, 0, "Same-tree-different-commit must fail closed without explicit flag!")

            reb_allow = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "verify_foundation_binding.py"),
                    "--check",
                    "--aod-root",
                    str(rebound),
                    "--allow-exported-or-rebound-commit",
                ],
                cwd=ROOT,
                env=env_clean,
                capture_output=True,
                text=True,
            )
            self.assertEqual(reb_allow.returncode, 0, reb_allow.stderr)
            reb_json = json.loads(reb_allow.stdout)
            self.assertEqual(reb_json["expected_upstream_aod_commit"], EXPECTED_UPSTREAM_AOD_COMMIT)
            self.assertEqual(reb_json["observed_upstream_aod_commit"], new_sha)
            self.assertEqual(reb_json["observed_upstream_aod_tree"], EXPECTED_UPSTREAM_AOD_TREE)


if __name__ == "__main__":
    unittest.main()
