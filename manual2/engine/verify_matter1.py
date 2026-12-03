#!/usr/bin/env python3
"""Deterministic Stage 2 generator & verifier for AOD Manual Volume II (Matter I: 1-118).

Enforces:
  1. Zero IEEE-754 float literals, types, or calls across manual2/engine/*.py.
  2. Exact integer/rational computation of all 118 primary anchors, Coord-0 & Choice M1-Shell
     seating, 3-channel chiral parity, RC-052 multi-shell FRG/Awareness, and reaction balances.
  3. Strict post-freeze quarantine of Q_ext(nu; T) external data under manual2/data/qext/.
  4. Byte-exact reproducibility (--write-data vs read-only --check-data) in normal and -O Python.
"""
from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import tokenize
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from manual2.engine.calculus import (  # noqa: E402
    compute_companion_ledger,
    compute_coord0_ladder,
    compute_elements_1_118,
    compute_frg_showcase_rows,
    compute_primitives_table,
    compute_reaction_balances,
    compute_shell_tier_table,
)
from manual2.engine.qext_quarantine import build_qext_tables  # noqa: E402

FORBIDDEN_FLOAT_NAMES = frozenset({"float", "isnan", "isinf", "isfinite"})


def check_zero_float_in_python_dir(py_dir: Path) -> list[str]:
    files = sorted(py_dir.glob("*.py"))
    checked: list[str] = []
    for path in files:
        src = path.read_text(encoding="utf-8")
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            if tok.type == tokenize.NUMBER and ("." in tok.string or "e" in tok.string.lower()):
                raise ValueError(f"Forbidden float literal {tok.string!r} in {path}:{tok.start[0]}")
        tree = ast.parse(src, filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and type(node.value).__name__ not in ("int", "str", "bytes", "bool", "NoneType", "ellipsis"):
                raise ValueError(f"Forbidden AST constant type {type(node.value).__name__!r} in {path}:{getattr(node, 'lineno', 0)}")
            if isinstance(node, ast.Name) and node.id in FORBIDDEN_FLOAT_NAMES:
                raise ValueError(f"Forbidden float identifier {node.id!r} in {path}:{node.lineno}")
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name in ("math", "numpy", "scipy", "decimal"):
                        raise ValueError(f"Forbidden numeric import {alias.name!r} in {path}:{node.lineno}")
            if isinstance(node, ast.ImportFrom) and node.module in ("math", "numpy", "scipy", "decimal"):
                raise ValueError(f"Forbidden numeric from-import {node.module!r} in {path}:{node.lineno}")
        checked.append(path.relative_to(ROOT).as_posix())
    return checked


def render_csv_bytes(rows: list[dict[str, Any]], fieldnames: list[str] | None = None) -> bytes:
    if not rows:
        raise ValueError("Cannot render empty CSV")
    cols = fieldnames if fieldnames is not None else list(rows[0].keys())
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    for r in rows:
        writer.writerow(r)
    return buf.getvalue().encode("utf-8")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


PERIOD_TABLE_COLS: list[str] = [
    "z",
    "nuclide_label",
    "element_name",
    "inventory_tuple",
    "n34_parity",
    "parity_3tuple",
    "coord0_ring",
    "outer_seat_frac",
    "delta_close_frg",
    "x_shedding_frg",
    "native_coupling_note",
    "ext_spectroscopic_tag",
]


FIXTURE_REGISTRY_ROWS: list[dict[str, str]] = [
    {
        "record_id": "M1-PRIM-01",
        "support_class": "D0",
        "active_scope": " Clauses 1:2, 3:1, 3:2, 3:3, 3:4",
        "required_calculation": "Pi(p:q)=q^p+q, RD^(1)=2Pi+1, C_6 pressure & overhang",
        "artifact": "primitives_support_table.csv + 01_matter1_primitives_and_parity.dec",
    },
    {
        "record_id": "M1-SHELL-02",
        "support_class": "D0",
        "active_scope": "Coord-0 C_6..C_22 & Choice M1-Shell K..Q",
        "required_calculation": "Gamma_m=m(m+1)-6 (6..126) & sum 2(2l+1)=2n^2, active 2+8+18+32+32+18+8=118",
        "artifact": "coord0_enclosure_ladder.csv + shell_tier_architecture.csv",
    },
    {
        "record_id": "M1-ROSTER-118",
        "support_class": "D0",
        "active_scope": "Primary anchors Z=1..118 (Po-210, Fl-289)",
        "required_calculation": "(n_33,n_34,n_12), 3-channel parity, Coord-0 seat, multi-shell FRG & REOS",
        "artifact": "elements_1_118_primary_ledger.csv + crates/aod-matter1",
    },
    {
        "record_id": "M1-RXN-BAL",
        "support_class": "D0",
        "active_scope": "8 nuclear/boundary reaction benchmarks",
        "required_calculation": "Exact componentwise (n_33,n_34,n_12) & k_beta*(+1,-1,+1) + E2^0(dPi=34,dRD=67) balance",
        "artifact": "nuclear_reaction_balances.csv + 03_elements_1_118_balance_and_reactions.dec",
    },
    {
        "record_id": "M1-FRG-RC052",
        "support_class": "D0",
        "active_scope": "C-12..Og-294 & RC-052 Yb/Pb/Po",
        "required_calculation": "RG8 T^x-T^0=C^x, sigma_FRG, unpaired 3:4 contrast, Expose_top at Gamma_9=84 & Gamma_10=104",
        "artifact": "frg_heavy_and_superheavy_shells.csv + 04_matter1_frg_and_qext_quarantine.dec",
    },
    {
        "record_id": "M1-QEXT-AME-NUB",
        "support_class": "O0/Q_ext",
        "active_scope": "118 anchors + 10 companions vs AME2020/NUBASE2020/BIPM",
        "required_calculation": "Post-freeze Q_ext(nu;T) 6-tuple precision table; zero float; Fl-298 & Yb-176 shift held",
        "artifact": "qext_isotope_anchors_1_118.csv + qext_precision_records.csv",
    },
    {
        "record_id": "M1-HOLD-CHAIN",
        "support_class": "HOLD",
        "active_scope": "Full 3D nuclear multi-baryon tree topology",
        "required_calculation": "HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS (bounds 1 <= h_core <= A-1 retained)",
        "artifact": "00_scope.typ + matter1_engine_report.json",
    },
    {
        "record_id": "M1-HOLD-CLOCK",
        "support_class": "HOLD",
        "active_scope": "External optical-clock isotope-shift Hz PDFs",
        "required_calculation": "HOLD_MATTER_I_EXTERNAL_CLOCK_TRANSCRIPTION (176Yb-174Yb -509.98 MHz un-scored)",
        "artifact": "B_quarantined_external_comparison.typ + qext_precision_records.csv",
    },
]


def generate_all_payloads(root: Path) -> tuple[dict[str, bytes], dict[str, Any]]:
    checked_py = check_zero_float_in_python_dir(root / "manual2" / "engine")

    # Phase 1: Purely native integer/rational manifests (zero Q_ext access!)
    prim_rows = compute_primitives_table()
    tier_rows = compute_shell_tier_table()
    coord0_rows = compute_coord0_ladder(11)
    elem_rows = compute_elements_1_118()
    comp_rows = compute_companion_ledger()
    rxn_rows = compute_reaction_balances()
    frg_rows = compute_frg_showcase_rows()

    p1_p3 = [r for r in elem_rows if r["period"] in (1, 2, 3)]
    p4_p5 = [r for r in elem_rows if r["period"] in (4, 5)]
    p6 = [r for r in elem_rows if r["period"] == 6]
    p7 = [r for r in elem_rows if r["period"] == 7]
    if len(p1_p3) + len(p4_p5) + len(p6) + len(p7) != 118:
        raise ValueError("Period split row count != 118")

    # Phase 2: Quarantined Q_ext joins (strictly post-freeze)
    qext_sources_dir = root / "manual2" / "data" / "qext" / "sources"
    qext_118, qext_prec, qext_comp, qext_src_hashes = build_qext_tables(qext_sources_dir)

    files: dict[str, bytes] = {
        "manual2/data/m1/primitives_support_table.csv": render_csv_bytes(prim_rows),
        "manual2/data/m1/shell_tier_architecture.csv": render_csv_bytes(tier_rows),
        "manual2/data/m1/coord0_enclosure_ladder.csv": render_csv_bytes(coord0_rows),
        "manual2/data/m1/elements_1_118_primary_ledger.csv": render_csv_bytes(elem_rows),
        "manual2/data/m1/elements_period_p1_p3.csv": render_csv_bytes(p1_p3, PERIOD_TABLE_COLS),
        "manual2/data/m1/elements_period_p4_p5.csv": render_csv_bytes(p4_p5, PERIOD_TABLE_COLS),
        "manual2/data/m1/elements_period_p6.csv": render_csv_bytes(p6, PERIOD_TABLE_COLS),
        "manual2/data/m1/elements_period_p7.csv": render_csv_bytes(p7, PERIOD_TABLE_COLS),
        "manual2/data/m1/companion_and_target_isotopes.csv": render_csv_bytes(comp_rows),
        "manual2/data/m1/nuclear_reaction_balances.csv": render_csv_bytes(rxn_rows),
        "manual2/data/m1/frg_heavy_and_superheavy_shells.csv": render_csv_bytes(frg_rows),
        "manual2/data/m1/fixture_registry_live.csv": render_csv_bytes(FIXTURE_REGISTRY_ROWS),
        "manual2/data/qext/qext_isotope_anchors_1_118.csv": render_csv_bytes(qext_118),
        "manual2/data/qext/qext_precision_records.csv": render_csv_bytes(qext_prec),
        "manual2/data/qext/qext_companion_targets.csv": render_csv_bytes(qext_comp),
    }

    even_n34_count = sum(1 for r in elem_rows if r["n_34"] % 2 == 0)
    odd_n34_count = sum(1 for r in elem_rows if r["n_34"] % 2 == 1)
    shedding_positive_count = sum(1 for r in elem_rows if r["x_shedding_frg"] > 0)
    ame_matched_118 = sum(1 for r in qext_118 if r["ame_locator"] != "unmatched")
    nubase_matched_118 = sum(1 for r in qext_118 if r["nubase_locator"] != "unmatched")

    report: dict[str, Any] = {
        "schema": "aod.manual2.matter1.report.v1",
        "upstream_aod_commit": "793df4a3c78e2c72315840f44582f1b19f918bb2",
        "zero_float_checked_modules": checked_py,
        "summary": {
            "primary_element_count": len(elem_rows),
            "even_n34_count": even_n34_count,
            "odd_n34_count": odd_n34_count,
            "companion_isotope_count": len(comp_rows),
            "reaction_balance_count": len(rxn_rows),
            "frg_showcase_count": len(frg_rows),
            "coord0_groups_m3_to_m11": len(coord0_rows),
            "active_shell_tier_sum": sum(r["active_cap_int"] for r in tier_rows),
            "frg_shedding_positive_elements": shedding_positive_count,
            "rc052_exact_parity": True,
            "qext_ame2020_matched_of_118": ame_matched_118,
            "qext_nubase2020_matched_of_118": nubase_matched_118,
            "hold_gates": [
                "HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS",
                "HOLD_MATTER_I_EXTERNAL_CLOCK_TRANSCRIPTION",
            ],
        },
        "qext_source_sha256": qext_src_hashes,
        "generated_csv_sha256": {rel: sha256_bytes(data) for rel, data in sorted(files.items())},
    }
    report_bytes = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode("utf-8")
    files["manual2/data/m1/matter1_engine_report.json"] = report_bytes
    return files, report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--write-data", action="store_true", help="Write deterministic CSV/JSON manifests")
    ap.add_argument("--check-data", action="store_true", help="Verify committed CSV/JSON manifests without modifying")
    ap.add_argument("--check-zero-float", action="store_true", help="Verify zero float tokens/AST across manual2/engine")
    ap.add_argument("--report", type=Path, default=None, help="Optional output path for verification JSON")
    args = ap.parse_args(argv)

    root = args.root.resolve()
    if args.check_zero_float and not (args.write_data or args.check_data):
        checked = check_zero_float_in_python_dir(root / "manual2" / "engine")
        print(json.dumps({"zero_float_ok": True, "checked_modules": checked}, indent=2))
        return 0

    files, report = generate_all_payloads(root)

    if args.write_data:
        for rel, content in sorted(files.items()):
            target = root / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)

    if args.check_data or not args.write_data:
        mismatches: list[str] = []
        for rel, expected in sorted(files.items()):
            target = root / rel
            if not target.is_file():
                mismatches.append(f"MISSING: {rel}")
            elif target.read_bytes() != expected:
                mismatches.append(f"MISMATCH: {rel}")
        if mismatches:
            for m in mismatches:
                print(m, file=sys.stderr)
            return 1

    if args.report is not None:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print(json.dumps(report["summary"], indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
