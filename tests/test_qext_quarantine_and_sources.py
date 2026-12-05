"""Quarantined Q_ext(nu; T) firewall, AME2020 12-nuclide covariance gate, and heavy target tests."""
from __future__ import annotations

import csv
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
QEXT_DIR = ROOT / "manual2" / "data" / "qext"
HEAVY_DIR = ROOT / "manual2" / "data" / "m1" / "heavy_metals"

FLOAT_LITERAL_RE = re.compile(r"\b\d+\.\d+\b")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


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


class TestQExtQuarantineAndSources(unittest.TestCase):
    def test_pure_math_dec_modules_never_import_syscalls_io_or_qext(self) -> None:
        forbidden_imports = (
            "aod::sys",
            "dec::stdlib::text",
            "stdlib::num::text",
            "dec::stdlib::csv",
            "dec::stdlib::json",
            "qext_quarantine",
        )
        for mod_name in ("roster_1_118.dec", "calculus.dec"):
            mod_path = ROOT / "manual2" / "dec" / mod_name
            self.assertTrue(mod_path.is_file(), f"Missing pure_math module: {mod_path}")
            for lineno, raw_line in enumerate(mod_path.read_text(encoding="utf-8").splitlines(), 1):
                code = raw_line.split("#", 1)[0]
                masked = re.sub(r'"(?:\\.|[^"\\])*"', '""', code)
                self.assertIsNone(FLOAT_LITERAL_RE.search(masked), f"Forbidden float literal in {mod_name}:{lineno}")
                for forbidden in forbidden_imports:
                    self.assertNotIn(forbidden, masked, f"Forbidden import {forbidden!r} in pure_math {mod_name}:{lineno}")

    def test_all_118_primary_anchors_and_raw_source_hashes(self) -> None:
        sources_dir = QEXT_DIR / "sources"
        self.assertEqual(
            _sha256(sources_dir / "ame2020.txt"),
            "e8599c6d7f724fac91934e59f1b9de8fb8f63e820f4b39456b790665ed2a3307",
        )
        self.assertEqual(
            _sha256(sources_dir / "nubase2020.txt"),
            "1585a5eea86c5e17e90307c7e6e786d060049c4039e392a261ff6db977df9859",
        )

        qext_118 = _read_csv(QEXT_DIR / "qext_isotope_anchors_1_118.csv")
        self.assertEqual(len(qext_118), 118)
        for row in qext_118:
            self.assertTrue(row["ame_locator"].startswith("ame2020:L"), f"Unmatched AME2020 on {row['nuclide']}")
            self.assertTrue(row["nubase_locator"].startswith("nubase2020:L"), f"Unmatched NUBASE2020 on {row['nuclide']}")

        prec_by_id = {r["record_id"]: r for r in _read_csv(QEXT_DIR / "qext_precision_records.csv")}
        self.assertEqual(prec_by_id["QEXT-FL298-TARGET"]["scope"], "predicted_target_not_measured")
        yb_prec = prec_by_id["QEXT-YB176-174-398NM"]
        self.assertEqual(
            (yb_prec["x_disp"], yb_prec["u_x"], yb_prec["unit"], yb_prec["src_locator"], yb_prec["round_rule"], yb_prec["scope"]),
            ("-509.98", "0.75", "MHz", "Banerjee_et_al_2003_EPL63_340", "reported_2dp", "quarantined_optical_shift_map_unbound"),
        )
        comp_by_id = {r["isotope_id"]: r for r in _read_csv(QEXT_DIR / "qext_companion_targets.csv")}
        self.assertEqual(comp_by_id["Fl-298"]["ame_mass_excess_kev"], "ABSENT")

    def test_ame2020_heavy_12_covariance_gate_3_adopted_2_held(self) -> None:
        mc = json.loads((HEAVY_DIR / "mass_covariance.json").read_text(encoding="utf-8"))
        self.assertEqual(mc["nuclide_count"], 12)
        self.assertEqual(mc["exact_psd_rank"], 12)
        self.assertFalse(mc["physical_prediction"])

        compat = [n["label"] for n in mc["nuclides"] if n["half_last_digit_compatible"] == 1]
        rejected = [n["label"] for n in mc["nuclides"] if n["half_last_digit_compatible"] == 0]
        self.assertEqual(len(compat), 8)
        self.assertEqual(rejected, ["Yb-171", "Yb-174", "Yb-176", "Po-210"])

        reds = {r["id"]: r for r in mc["reductions"]}
        self.assertEqual(
            mc["adopted_reduction_ids"],
            ["Sn_Pb208", "Delta2n_Pb208_Pb206", "Qalpha_Pu239_to_U235"],
        )
        for aid in mc["adopted_reduction_ids"]:
            r = reds[aid]
            self.assertEqual(r["covariance_adoption_status"], "adopted_published_nano_u_covariance")
            prop = r["producer_propagation"]
            jac = [_rat(x) for x in prop["jacobian"]]
            cov = [[_rat(cell) for cell in row] for row in prop["input_covariance"]]
            quad = sum(jac[i] * cov[i][j] * jac[j] for i in range(len(jac)) for j in range(len(jac)))
            self.assertEqual(quad, _rat(r["variance_nano_u2"]))

        for hid in ("Qalpha_Po210_to_Pb206", "Delta2n_Yb176_Yb174"):
            r = reds[hid]
            self.assertEqual(r["covariance_adoption_status"], "rejected_diagonal_rounding_mismatch")
            self.assertIsNone(r["variance_nano_u2"])
            self.assertIsNone(r["sigma_display_nano_u"])

    def test_heavy_qext_8_observations_null_residuals_and_bi209_contrast(self) -> None:
        fb = json.loads((ROOT / "manual2" / "evidence" / "foundation_binding.json").read_text(encoding="utf-8"))
        cp = json.loads((HEAVY_DIR / "coupled_heavy.json").read_text(encoding="utf-8"))
        self.assertEqual(cp["producer_commit"], "dc1a434c8fc2b7b958e44d7da63277c7856a8d67")
        self.assertEqual(cp["toolchain_aod_commit"], fb["upstream_aod_commit"])
        self.assertEqual(cp["replay_verifier"], "manual2/dec/calculus.dec:m2_verify_coupled_pilots_and_countermodel")

        qext = json.loads((HEAVY_DIR / "qext_observations.json").read_text(encoding="utf-8"))
        self.assertEqual(qext["empirical_residuals_computed"], 0)
        self.assertEqual(qext["frozen_frg_shells_sha256"], _sha256(HEAVY_DIR / "frg_shells.json"))
        self.assertEqual(qext["frozen_coupled_heavy_sha256"], _sha256(HEAVY_DIR / "coupled_heavy.json"))
        obs = qext["qext_heavy_isotope_observations"]
        self.assertEqual(len(obs), 8)

        by_id = {o["observation_id"]: o for o in obs}
        for o in obs:
            self.assertEqual(o["boundary_scope"], "B_ext=Q_ext")
            self.assertIsNone(o["signed_residual"])
            self.assertIn(o["bib_key"], {"banerjee2003yb", "moscatelli1982pb", "kondev2025nds206"})

        # Exact (2F' + 1)-weighted centroid check on Yb-171 398.8 nm doublet
        f32 = _rat(by_id["yb_398nm_171_F3_2_vs_174"]["measured_value_exact"])
        f12 = _rat(by_id["yb_398nm_171_F1_2_vs_174"]["measured_value_exact"])
        cent = _rat(by_id["yb_398nm_171_centroid_vs_174"]["measured_value_exact"])
        self.assertEqual((4 * f32 + 2 * f12) / 6, cent)
        self.assertEqual(cent, Fraction(46989, 50))

        # Bi-209 missing-premise contrast & heavy summary report invariants
        bi = qext["bi209_missing_premise_contrast"]
        self.assertEqual(bi["isotope_id"], "Bi_209")
        self.assertEqual((bi["frg_X_shedding"], bi["frg_open_valence_gates"]), (0, 1))
        self.assertIn("20.1", bi["nubase_half_life_token"])

        rep = json.loads((HEAVY_DIR / "report.json").read_text(encoding="utf-8"))
        self.assertEqual(rep["status"], "PASS_HEAVY_METALS_FRG_AND_SHELLS")
        self.assertEqual(rep["empirical_residuals_computed"], 0)
        self.assertEqual(rep["physical_predictions_executed"], 0)
        self.assertEqual(rep["counts"]["frg_configurations"], 23)
        self.assertEqual(rep["counts"]["ame2020_heavy_nuclides"], 12)
        self.assertEqual(rep["counts"]["ame2020_covariance_adopted_reductions"], 3)
        self.assertEqual(rep["counts"]["qext_quarantined_observations"], 8)
        for fname in ("coupled_heavy.json", "frg_shells.json", "mass_covariance.json", "protocol.json", "qext_observations.json"):
            self.assertEqual(_sha256(HEAVY_DIR / fname), rep["artifact_sha256"][fname], f"Tampered {fname}")


if __name__ == "__main__":
    unittest.main()
