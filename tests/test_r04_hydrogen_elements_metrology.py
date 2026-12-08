"""R04 tests for HYDROGEN case records, ELEMENTS Z=1..118 cohort reconciliation, and METROLOGY M3 S3 maps."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


class TestR04HydrogenElementsMetrology(unittest.TestCase):
    def test_01_frozen_ledgers_untouched(self) -> None:
        prim_sha = hashlib.sha256(
            (ROOT / "manual2" / "data" / "m1" / "elements_1_118_primary_ledger.csv").read_bytes()
        ).hexdigest()
        comp_sha = hashlib.sha256(
            (ROOT / "manual2" / "data" / "m1" / "companion_and_target_isotopes.csv").read_bytes()
        ).hexdigest()
        self.assertEqual(prim_sha, "94c8735360f1b2ced1a33c0ca7a4e3008e6db134bf07606fa31b72b9959e6a3f")
        self.assertEqual(comp_sha, "fa4766d7c1578826ee30bdc2e3234b6edfc297c382bcf97128d3ee05cd78a273")

    def test_02_elements_1_118_reconciliation_and_negative_controls(self) -> None:
        proc = subprocess.run(
            [
                sys.executable,
                "-B",
                str(ROOT / "scripts" / "reconcile_elements_1_118.py"),
                "--check",
                "--run-negative-controls",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, f"reconcile_elements_1_118.py failed:\n{proc.stdout}\n{proc.stderr}")
        rep = json.loads(proc.stdout)
        self.assertEqual(rep["status"], "PASS")
        self.assertEqual(rep["deduplicated_union"]["declared_denominator"], 405)
        self.assertEqual(rep["deduplicated_union"]["executed"], 172)
        self.assertIn("duplicate_z_rejected", rep["negative_controls"])
        self.assertIn("missing_z_rejected", rep["negative_controls"])
        self.assertIn("replicate_inflated_denominator_rejected", rep["negative_controls"])

        cov_json = json.loads(
            (ROOT / "manual2" / "data" / "m1" / "applications" / "cohort_summary.json").read_text(encoding="utf-8")
        )
        du = cov_json["deduplicated_union"]
        self.assertEqual(du["declared_denominator"], 405)
        self.assertEqual(du["prepared"], 405)
        self.assertEqual(du["executed"], 172)
        self.assertEqual(du["reproducible"], 172)
        self.assertEqual(du["physically_admitted"], 0)
        self.assertEqual(du["state_matched_comparison"], 0)
        self.assertEqual(du["reviewed"], 175)
        self.assertEqual(cov_json["overlap_reconciliation"]["shared_case_key_count"], 2)
        self.assertEqual(cov_json["overlap_reconciliation"]["unique_1round_light_setups_z1_to_z3"], 10)
        self.assertEqual(
            cov_json["overlap_reconciliation"]["unique_za_nuclide_identities_across_ledgers_and_heavy_frg"],
            133,
        )

        with (ROOT / "manual2" / "data" / "m1" / "applications" / "elements_1_118_coverage_register.csv").open(
            encoding="utf-8", newline=""
        ) as fh:
            rows = list(csv.DictReader(fh))
        self.assertEqual(len(rows), 118)
        self.assertEqual([int(r["z"]) for r in rows], list(range(1, 119)))
        stbl_count = sum(1 for r in rows if r["nubase_half_life_token"] == "stbl")
        self.assertEqual(stbl_count, 77)

    def test_03_hydrogen_and_z1_z3_six_block_case_records(self) -> None:
        doc = json.loads(
            (ROOT / "manual2" / "evidence" / "applications" / "hydrogen_and_z1_z3_case_records.json").read_text(
                encoding="utf-8"
            )
        )
        req_blocks = {
            "preparation",
            "native_observation",
            "admission",
            "ensemble",
            "measurement_comparison",
            "missingness",
        }
        by_id = {c["case_id"]: c for c in doc["cases"]}
        for cid, exp_cad in (
            ("1H-neutral-free-run", None),
            ("2H-neutral-free-run", "1/7"),
            ("3H-neutral-free-run", "1/10"),
        ):
            self.assertIn(cid, by_id)
            rec = by_id[cid]
            self.assertTrue(req_blocks.issubset(rec.keys()), f"Missing record block in {cid}")
            self.assertEqual(rec["native_observation"]["inter_return_cadence"], exp_cad)
            if exp_cad is None:
                self.assertEqual(rec["missingness"]["inter_return_cadence_reason"], "single_return_in_window")
            self.assertEqual(rec["missingness"]["missing_premise"], "unparameterized_raw_atomic_driver_missing")
            self.assertEqual(rec["missingness"]["comparison_missing_premise"], "spin_multiplet_map_unbound")
            self.assertIsNone(rec["measurement_comparison"]["signed_residual"])
            self.assertIsNone(rec["measurement_comparison"]["standard_uncertainty"])

        for handoff_id in (
            "4He-neutral-handoff",
            "7Li-neutral-handoff",
            "1H-bare-pilot",
            "4He-bare-pilot",
            "7Li-bare-pilot",
        ):
            self.assertIn(handoff_id, by_id)
            self.assertTrue(req_blocks.issubset(by_id[handoff_id].keys()))

        pc = doc["paired_cancellation_2r_to_3r_control"]
        self.assertEqual(pc["after_round_2_J"], 0)
        self.assertEqual(pc["after_round_2_C"], 18)
        self.assertEqual(pc["after_round_2_scheduled_outer_commit"], 10022)
        self.assertEqual(pc["round_3_scheduled_outer_commit_memoryless_to_retained"], [14355, 14904])
        self.assertEqual(pc["exact_shift_ticks"], 549)

        ch = doc["swapped_33_12_chamber_control"]
        self.assertEqual(ch["provenance"], "DeclaredSandboxNotS3Authenticated")
        self.assertEqual(ch["runs"]["open_24t_seat_a"]["trace_on_off_byte_identical"], 1)
        self.assertEqual(ch["runs"]["open_24t_seat_b_swapped_supports"]["projected_edge_stream_equals_seat_a"], 1)
        self.assertEqual(ch["runs"]["open_24t_seat_b_swapped_supports"]["complete_state_digest_differs_from_seat_a"], 1)

    def test_04_metrology_m3_evaluation_and_quarantine(self) -> None:
        proc = subprocess.run(
            [
                sys.executable,
                "-B",
                str(ROOT / "manual2" / "evidence" / "applications" / "metrology_m3_evaluation.py"),
                "--check",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, f"metrology_m3_evaluation.py failed:\n{proc.stdout}\n{proc.stderr}")

        syn = json.loads(
            (ROOT / "manual2" / "evidence" / "applications" / "metrology_m3_synthetic_control.json").read_text(
                encoding="utf-8"
            )
        )
        pos = syn["correlated_result"]
        self.assertEqual(pos["state"], "evaluated")
        self.assertEqual(pos["mapped_frequency_hz"], "150")
        self.assertEqual(pos["signed_residual_hz"], "1")
        self.assertEqual(pos["variance_hz2"], "7/4")
        self.assertEqual(syn["independent_reference_control"]["variance_hz2"], "13/4")

        rep = json.loads(
            (ROOT / "manual2" / "evidence" / "applications" / "metrology_m3_evaluation_report.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(rep["status"], "PASS")
        self.assertTrue(rep["s3_quarantine_enforced"])
        self.assertTrue(rep["native_freeze"]["native_freeze_verified"])
        self.assertTrue(rep["negative_controls"]["target_substitution_in_native_input_caught"])

        iso = json.loads(
            (ROOT / "manual2" / "evidence" / "applications" / "metrology_m3_isotopes_sidecar.json").read_text(
                encoding="utf-8"
            )
        )
        for entry in iso["isotope_observation_maps"]:
            om = entry["observation_map"]
            self.assertEqual(om["state"], "withheld")
            self.assertIsNone(om["signed_residual"])
            self.assertIsNone(om["standard_uncertainty"])
            self.assertEqual(om["reason"], "spin_multiplet_and_apparatus_gain_map_unbound")
            self.assertTrue(entry["s3"])
            self.assertTrue(entry["native_freeze_verified_before_target_read"])

        cm = iso["falsified_common_gain_countermodel"]
        self.assertEqual(cm["lambda_invariant_predicted_ratios"]["D_over_H"], "3/22")
        self.assertEqual(cm["lambda_invariant_predicted_ratios"]["T_over_H"], "3/35")
        self.assertEqual(cm["disposition"], "counterexample")

    def test_markov_downstream_isotope_parity_witness(self) -> None:
        import os
        import shutil
        import tempfile

        env_cached = dict(os.environ)
        env_cached.pop("AOD_ROOT", None)
        cmd = [sys.executable, "-B", str(ROOT / "scripts" / "verify_markov_isotope_parity.py"), "--check"]
        proc = subprocess.run(cmd, cwd=ROOT, env=env_cached, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, f"verify_markov_isotope_parity.py failed:\n{proc.stdout}\n{proc.stderr}")
        cached_status = json.loads(proc.stdout)
        self.assertEqual(cached_status, {"live_verified": False, "status": "PASS"})

        wit = json.loads(
            (ROOT / "manual2" / "evidence" / "applications" / "markov_isotope_parity_witness.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(wit["status"], "PASS")
        self.assertEqual(wit["contract"], "aod.markov.fixture.v1")
        self.assertEqual(
            wit["native_raw_28rows_sha256"],
            "d9c09bda85f173a45e0c7854eb10f0352e992b82e2e950a8fffea3ccf6e5c92e",
        )
        self.assertTrue(wit["native_probe_elf_present"])
        self.assertEqual(wit["matched_isotopes"]["current/1H"]["variance"], "81")
        self.assertEqual(wit["matched_isotopes"]["current/2H"]["variance"], "3802")
        self.assertEqual(wit["matched_isotopes"]["current/3H"]["variance"], "22571")
        self.assertTrue(wit["negative_control"]["rejected"])

        with tempfile.TemporaryDirectory() as tmp:
            tmp_p = Path(tmp)
            # (a) Explicit empty --aod-root MUST fail closed with nonzero exit
            empty_aod = tmp_p / "empty_aod"
            empty_aod.mkdir()
            bad_proc = subprocess.run(
                [*cmd, "--aod-root", str(empty_aod)],
                cwd=ROOT,
                env=env_cached,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(bad_proc.returncode, 0, "Empty --aod-root must exit nonzero!")

            # (b) When upstream aod_root + dec binary are available, mutating a single emitted native bin
            # MUST fail live --check even when committed markov_isotope_parity_witness.json on disk is untouched!
            from tests.test_publication_and_parity import _ensure_dec_bin, _resolve_aod_root_optional

            aod_root = _resolve_aod_root_optional(ROOT)
            if aod_root is not None and (aod_root / "markov" / "__init__.py").is_file():
                dec_bin = _ensure_dec_bin(ROOT, aod_root)
                env_live = {**env_cached, "AOD_DEC_BIN": str(dec_bin)}
                live_ok = subprocess.run(
                    [*cmd, "--aod-root", str(aod_root)],
                    cwd=ROOT,
                    env=env_live,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(live_ok.returncode, 0, f"Live parity check failed:\n{live_ok.stderr}")
                self.assertEqual(json.loads(live_ok.stdout), {"live_verified": True, "status": "PASS"})

                # Mutate calculus.dec inside a copy of ROOT while symlinking untouched witness & evidence
                mut_ws = tmp_p / "mut_ws"
                (mut_ws / "manual2" / "dec").mkdir(parents=True)
                (mut_ws / "manual2" / "evidence").symlink_to(ROOT / "manual2" / "evidence")
                shutil.copyfile(ROOT / "manual2" / "dec" / "roster_1_118.dec", mut_ws / "manual2" / "dec" / "roster_1_118.dec")
                calc_txt = (ROOT / "manual2" / "dec" / "calculus.dec").read_text(encoding="utf-8")
                target_stmt = "        fin_st.signed_j,\n"
                self.assertIn(target_stmt, calc_txt)
                mut_calc_txt = calc_txt.replace(
                    target_stmt,
                    "        fin_st.signed_j + select((a_mass == 1) and (fin_st.signed_j < 0), -2, 0),\n",
                    1,
                )
                self.assertNotEqual(mut_calc_txt, calc_txt)
                (mut_ws / "manual2" / "dec" / "calculus.dec").write_text(mut_calc_txt, encoding="utf-8")

                mut_proc = subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        str(ROOT / "scripts" / "verify_markov_isotope_parity.py"),
                        "--root",
                        str(mut_ws),
                        "--check",
                        "--aod-root",
                        str(aod_root),
                    ],
                    cwd=ROOT,
                    env=env_live,
                    capture_output=True,
                    text=True,
                )
                self.assertNotEqual(
                    mut_proc.returncode,
                    0,
                    "Mutated native D.E.C. bin must fail live --check even when committed witness JSON is untouched!",
                )


if __name__ == "__main__":
    unittest.main()
