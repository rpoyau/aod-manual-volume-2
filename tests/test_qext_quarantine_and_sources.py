"""Quarantined Q_ext(nu; T) firewall, source hash, and hold-gate tests."""
from __future__ import annotations

import ast
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from manual2.engine.qext_quarantine import build_qext_tables  # noqa: E402


class TestQExtQuarantineAndSources(unittest.TestCase):
    def test_native_calculus_never_imports_qext(self) -> None:
        for mod_name in ("roster_1_118.py", "calculus.py"):
            src = (ROOT / "manual2" / "engine" / mod_name).read_text(encoding="utf-8")
            tree = ast.parse(src)
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.module and "qext" in node.module:
                    self.fail(f"Forbidden Q_ext import inside native module {mod_name}")
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if "qext" in alias.name:
                            self.fail(f"Forbidden Q_ext import inside native module {mod_name}")

    def test_all_118_primary_anchors_match_ame2020_and_nubase2020(self) -> None:
        sources_dir = ROOT / "manual2" / "data" / "qext" / "sources"
        qext_118, prec_rows, comp_rows, hashes = build_qext_tables(sources_dir)
        self.assertEqual(len(qext_118), 118)
        for row in qext_118:
            self.assertTrue(row["ame_locator"].startswith("ame2020:L"), f"Unmatched AME2020 on {row['nuclide']}")
            self.assertTrue(row["nubase_locator"].startswith("nubase2020:L"), f"Unmatched NUBASE2020 on {row['nuclide']}")

        # Verify authenticated SHA-256 of raw AME2020 and NUBASE2020 snapshots
        self.assertEqual(
            hashes["ame2020.txt"],
            "e8599c6d7f724fac91934e59f1b9de8fb8f63e820f4b39456b790665ed2a3307",
        )
        self.assertEqual(
            hashes["nubase2020.txt"],
            "1585a5eea86c5e17e90307c7e6e786d060049c4039e392a261ff6db977df9859",
        )

        # Verify Fl-298 and Yb-176 shift remain explicitly held rather than fabricated
        prec_by_id = {r["record_id"]: r for r in prec_rows}
        self.assertEqual(
            prec_by_id["QEXT-YB176-174-SHIFT"]["src_locator"],
            "HOLD_MATTER_I_EXTERNAL_CLOCK_TRANSCRIPTION",
        )
        self.assertEqual(
            prec_by_id["QEXT-FL298-TARGET"]["scope"],
            "predicted_target_not_measured",
        )
        comp_by_id = {r["isotope_id"]: r for r in comp_rows}
        self.assertEqual(comp_by_id["Fl-298"]["ame_mass_excess_kev"], "ABSENT")


if __name__ == "__main__":
    unittest.main()
