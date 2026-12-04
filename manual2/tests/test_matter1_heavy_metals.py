"""Tests and hostile controls for Manual Volume II heavy-metal FRG, Awareness,
coupled heavy preparations, stoichiometric alpha balances, AME2020 covariance
gate, and quarantined Q_ext heavy-isotope observations.
"""
from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "manual2/scripts"))
import matter1_heavy_metals as heavy
from manual2.tests.foundation_fixture import copy_foundation_receipts


def file_digests(folder: Path) -> dict[str, str]:
    return {
        p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    }


class HeavyMetalFrgAndShellTests(unittest.TestCase):
    def test_persisted_heavy_metals_artifacts_and_zero_float_policy(self) -> None:
        folder = ROOT / heavy.DATA
        before = file_digests(folder)
        normal = subprocess.run(
            [sys.executable, "-B", str(ROOT / "manual2/scripts/verify_matter1_heavy_metals.py"), "--fast-no-coupled"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        optimized = subprocess.run(
            [sys.executable, "-B", "-O", str(ROOT / "manual2/scripts/verify_matter1_heavy_metals.py"), "--fast-no-coupled"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(normal.returncode, 0, normal.stderr + normal.stdout)
        self.assertEqual(optimized.returncode, 0, optimized.stderr + optimized.stdout)
        rec_norm = json.loads(normal.stdout)
        rec_opt = json.loads(optimized.stdout)
        self.assertEqual(rec_norm, rec_opt)
        self.assertEqual(rec_norm["status"], "PASS_HEAVY_METALS_FRG_AND_SHELLS")
        self.assertEqual(rec_norm["physical_predictions_executed"], 0)
        self.assertEqual(rec_norm["empirical_residuals_computed"], 0)
        self.assertEqual(rec_norm["rg12_value_map_status"], "unbound")
        self.assertEqual(rec_norm["native_heavy_admission"], "not_established")
        for name in heavy.PREDICTION_OUTPUTS + heavy.COMPARISON_OUTPUTS:
            doc = heavy.read_json(folder / name)
            heavy.require_no_floats(doc)
        self.assertEqual(file_digests(folder), before)

    def test_rc052_canonical_heavy_metal_exact_rational_parity(self) -> None:
        frg = heavy.read_json(ROOT / heavy.DATA / "frg_shells.json")
        by_id = {row["id"]: row for row in frg["isotopes"]}
        self.assertEqual(frg["all_rg8_identities_exact"], 1)
        self.assertEqual(frg["all_frg_operativity_active"], 1)
        self.assertEqual(frg["passivity_audit"]["byte_for_byte_identical"], 1)

        # Canonical RC-052 exact rational invariants
        self.assertEqual(by_id["Xe_132"]["T_val_independent"], ["1458", "1"])
        self.assertEqual(by_id["Xe_132"]["T_val_recurrent"], ["1404", "25"])
        self.assertEqual(by_id["Xe_132"]["frg_screening_ratio"], ["26", "675"])
        self.assertEqual(by_id["Xe_132"]["valence_S1_S2_duad"], ["39", "77"])

        for yb_id in ("Yb_171", "Yb_174", "Yb_176"):
            self.assertEqual(by_id[yb_id]["T_val_independent"], ["1890", "1"])
            self.assertEqual(by_id[yb_id]["T_val_recurrent"], ["54", "1"])
            self.assertEqual(by_id[yb_id]["frg_screening_ratio"], ["1", "35"])
            self.assertEqual(by_id[yb_id]["valence_S1_S2_duad"], ["1", "2"])
        self.assertEqual(by_id["Yb_171"]["unpaired_34_hyperfine_contrast"], ["1233", "327040"])
        self.assertEqual(by_id["Yb_174"]["unpaired_34_hyperfine_contrast"], ["0", "1"])
        self.assertEqual(by_id["Yb_176"]["unpaired_34_hyperfine_contrast"], ["0", "1"])

        ee_by_id = {row["pair_id"]: row for row in frg["even_even_core_audits"]}
        self.assertEqual(ee_by_id["Yb_176_minus_Yb_174"]["conditional_core_co_beat_shift"], ["102", "7129823"])
        self.assertIsNone(ee_by_id["Yb_176_minus_Yb_174"]["signed_residual"])

        for pb_id in ("Pb_206", "Pb_207", "Pb_208"):
            self.assertEqual(by_id[pb_id]["T_val_independent"], ["2214", "1"])
            self.assertEqual(by_id[pb_id]["T_val_recurrent"], ["162", "1"])
            self.assertEqual(by_id[pb_id]["frg_screening_ratio"], ["3", "41"])
            self.assertEqual(by_id[pb_id]["valence_S1_S2_duad"], ["9", "14"])
            self.assertEqual(by_id[pb_id]["X_shedding"], 0)
        self.assertEqual(by_id["Pb_207"]["unpaired_34_hyperfine_contrast"], ["3699", "383104"])

        self.assertEqual(by_id["Po_210"]["T_val_independent"], ["2268", "1"])
        self.assertEqual(by_id["Po_210"]["T_val_recurrent"], ["180", "1"])
        self.assertEqual(by_id["Po_210"]["frg_screening_ratio"], ["5", "63"])
        self.assertEqual(by_id["Po_210"]["X_shedding"], 342)
        self.assertEqual(by_id["Po_210"]["expose_top_triggered"], 1)
        self.assertEqual(by_id["Po_210"]["exposed_outer_rung"], 7)

        # Extended C_20 / C_22 heavy-metal ledger joins & group boundaries
        self.assertEqual(by_id["Pu_239"]["outer_enclosure_L"], 20)
        self.assertEqual(by_id["Pu_239"]["outer_seats_s"], 10)
        self.assertEqual(by_id["Rf_267"]["X_shedding"], 390)
        self.assertEqual(by_id["Rf_267"]["expose_top_triggered"], 1)
        self.assertEqual(by_id["Rf_267"]["exposed_outer_rung"], 8)
        self.assertEqual(by_id["Og_294"]["outer_enclosure_L"], 22)
        self.assertEqual(by_id["Og_294"]["outer_seats_s"], 14)
        for row in frg["isotopes"]:
            self.assertEqual(row["matter1_ledger_join"]["exact_68_delta_a_shift_verified"], 1)

    def test_four_regimes_and_open_valence_overload_vs_ceiling_expose(self) -> None:
        frg = heavy.read_json(ROOT / heavy.DATA / "frg_shells.json")
        by_id = {row["id"]: row for row in frg["isotopes"]}
        regimes = {row["regime"] for row in frg["isotopes"]}
        self.assertEqual(
            regimes,
            {
                "FRG_STABILIZED_PAIRED_CLOCK_SHELL",
                "FRG_STABILIZED_UNPAIRED_34_HYPERFINE",
                "CORE_34_EXCESS_OVERLOAD_OPEN_VALENCE",
                "CEILING_SATURATED_EXPOSE_TOP_SHEDDING",
            },
        )
        ctrl = by_id["Pb_231_overload_control"]
        self.assertEqual(ctrl["open_valence_gates"], 2)
        self.assertEqual(ctrl["X_shedding"], 6)
        self.assertEqual(ctrl["expose_top_triggered"], 0)
        self.assertEqual(ctrl["exposed_outer_rung"], 0)
        self.assertEqual(ctrl["regime"], "CORE_34_EXCESS_OVERLOAD_OPEN_VALENCE")

    def test_single_edge_operativity_and_reos_vs_cross_species_separation(self) -> None:
        frg = heavy.read_json(ROOT / heavy.DATA / "frg_shells.json")
        reos_by_id = {row["audit_id"]: row for row in frg["single_control_reos_audits"]}
        self.assertEqual(reos_by_id["Xe_132_fixed_inventory_enclosure_step"]["reos_lambda_a"], ["1", "72"])
        self.assertEqual(reos_by_id["Yb_174_fixed_inventory_enclosure_step"]["reos_lambda_a"], ["1", "90"])
        self.assertEqual(reos_by_id["Pb_208_fixed_inventory_enclosure_step"]["reos_lambda_a"], ["2", "45"])
        self.assertEqual(reos_by_id["Po_210_fixed_inventory_enclosure_step"]["reos_lambda_a"], ["1", "20"])
        self.assertEqual(reos_by_id["Po_210_fixed_inventory_enclosure_step"]["shedding_reos_lambda_a"], ["171", "1"])
        for row in frg["single_control_reos_audits"]:
            self.assertEqual(row["comparison_kind"], "single_control_occupancy_model_reos")
        for row in frg["cross_species_finite_differences"]:
            self.assertEqual(row["comparison_kind"], "descriptive_cross_species_finite_difference")

    def test_za_verified_catalog_join_rejects_swapped_and_duplicate_isotopes(self) -> None:
        proto = heavy.default_protocol(ROOT)
        # Control 1: Po-212 inventory supplied under Po_210 ID
        bad_po = deepcopy(proto)
        for item in bad_po["isotopes"]:
            if item["id"] == "Po_210":
                item["n_34"] = 128
                item["coord0_seat_decl"] = "0|-::84:212:0:18<18:0:18::18>"
        with self.assertRaisesRegex(ValueError, "requires mass A=210"):
            heavy.evaluate_frg_shells(bad_po)

        # Control 2: Pb-208 inventory supplied under Pb_206 ID
        bad_pb = deepcopy(proto)
        bad_pb["isotopes"] = [x for x in bad_pb["isotopes"] if x["id"] != "Pb_208"]
        for item in bad_pb["isotopes"]:
            if item["id"] == "Pb_206":
                item["n_34"] = 126
                item["coord0_seat_decl"] = "0|-::82:208:0:18<16:0:16::18>"
        with self.assertRaisesRegex(ValueError, "requires mass A=206"):
            heavy.evaluate_frg_shells(bad_pb)

        # Control 3: Duplicate (Z, A) inventory under an unnumbered alias ID
        dup_za = deepcopy(proto)
        dup_za["isotopes"].append(
            {
                "id": "Po_alias",
                "coord0_seat_decl": "0|-::84:210:0:18<18:0:18::18>",
                "n_33": 84,
                "n_34": 126,
                "n_12": 84,
                "role": "alias",
            }
        )
        with self.assertRaisesRegex(ValueError, "duplicate \\(Z=84, A=210\\)"):
            heavy.evaluate_frg_shells(dup_za)

        # Control 4: Swapped (Z, A) injected directly into Q_ext join
        frg = heavy.read_json(ROOT / heavy.DATA / "frg_shells.json")
        coup = heavy.read_json(ROOT / heavy.DATA / "coupled_heavy.json")
        bad_frg = deepcopy(frg)
        for item in bad_frg["isotopes"]:
            if item["id"] == "Po_210":
                item["A"] = 212
        with self.assertRaisesRegex(ValueError, "requires mass A=210"):
            heavy.build_qext_observations(bad_frg, coup, root=ROOT)

    def test_stoichiometric_alpha_chains_and_missing_boundary_dimon_rejection(self) -> None:
        frg = heavy.read_json(ROOT / heavy.DATA / "frg_shells.json")
        chains = {row["chain_id"]: row for row in frg["alpha_stoichiometry_audits"]}
        self.assertEqual(
            set(chains),
            {"Po210_to_Pb206", "Ra226_to_Rn222", "Pu239_to_U235", "Og294_to_Lv290", "Lv290_to_Fl286"},
        )
        for row in chains.values():
            self.assertEqual(row["nuclear_balance_residual"], [0, 0])
            self.assertEqual(row["atomic_species_balance_residual"], [0, 0, 0])
            self.assertEqual(row["boundary_shed_dimon_carriers"]["species_tuple"], [0, 0, 2])
            self.assertEqual(row["dynamical_decay_trace_witnessed"], 0)
            self.assertEqual(
                row["half_life_ensemble_map_status"],
                "UNBOUND_SINGLE_ATOM_SURPLUS_DOES_NOT_FIX_DECAY_RATE",
            )
        bad_proto = heavy.default_protocol(ROOT)
        bad_proto["stoichiometry_chains"] = [{"id": "bad_po_pb208", "parent_id": "Po_210", "daughter_id": "Pb_208"}]
        with self.assertRaisesRegex(ValueError, "stoichiometry residual non-zero"):
            heavy.evaluate_frg_shells(bad_proto)

    def test_coupled_heavy_trajectories_scalar_collision_and_causal_controls(self) -> None:
        coup = heavy.read_json(ROOT / heavy.DATA / "coupled_heavy.json")
        by_lbl = {row["label"]: row for row in coup["cases"]}
        for row in coup["cases"]:
            self.assertEqual(row["node_divergence_sum"], 0)
            self.assertTrue(bool(row["nonzero_channel_divergences"]))
            self.assertIsNone(row["physical_frequency_hz"])
            self.assertIsNone(row["physical_half_life_seconds"])
            self.assertEqual(row["empirical_inputs_read"], [])
        self.assertEqual(by_lbl["Po210-neutral"]["signed_current_J"], by_lbl["Pb206-neutral"]["signed_current_J"])
        self.assertEqual(by_lbl["Po210-neutral"]["accumulated_burden_C"], by_lbl["Pb206-neutral"]["accumulated_burden_C"])
        self.assertNotEqual(by_lbl["Po210-neutral"]["outward_occurrences_B"], by_lbl["Pb206-neutral"]["outward_occurrences_B"])
        self.assertNotEqual(by_lbl["Po210-neutral"]["outer_commit"], by_lbl["Pb206-neutral"]["outer_commit"])
        self.assertNotEqual(by_lbl["Po210-neutral"]["trajectory_sha256"], by_lbl["Pb206-neutral"]["trajectory_sha256"])

        ctrl = coup["xe132_two_round_causal_controls"]
        self.assertEqual(ctrl["same_round_0_prefix"], 1)
        self.assertEqual(ctrl["checkpoint_round_1_restored_equal"], 1)
        self.assertEqual(ctrl["passive_observer_trajectory_equal"], 1)
        self.assertEqual(ctrl["passive_observer_rng_equal"], 1)
        self.assertNotEqual(ctrl["baseline_outer_commit"], ctrl["feedback_off_outer_commit"])

    def test_ame2020_heavy_covariance_gate_adopts_compatible_and_holds_mismatched(self) -> None:
        mcov = heavy.read_json(ROOT / heavy.DATA / "mass_covariance.json")
        self.assertEqual(mcov["nuclide_count"], 12)
        self.assertEqual(mcov["exact_psd_rank"], 12)
        self.assertEqual(
            mcov["adopted_reduction_ids"],
            ["Sn_Pb208", "Delta2n_Pb208_Pb206", "Qalpha_Pu239_to_U235"],
        )
        by_id = {row["id"]: row for row in mcov["reductions"]}
        for rid in ("Sn_Pb208", "Delta2n_Pb208_Pb206", "Qalpha_Pu239_to_U235"):
            self.assertEqual(by_id[rid]["covariance_adoption_status"], "adopted_published_nano_u_covariance")
            self.assertIsNotNone(by_id[rid]["variance_nano_u2"])
            self.assertGreater(Fraction(by_id[rid]["variance_nano_u2"]), 0)
        for rid, expected_failed in (
            ("Qalpha_Po210_to_Pb206", ["Po-210"]),
            ("Delta2n_Yb176_Yb174", ["Yb-174", "Yb-176"]),
        ):
            self.assertEqual(by_id[rid]["covariance_adoption_status"], "rejected_diagonal_rounding_mismatch")
            self.assertEqual(by_id[rid]["failed_diagonal_nuclides"], expected_failed)
            self.assertIsNone(by_id[rid]["variance_nano_u2"])

    def test_qext_quarantine_yb171_centroid_bi209_contrast_and_tamper_rejection(self) -> None:
        qext = heavy.read_json(ROOT / heavy.DATA / "qext_observations.json")
        obs_by_id = {row["observation_id"]: row for row in qext["qext_heavy_isotope_observations"]}
        f32 = heavy.parse_pair(obs_by_id["yb_398nm_171_F3_2_vs_174"]["measured_value_exact"], name="f32")
        f12 = heavy.parse_pair(obs_by_id["yb_398nm_171_F1_2_vs_174"]["measured_value_exact"], name="f12")
        cent = heavy.parse_pair(obs_by_id["yb_398nm_171_centroid_vs_174"]["measured_value_exact"], name="cent")
        self.assertEqual((Fraction(2, 1) * f32 + f12) / Fraction(3, 1), cent)
        self.assertEqual(cent, Fraction(93978, 100))
        # Swapping F'=3/2 and F'=1/2 violates the (2F'+1)-weighted centroid
        self.assertNotEqual((Fraction(2, 1) * f12 + f32) / Fraction(3, 1), cent)

        self.assertEqual(qext["bi209_missing_premise_contrast"]["frg_X_shedding"], 0)
        self.assertIn("Ey", qext["bi209_missing_premise_contrast"]["nubase_half_life_token"])
        for row in qext["qext_heavy_isotope_observations"]:
            self.assertIsNone(row["signed_residual"])
            self.assertEqual(row["comparison_status"], "MEASUREMENT_AVAILABLE_RESIDUAL_UNCOMPUTED")

        # Disposable tamper check: promoting a residual to 0 must be rejected without rewriting files
        with tempfile.TemporaryDirectory() as tmpdir:
            clone = Path(tmpdir)
            for rel in (
                "manual2/scripts",
                "manual2/data/m1/heavy_metals",
                "manual2/data/m1/isotopes/sources",
                "manual2/data/m1/properties/sources",
                "manual2/vendor/aod_producer",
            ):
                shutil.copytree(ROOT / rel, clone / rel, dirs_exist_ok=True)
            shutil.copy2(
                ROOT / "manual2/data/m1/matter1_elements_1_118_ledger.csv",
                clone / "manual2/data/m1/matter1_elements_1_118_ledger.csv",
            )
            copy_foundation_receipts(ROOT, clone)
            foundation = json.loads((ROOT / "manual2/evidence/foundation-source.json").read_text(encoding="utf-8"))
            shutil.copy2(
                ROOT / "manual2/evidence/foundation-source.json",
                clone / "manual2/evidence/foundation-source.json",
            )
            for fname in foundation["files"]:
                dest = clone / fname
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / fname, dest)

            target = clone / "manual2/data/m1/heavy_metals/qext_observations.json"
            tampered = json.loads(target.read_text(encoding="utf-8"))
            tampered["qext_heavy_isotope_observations"][0]["signed_residual"] = ["0", "1"]
            target.write_text(json.dumps(tampered, indent=2) + "\n", encoding="utf-8")
            before_tamper = file_digests(clone / "manual2/data/m1/heavy_metals")
            with self.assertRaisesRegex(ValueError, "qext_observations.json differs"):
                heavy.verify(clone, replay_coupled=False)
            self.assertEqual(file_digests(clone / "manual2/data/m1/heavy_metals"), before_tamper)


if __name__ == "__main__":
    unittest.main()
