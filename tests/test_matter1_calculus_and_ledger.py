"""Exact calculus, 118-element ledger, and hostile zero-float tests (safe under python3 and python3 -O)."""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from manual2.engine.calculus import (  # noqa: E402
    BASE_33_12_CONTRAST,
    BASE_34_12_CONTRAST,
    compute_companion_ledger,
    compute_coord0_ladder,
    compute_elements_1_118,
    compute_frg_showcase_rows,
    compute_primitives_table,
    compute_reaction_balances,
    compute_shell_tier_table,
    coord0_gamma_m,
)
from manual2.engine.verify_matter1 import (  # noqa: E402
    check_zero_float_in_python_dir,
    generate_all_payloads,
)


class TestMatter1CalculusAndLedger(unittest.TestCase):
    def test_primitives_and_bare_beats(self) -> None:
        prim = {r["clause"]: r for r in compute_primitives_table()}
        self.assertEqual((prim["1:2"]["pi_support"], prim["1:2"]["rd_single_hinge"]), (4, 9))
        self.assertEqual((prim["3:3"]["pi_support"], prim["3:3"]["rd_single_hinge"]), (30, 61))
        self.assertEqual((prim["3:4"]["pi_support"], prim["3:4"]["rd_single_hinge"]), (68, 137))
        self.assertEqual(prim["3:4"]["c6_pressure_sup"] - prim["3:3"]["c6_pressure_sup"], 6)
        self.assertEqual(BASE_34_12_CONTRAST, Fraction(1233, 9344))
        self.assertEqual(BASE_33_12_CONTRAST, Fraction(549, 1820))

    def test_dual_shell_capacity_identities(self) -> None:
        tiers = compute_shell_tier_table()
        self.assertEqual([r["native_2n2"] for r in tiers], [2, 8, 18, 32, 50, 72, 98])
        self.assertEqual([r["active_cap_int"] for r in tiers], [2, 8, 18, 32, 32, 18, 8])
        self.assertEqual(tiers[-1]["cumulative_active_z"], 118)

        coord0 = compute_coord0_ladder(11)
        self.assertEqual([r["gamma_m"] for r in coord0], [6, 14, 24, 36, 50, 66, 84, 104, 126])
        self.assertEqual(coord0_gamma_m(11) - 118, 8)

    def test_all_118_primary_anchors_and_rc052_continuity(self) -> None:
        rows = compute_elements_1_118()
        self.assertEqual(len(rows), 118)
        by_z = {r["z"]: r for r in rows}

        # Key structural anchors across Periods 1..7
        self.assertEqual(by_z[1]["inventory_tuple"], "(1,0,1)")
        self.assertEqual(by_z[1]["parity_3tuple"], "(1,0,1)")
        self.assertEqual(by_z[2]["inventory_tuple"], "(2,2,2)")
        self.assertEqual(by_z[4]["n34_parity"], "Odd (5)")
        self.assertEqual(by_z[6]["inventory_tuple"], "(6,6,6)")
        self.assertEqual(by_z[7]["parity_3tuple"], "(1,1,1)")
        self.assertEqual(by_z[26]["inventory_tuple"], "(26,30,26)")
        self.assertEqual(by_z[26]["x_shedding_frg"], 0)
        self.assertEqual(by_z[43]["parity_3tuple"], "(1,1,1)")
        self.assertEqual(by_z[50]["outer_seat_frac"], "14/14")
        self.assertEqual(by_z[55]["parity_3tuple"], "(1,0,1)")
        self.assertEqual(by_z[70]["frg_screening"], "1/35")
        self.assertEqual(by_z[70]["delta_close_frg"], -192)
        self.assertEqual(by_z[82]["delta_close_frg"], -132)
        self.assertEqual(by_z[84]["inventory_tuple"], "(84,126,84)")
        self.assertEqual(by_z[84]["x_shedding_frg"], 342)
        self.assertEqual(by_z[104]["x_shedding_frg"], 390)
        self.assertEqual(by_z[114]["inventory_tuple"], "(114,175,114)")
        self.assertEqual(by_z[118]["inventory_tuple"], "(118,176,118)")
        self.assertEqual(by_z[118]["outer_seat_frac"], "14/22")

        # Exactly 7 Coord-0 ceiling-saturation shedding spikes (m=4..10: Z=14,24,36,50,66,84,104)
        shed_zs = [r["z"] for r in rows if r["x_shedding_frg"] > 0]
        self.assertEqual(shed_zs, [14, 24, 36, 50, 66, 84, 104])

        # Negative delta_close is never misread as positive shedding
        for r in rows:
            if r["delta_close_frg"] <= 0:
                self.assertEqual(r["x_shedding_frg"], 0)
            else:
                self.assertEqual(r["x_shedding_frg"], r["delta_close_frg"])

    def test_companions_and_reaction_conservation(self) -> None:
        comp = {r["isotope_id"]: r for r in compute_companion_ledger()}
        self.assertIn("Po-209", comp)
        self.assertIn("Fl-298", comp)
        self.assertEqual(comp["Yb-171"]["hyperfine_34_contrast"], "1233/327040")
        self.assertEqual(comp["Pb-207"]["hyperfine_34_contrast"], "3699/383104")
        self.assertEqual(comp["Fl-298"]["record_role"], "predicted_spherical_target")

        rxns = compute_reaction_balances()
        self.assertEqual(len(rxns), 8)
        for rxn in rxns:
            self.assertEqual(rxn["residual_tuple"], "(0,0,0)")

        frg = compute_frg_showcase_rows()
        self.assertEqual(len(frg), 14)

    def test_zero_float_scanner_and_hostile_rejection(self) -> None:
        checked = check_zero_float_in_python_dir(ROOT / "manual2" / "engine")
        self.assertGreaterEqual(len(checked), 4)

        with tempfile.TemporaryDirectory() as tmp:
            bad_dir = Path(tmp)
            (bad_dir / "bad_float.py").write_text("x = 1.25\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                check_zero_float_in_python_dir(bad_dir)

            (bad_dir / "bad_float.py").write_text("import math\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                check_zero_float_in_python_dir(bad_dir)

    def test_committed_manifests_match_fresh_generation_byte_for_byte(self) -> None:
        files, _ = generate_all_payloads(ROOT)
        for rel, expected in files.items():
            actual = (ROOT / rel).read_bytes()
            self.assertEqual(actual, expected, f"Committed manifest out of sync: {rel}")


if __name__ == "__main__":
    unittest.main()
