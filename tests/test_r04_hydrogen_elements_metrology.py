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
        self.assertEqual(prim_sha, "0342115e393ff95d63f30f02d04dbeeba9c316ae430dde08b4116955f3c1e9ba")
        self.assertEqual(comp_sha, "3b6c4e062e7831d2d95e8b723ce4f81c6e060e650cf68200d237f0e628ab27b5")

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
        cmd = [sys.executable, "-B", str(ROOT / "scripts" / "verify_markov_isotope_parity.py"), "--check"]
        proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, f"verify_markov_isotope_parity.py failed:\n{proc.stdout}\n{proc.stderr}")
        wit = json.loads(
            (ROOT / "manual2" / "evidence" / "applications" / "markov_isotope_parity_witness.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(wit["status"], "PASS")
        self.assertEqual(wit["contract"], "aod.markov.fixture.v1")
        self.assertEqual(wit["matched_isotopes"]["current/1H"]["variance"], "81")
        self.assertEqual(wit["matched_isotopes"]["current/2H"]["variance"], "3802")
        self.assertEqual(wit["matched_isotopes"]["current/3H"]["variance"], "22571")
        self.assertTrue(wit["negative_control"]["rejected"])


if __name__ == "__main__":
    unittest.main()
