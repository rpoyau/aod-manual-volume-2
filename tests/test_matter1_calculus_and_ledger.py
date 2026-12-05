"""Exact CSV & JSON scientific invariant checks for Manual Volume II (safe under python3 and python3 -O, zero manual2.engine imports)."""
from __future__ import annotations

import csv
from fractions import Fraction
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
M1_DIR = ROOT / "manual2" / "data" / "m1"
HEAVY_DIR = M1_DIR / "heavy_metals"


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _rat(pair_or_str: list[str] | str) -> Fraction:
    if isinstance(pair_or_str, list):
        return Fraction(int(pair_or_str[0]), int(pair_or_str[1]))
    if "/" in pair_or_str:
        n, d = pair_or_str.split("/", 1)
        return Fraction(int(n), int(d))
    return Fraction(int(pair_or_str), 1)


class TestMatter1CalculusAndLedger(unittest.TestCase):
    def test_primitives_and_bare_beats(self) -> None:
        prim = {r["clause"]: r for r in _read_csv(M1_DIR / "primitives_support_table.csv")}
        self.assertEqual((int(prim["1:2"]["pi_support"]), int(prim["1:2"]["rd_single_hinge"])), (4, 9))
        self.assertEqual((int(prim["3:3"]["pi_support"]), int(prim["3:3"]["rd_single_hinge"])), (30, 61))
        self.assertEqual((int(prim["3:4"]["pi_support"]), int(prim["3:4"]["rd_single_hinge"])), (68, 137))
        self.assertEqual(int(prim["3:4"]["c6_pressure_sup"]) - int(prim["3:3"]["c6_pressure_sup"]), 6)

        base_34_12 = Fraction(137, 137 - 9) - Fraction(137, 137 + 9)
        base_33_12 = Fraction(61, 61 - 9) - Fraction(61, 61 + 9)
        self.assertEqual(base_34_12, Fraction(1233, 9344))
        self.assertEqual(base_33_12, Fraction(549, 1820))

    def test_dual_shell_capacity_identities(self) -> None:
        tiers = _read_csv(M1_DIR / "shell_tier_architecture.csv")
        self.assertEqual([int(r["native_2n2"]) for r in tiers], [2, 8, 18, 32, 50, 72, 98])
        active_caps = [int(r["active_table_cap"].rstrip("*")) for r in tiers]
        self.assertEqual(active_caps, [2, 8, 18, 32, 32, 18, 8])
        self.assertEqual(sum(active_caps), 118)
        self.assertEqual(int(tiers[-1]["cumulative_active_z"]), 118)

        coord0 = _read_csv(M1_DIR / "coord0_enclosure_ladder.csv")
        self.assertEqual([int(r["gamma_m"]) for r in coord0], [6, 14, 24, 36, 50, 66, 84, 104, 126])
        self.assertEqual(int(coord0[-1]["gamma_m"]) - 118, 8)

    def test_all_118_primary_anchors_parity_and_ceiling_spikes(self) -> None:
        rows = _read_csv(M1_DIR / "elements_1_118_primary_ledger.csv")
        self.assertEqual(len(rows), 118)

        period_total = sum(
            len(_read_csv(M1_DIR / name))
            for name in (
                "elements_period_p1_p3.csv",
                "elements_period_p4_p5.csv",
                "elements_period_p6.csv",
                "elements_period_p7.csv",
            )
        )
        self.assertEqual(period_total, 118)

        by_z = {int(r["z"]): r for r in rows}
        self.assertEqual(list(sorted(by_z)), list(range(1, 119)))

        even_cnt = sum(1 for r in rows if int(r["n_34"]) % 2 == 0)
        odd_cnt = sum(1 for r in rows if int(r["n_34"]) % 2 == 1)
        self.assertEqual((even_cnt, odd_cnt), (92, 26))

        self.assertEqual(by_z[1]["inventory_tuple"], "(1,0,1)")
        self.assertEqual(by_z[2]["inventory_tuple"], "(2,2,2)")
        self.assertEqual(by_z[26]["inventory_tuple"], "(26,30,26)")
        self.assertEqual(int(by_z[26]["x_shedding_frg"]), 0)
        self.assertEqual(by_z[55]["parity_3tuple"], "(1,0,1)")
        self.assertEqual(by_z[70]["frg_screening"], "1/35")
        self.assertEqual(int(by_z[70]["delta_close_frg"]), -192)
        self.assertEqual(int(by_z[82]["delta_close_frg"]), -132)
        self.assertEqual(by_z[84]["inventory_tuple"], "(84,126,84)")
        self.assertEqual(int(by_z[84]["x_shedding_frg"]), 342)
        self.assertEqual(int(by_z[104]["x_shedding_frg"]), 390)
        self.assertEqual(by_z[114]["inventory_tuple"], "(114,175,114)")
        self.assertEqual(by_z[118]["inventory_tuple"], "(118,176,118)")
        self.assertEqual(by_z[118]["outer_seat_frac"], "14/22")

        shed_zs = [int(r["z"]) for r in rows if int(r["x_shedding_frg"]) > 0]
        self.assertEqual(shed_zs, [14, 24, 36, 50, 66, 84, 104])

        for r in rows:
            dc = int(r["delta_close_frg"])
            xs = int(r["x_shedding_frg"])
            self.assertEqual(xs, max(0, dc))

    def test_companions_and_reaction_conservation(self) -> None:
        comp = {r["isotope_id"]: r for r in _read_csv(M1_DIR / "companion_and_target_isotopes.csv")}
        self.assertEqual(len(comp), 10)
        self.assertIn("Po-209", comp)
        self.assertIn("Fl-298", comp)
        self.assertEqual(comp["Yb-171"]["hyperfine_34_contrast"], "1233/327040")
        self.assertEqual(comp["Pb-207"]["hyperfine_34_contrast"], "3699/383104")
        self.assertEqual(comp["Fl-298"]["record_role"], "predicted_spherical_target")

        rxns = _read_csv(M1_DIR / "nuclear_reaction_balances.csv")
        self.assertEqual(len(rxns), 8)
        for rxn in rxns:
            self.assertEqual(rxn["residual_tuple"], "(0,0,0)")

        frg_show = _read_csv(M1_DIR / "frg_heavy_and_superheavy_shells.csv")
        self.assertEqual(len(frg_show), 14)

    def test_heavy_frg_23_rows_operativity_reos_and_coupled_collisions(self) -> None:
        frg = json.loads((HEAVY_DIR / "frg_shells.json").read_text(encoding="utf-8"))
        self.assertEqual(frg["isotope_count"], 23)
        self.assertEqual(len(frg["isotopes"]), 23)
        self.assertEqual(frg["all_rg8_identities_exact"], 1)
        self.assertEqual(frg["all_frg_operativity_active"], 1)

        by_id = {x["id"]: x for x in frg["isotopes"]}
        for x in frg["isotopes"]:
            self.assertEqual(x["frg_operativity_Op"], 1)
            self.assertEqual(x["single_edge_operativity_Op"], 1)
            t0 = _rat(x["T_val_independent"])
            cx = _rat(x["C_val_cross_return"])
            tx = _rat(x["T_val_recurrent"])
            self.assertEqual((tx - t0) - cx, 0)

        # 4 distinct FRG regimes including Pb_231_overload_control
        self.assertEqual(by_id["Po_210"]["regime"], "CEILING_SATURATED_EXPOSE_TOP_SHEDDING")
        self.assertEqual((by_id["Po_210"]["X_shedding"], by_id["Po_210"]["exposed_outer_rung"]), (342, 7))
        self.assertEqual(by_id["Po_210"]["matter1_ledger_join"]["delta_a_from_ledger_reference"], 0)
        self.assertEqual(by_id["Rf_267"]["regime"], "CEILING_SATURATED_EXPOSE_TOP_SHEDDING")
        self.assertEqual((by_id["Rf_267"]["X_shedding"], by_id["Rf_267"]["exposed_outer_rung"]), (390, 8))
        self.assertEqual(by_id["Pb_231_overload_control"]["regime"], "CORE_34_EXCESS_OVERLOAD_OPEN_VALENCE")
        self.assertEqual(
            (
                by_id["Pb_231_overload_control"]["open_valence_gates"],
                by_id["Pb_231_overload_control"]["X_shedding"],
                by_id["Pb_231_overload_control"]["expose_top_triggered"],
            ),
            (2, 6, 0),
        )

        # U-238 & Pu-239 static U = 12721 collision vs FRG separation
        self.assertEqual(by_id["U_238"]["support_sum_U"], 12721)
        self.assertEqual(by_id["Pu_239"]["support_sum_U"], 12721)
        self.assertEqual(_rat(by_id["U_238"]["T_val_recurrent"]), Fraction(2484, 29))
        self.assertEqual(_rat(by_id["Pu_239"]["T_val_recurrent"]), Fraction(2970, 29))

        # Even-even Yb-176 - Yb-174 co-beat shift 102/7129823
        ee = {a["pair_id"]: a for a in frg["even_even_core_audits"]}
        self.assertEqual(_rat(ee["Yb_176_minus_Yb_174"]["conditional_core_co_beat_shift"]), Fraction(102, 7129823))

        # Fixed-inventory single-control REOS audits
        reos = {a["audit_id"]: _rat(a["reos_lambda_a"]) for a in frg["single_control_reos_audits"]}
        self.assertEqual(reos["Xe_132_fixed_inventory_enclosure_step"], Fraction(1, 72))
        self.assertEqual(reos["Yb_174_fixed_inventory_enclosure_step"], Fraction(1, 90))
        self.assertEqual(reos["Pb_208_fixed_inventory_enclosure_step"], Fraction(2, 45))
        self.assertEqual(reos["Po_210_fixed_inventory_enclosure_step"], Fraction(1, 20))

        # 5 neutral-atom alpha stoichiometry chains + passivity replay
        self.assertEqual(len(frg["alpha_stoichiometry_audits"]), 5)
        for ch in frg["alpha_stoichiometry_audits"]:
            self.assertEqual(ch["atomic_species_balance_residual"], [0, 0, 0])
            self.assertEqual(ch["nuclear_balance_residual"], [0, 0])
        self.assertEqual(frg["passivity_audit"]["byte_for_byte_identical"], 1)
        self.assertEqual(
            frg["passivity_audit"]["committed_edges_trace_on_sha256"],
            frg["passivity_audit"]["committed_edges_trace_off_sha256"],
        )

        # 5 coupled heavy preparations & Po-210 / Pb-206 (250, 268) scalar collision
        coup = json.loads((HEAVY_DIR / "coupled_heavy.json").read_text(encoding="utf-8"))
        self.assertEqual(len(coup["cases"]), 5)
        c_by_lbl = {c["label"]: c for c in coup["cases"]}
        for c in coup["cases"]:
            self.assertEqual(c["node_divergence_sum"], 0)
        self.assertEqual(
            (c_by_lbl["Po210-neutral"]["signed_current_J"], c_by_lbl["Po210-neutral"]["accumulated_burden_C"]),
            (250, 268),
        )
        self.assertEqual(
            (c_by_lbl["Pb206-neutral"]["signed_current_J"], c_by_lbl["Pb206-neutral"]["accumulated_burden_C"]),
            (250, 268),
        )
        self.assertNotEqual(c_by_lbl["Po210-neutral"]["outward_occurrences_B"], c_by_lbl["Pb206-neutral"]["outward_occurrences_B"])
        self.assertNotEqual(c_by_lbl["Po210-neutral"]["outer_commit"], c_by_lbl["Pb206-neutral"]["outer_commit"])
        self.assertNotEqual(c_by_lbl["Po210-neutral"]["trajectory_sha256"], c_by_lbl["Pb206-neutral"]["trajectory_sha256"])

        xe_ctrl = coup["xe132_two_round_causal_controls"]
        self.assertEqual((xe_ctrl["baseline_outer_commit"], xe_ctrl["feedback_off_outer_commit"]), (167275, 129737))
        self.assertEqual(xe_ctrl["passive_observer_trajectory_equal"], 1)
        self.assertEqual(xe_ctrl["passive_observer_rng_equal"], 1)

    def test_shorthand_and_contact_fusion_ladder(self) -> None:
        coord0 = _read_csv(M1_DIR / "coord0_enclosure_ladder.csv")
        self.assertEqual(len(coord0), 9)
        for r in coord0:
            m = int(r["group_m"])
            l_win = int(r["enclosure_L"])
            self.assertEqual(l_win, 2 * m)
            self.assertEqual((int(r["four_step_c"]), int(r["four_step_r"])), divmod(l_win, 4))
            self.assertEqual(int(r["dimon_P_D"]), 3 * min(9, l_win))
            self.assertEqual(int(r["dimon_Q_D"]), 3 * max(0, 9 - l_win))
            self.assertEqual(r["filled_shared_core"], f"{m};{m};0:{l_win}")
        self.assertEqual([int(r["dimon_Q_D"]) for r in coord0], [9, 3, 0, 0, 0, 0, 0, 0, 0])

        elems = {int(r["z"]): r for r in _read_csv(M1_DIR / "elements_1_118_primary_ledger.csv")}
        self.assertEqual((elems[1]["shorthand_compact"], elems[1]["shorthand_full"]), ("1", "1;0;1:6"))
        self.assertEqual((elems[2]["shorthand_compact"], elems[2]["shorthand_full"]), ("2;2", "2;2;2:6"))
        self.assertEqual((elems[6]["shorthand_compact"], elems[6]["shorthand_full"]), ("6;6", "6;6;6:6"))
        self.assertEqual((elems[8]["shorthand_compact"], elems[8]["shorthand_full"]), ("8;8", "8;8;8:8"))
        self.assertEqual((elems[16]["shorthand_compact"], elems[16]["shorthand_full"]), ("16;16", "16;16;16:10"))
        self.assertEqual((elems[26]["shorthand_compact"], elems[26]["shorthand_full"]), ("26;30", "26;30;26:12"))
        self.assertEqual((elems[84]["shorthand_compact"], elems[84]["shorthand_full"]), ("84;126", "84;126;84:18"))
        self.assertEqual((elems[118]["shorthand_compact"], elems[118]["shorthand_full"]), ("118;176", "118;176;118:22"))

        comp = {r["isotope_id"]: r for r in _read_csv(M1_DIR / "companion_and_target_isotopes.csv")}
        self.assertEqual(comp["H-2"]["shorthand_compact"], "1;1")
        self.assertEqual(comp["Po-209"]["shorthand_compact"], "84;125")
        self.assertEqual(comp["Fl-298"]["shorthand_compact"], "114;184")

        fus = _read_csv(M1_DIR / "contact_fusion_ladder.csv")
        self.assertEqual(len(fus), 15)
        by_rung = {r["rung_id"]: r for r in fus}
        for r in fus:
            pi_f = int(r["Pi_F_hat"])
            h_mu = int(r["H_mu"])
            pi_g = int(r["Pi_G_hat"])
            rd_fuse = int(r["RD_fuse"])
            self.assertEqual(h_mu, 1)
            self.assertEqual(rd_fuse, pi_f + h_mu + pi_g)
            s_res = int(r["S_residual"])
            x_sh = int(r["X_shedding"])
            self.assertEqual(s_res, int(r["P_D_rung"]) - int(r["C_close_rung"]))
            self.assertEqual(x_sh, max(0, s_res))

        lifts = [r["rung_id"] for r in fus if r["exoshedding_lift"] != "none"]
        self.assertEqual(lifts, ["F07_LiftHexonToOcton", "F11_LiftOctonToDecon", "F14_LiftDeconToC12Peak"])
        self.assertEqual(by_rung["F07_LiftHexonToOcton"]["exoshedding_lift"], "C_6->C_8")
        self.assertEqual(by_rung["F11_LiftOctonToDecon"]["exoshedding_lift"], "C_8->C_10")
        self.assertEqual(by_rung["F14_LiftDeconToC12Peak"]["exoshedding_lift"], "C_10->C_12")
        self.assertEqual((int(by_rung["F04_UnpinnedBerylliumSplit"]["S_residual"]), int(by_rung["F04_UnpinnedBerylliumSplit"]["X_shedding"])), (-6, 0))
        self.assertEqual((int(by_rung["F05_PinCurlBeryllium9"]["S_residual"]), int(by_rung["F05_PinCurlBeryllium9"]["X_shedding"])), (6, 6))
        self.assertEqual((int(by_rung["F14_LiftDeconToC12Peak"]["RD_fuse"]), int(by_rung["F14_LiftDeconToC12Peak"]["S_residual"])), (545, 6))
        self.assertEqual((int(by_rung["F15_PostPeakEndoDeficit"]["RD_fuse"]), int(by_rung["F15_PostPeakEndoDeficit"]["S_residual"]), int(by_rung["F15_PostPeakEndoDeficit"]["X_shedding"])), (697, -12, 0))


if __name__ == "__main__":
    unittest.main()

