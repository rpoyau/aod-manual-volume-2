"""Quarantined Q_ext(nu; T) parser and comparison manifest builder for Manual Volume II.

Reads authenticated AME2020, NUBASE2020, BIPM/Hellwig, and D/T external source snapshots
strictly AFTER internal integer topologies compile. Zero IEEE-754 floats are used:
printed decimals are retained verbatim as strings or parsed into exact fractions.Fraction
solely inside Q_ext comparison records with 6-tuple precision metadata.
"""
from __future__ import annotations

from fractions import Fraction
import hashlib
import json
from pathlib import Path
from typing import Any

from .calculus import compute_companion_ledger, compute_elements_1_118


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_exact_decimal(token: str) -> Fraction:
    s = token.strip()
    if not s:
        raise ValueError("Empty decimal token")
    sign = -1 if s.startswith("-") else 1
    if s[0] in "+-":
        s = s[1:]
    if "." in s:
        whole, frac = s.split(".", 1)
        num = int((whole or "0") + frac)
        den = 10 ** len(frac)
        return Fraction(sign * num, den)
    return Fraction(sign * int(s), 1)


def parse_ame2020_ground(ame_path: Path) -> dict[tuple[int, int], dict[str, Any]]:
    """Parse AME2020 (mass_1.mas20) fixed-width records keyed by (Z, A) without float."""
    records: dict[tuple[int, int], dict[str, Any]] = {}
    lines = ame_path.read_text(encoding="utf-8", errors="replace").splitlines()
    for line_no, raw in enumerate(lines, start=1):
        if line_no < 37 or len(raw) < 120:
            continue
        n_str = raw[4:9].strip()
        z_str = raw[9:14].strip()
        a_str = raw[14:19].strip()
        if not (n_str.isdigit() and z_str.isdigit() and a_str.isdigit()):
            continue
        n_val = int(n_str)
        z_val = int(z_str)
        a_val = int(a_str)
        if z_val + n_val != a_val:
            continue
        el = raw[20:23].strip()
        mass_excess = raw[28:42].strip()
        mass_excess_unc = raw[42:54].strip()
        binding_per_a = raw[54:67].strip()
        binding_per_a_unc = raw[68:78].strip()
        am_int = raw[106:109].strip()
        am_micro = raw[110:123].strip()
        am_unc = raw[123:].strip()
        is_estimated = "#" in (mass_excess + binding_per_a + am_micro)
        records[(z_val, a_val)] = {
            "line": line_no,
            "symbol": el,
            "mass_excess_kev": mass_excess,
            "mass_excess_unc_kev": mass_excess_unc,
            "binding_per_a_kev": binding_per_a,
            "binding_per_a_unc_kev": binding_per_a_unc,
            "atomic_mass_u_disp": f"{am_int}.{am_micro.replace('.', '').replace('#', '')}" + ("#" if "#" in am_micro else ""),
            "atomic_mass_micro_u": f"{am_int} {am_micro}",
            "atomic_mass_unc_micro_u": am_unc,
            "value_kind": "ame2020_systematics_#" if is_estimated else "ame2020_evaluated",
        }
    return records


def parse_nubase2020_ground(nubase_path: Path) -> dict[tuple[int, int], dict[str, Any]]:
    """Parse NUBASE2020 ground-state (ZZZ0) records keyed by (Z, A) without float."""
    records: dict[tuple[int, int], dict[str, Any]] = {}
    lines = nubase_path.read_text(encoding="utf-8", errors="replace").splitlines()
    for line_no, raw in enumerate(lines, start=1):
        if not raw or raw.startswith("#") or len(raw) < 90:
            continue
        a_tok = raw[0:3].strip()
        zi_tok = raw[4:8].strip()
        if not (a_tok.isdigit() and len(zi_tok) == 4 and zi_tok.isdigit()):
            continue
        if zi_tok[3] != "0":
            continue
        a_val = int(a_tok)
        z_val = int(zi_tok[:3])
        hl_val = raw[69:78].strip()
        hl_unit = raw[78:80].strip()
        hl_unc = raw[81:88].strip()
        jpi = raw[88:102].strip()
        decay_br = raw[119:].strip() if len(raw) > 119 else ""
        hl_disp = hl_val if not hl_unit else f"{hl_val} {hl_unit}"
        records[(z_val, a_val)] = {
            "line": line_no,
            "half_life_disp": hl_disp,
            "half_life_unc": hl_unc if hl_unc else "-",
            "jpi_disp": jpi if jpi else "-",
            "decay_or_abundance": decay_br if decay_br else "-",
        }
    return records


def build_qext_tables(sources_dir: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], dict[str, str]]:
    ame_path = sources_dir / "ame2020.txt"
    nubase_path = sources_dir / "nubase2020.txt"
    hyp_path = sources_dir / "hyperfine_target_inventory.json"
    dt_path = sources_dir / "dt_external_transitions.json"

    source_hashes = {
        "ame2020.txt": sha256_file(ame_path),
        "nubase2020.txt": sha256_file(nubase_path),
        "hyperfine_target_inventory.json": sha256_file(hyp_path),
        "dt_external_transitions.json": sha256_file(dt_path),
    }

    ame = parse_ame2020_ground(ame_path)
    nubase = parse_nubase2020_ground(nubase_path)
    hyp_json = json.loads(hyp_path.read_text(encoding="utf-8"))
    dt_json = json.loads(dt_path.read_text(encoding="utf-8"))

    # 1. All 118 primary anchors joined post-freeze to AME2020 + NUBASE2020
    primary_rows = compute_elements_1_118()
    qext_118: list[dict[str, Any]] = []
    for r in primary_rows:
        key = (r["z"], r["mass_a"])
        ame_rec = ame.get(key)
        nub_rec = nubase.get(key)
        qext_118.append(
            {
                "z": r["z"],
                "nuclide": r["nuclide_label"],
                "inventory_tuple": r["inventory_tuple"],
                "ame_binding_per_a_kev": ame_rec["binding_per_a_kev"] if ame_rec else "NOT_IN_AME2020",
                "ame_binding_unc_kev": ame_rec["binding_per_a_unc_kev"] if ame_rec else "-",
                "ame_atomic_mass_micro_u": ame_rec["atomic_mass_micro_u"] if ame_rec else "NOT_IN_AME2020",
                "ame_locator": f"ame2020:L{ame_rec['line']}" if ame_rec else "unmatched",
                "nubase_half_life": nub_rec["half_life_disp"] if nub_rec else "NOT_IN_NUBASE2020",
                "nubase_jpi": nub_rec["jpi_disp"] if nub_rec else "-",
                "nubase_locator": f"nubase2020:L{nub_rec['line']}" if nub_rec else "unmatched",
                "qext_status": ame_rec["value_kind"] if ame_rec else "HOLD_MISSING_SOURCE",
            }
        )

    # 2. Key benchmark precision records (6-tuple Q_ext schema)
    # Extract H-1 and Cs-133 from hyperfine_target_inventory.json and D-2/T-3 from dt_external_transitions.json
    hyp_targets = {t["id"]: t for t in hyp_json.get("targets", [])}
    dt_targets = {t["id"]: t for t in dt_json.get("records", dt_json.get("targets", []))}

    h1_hz = hyp_targets.get("H1-ground-hfs-Hellwig1970", {}).get("value_hz", "1420405751.768")
    h1_unc = hyp_targets.get("H1-ground-hfs-Hellwig1970", {}).get("uncertainty_hz", "0.002")
    cs_hz = hyp_targets.get("Cs133-ground-hfs-SI", {}).get("value_hz", "9192631770")
    d2_rec = dt_targets.get("D2-ground-hfs-WinelandRamsey1972", {})
    d2_hz = d2_rec.get("value_hz", "327384352.5222")
    d2_unc = d2_rec.get("uncertainty_hz", "0.0017")

    # Exact rational ratio H-1 / Cs-133 in Q_ext
    h_cs_ratio = parse_exact_decimal(h1_hz) / parse_exact_decimal(cs_hz)

    precision_rows: list[dict[str, Any]] = [
        {
            "record_id": "QEXT-CS133-SI",
            "nuclide_or_pair": "133Cs ground HFS",
            "x_disp": cs_hz,
            "u_x": "0 (exact SI definition)",
            "unit": "Hz",
            "src_locator": "BIPM SI Brochure (bipm-second)",
            "round_rule": "exact integer anchor",
            "scope": "calibration_anchor",
        },
        {
            "record_id": "QEXT-H1-HFS",
            "nuclide_or_pair": "1H ground HFS",
            "x_disp": h1_hz,
            "u_x": h1_unc,
            "unit": "Hz",
            "src_locator": "Hellwig et al. 1970 p.200 (hellwig1970)",
            "round_rule": "printed 3-dp Hz",
            "scope": "measured_external_target",
        },
        {
            "record_id": "QEXT-D2-HFS",
            "nuclide_or_pair": "2H ground HFS",
            "x_disp": d2_hz,
            "u_x": d2_unc,
            "unit": "Hz",
            "src_locator": "Wineland & Ramsey 1972 abstract (wineland1972)",
            "round_rule": "printed 4-dp Hz (shared H-1 ref)",
            "scope": "derived_external_shared_ref",
        },
        {
            "record_id": "QEXT-H1-OVER-CS133",
            "nuclide_or_pair": "nu(1H)/nu(133Cs)",
            "x_disp": f"{h_cs_ratio.numerator}/{h_cs_ratio.denominator}",
            "u_x": "2/9192631770000",
            "unit": "1",
            "src_locator": "Derived from Hellwig1970 / BIPM SI",
            "round_rule": "exact rational quotient",
            "scope": "derived_external_ratio",
        },
        {
            "record_id": "QEXT-FE56-BEA",
            "nuclide_or_pair": "56Fe B/A",
            "x_disp": ame[(26, 56)]["binding_per_a_kev"],
            "u_x": ame[(26, 56)]["binding_per_a_unc_kev"],
            "unit": "keV",
            "src_locator": f"AME2020 line {ame[(26, 56)]['line']}",
            "round_rule": "printed 4-dp keV",
            "scope": "measured_external_target",
        },
        {
            "record_id": "QEXT-NI62-BEA",
            "nuclide_or_pair": "62Ni B/A",
            "x_disp": ame[(28, 62)]["binding_per_a_kev"],
            "u_x": ame[(28, 62)]["binding_per_a_unc_kev"],
            "unit": "keV",
            "src_locator": f"AME2020 line {ame[(28, 62)]['line']}",
            "round_rule": "printed 4-dp keV",
            "scope": "measured_external_target",
        },
        {
            "record_id": "QEXT-PB208-MASS",
            "nuclide_or_pair": "208Pb mass excess",
            "x_disp": ame[(82, 208)]["mass_excess_kev"],
            "u_x": ame[(82, 208)]["mass_excess_unc_kev"],
            "unit": "keV",
            "src_locator": f"AME2020 line {ame[(82, 208)]['line']}",
            "round_rule": "printed keV",
            "scope": "measured_external_target",
        },
        {
            "record_id": "QEXT-PO210-HL",
            "nuclide_or_pair": "210Po T_1/2",
            "x_disp": nubase[(84, 210)]["half_life_disp"],
            "u_x": nubase[(84, 210)]["half_life_unc"],
            "unit": "d",
            "src_locator": f"NUBASE2020 line {nubase[(84, 210)]['line']}",
            "round_rule": "printed NUBASE2020",
            "scope": "measured_external_target",
        },
        {
            "record_id": "QEXT-PO209-HL",
            "nuclide_or_pair": "209Po T_1/2",
            "x_disp": nubase[(84, 209)]["half_life_disp"],
            "u_x": nubase[(84, 209)]["half_life_unc"],
            "unit": "y",
            "src_locator": f"NUBASE2020 line {nubase[(84, 209)]['line']}",
            "round_rule": "printed NUBASE2020",
            "scope": "measured_external_companion",
        },
        {
            "record_id": "QEXT-YB176-174-SHIFT",
            "nuclide_or_pair": "176Yb - 174Yb shift",
            "x_disp": "-509.98",
            "u_x": "not_transcribed",
            "unit": "MHz",
            "src_locator": "HOLD_MATTER_I_EXTERNAL_CLOCK_TRANSCRIPTION",
            "round_rule": "2-dp MHz benchmark target",
            "scope": "held_pending_primary_optical_source",
        },
        {
            "record_id": "QEXT-OG294-HL",
            "nuclide_or_pair": "294Og T_1/2",
            "x_disp": nubase[(118, 294)]["half_life_disp"],
            "u_x": nubase[(118, 294)]["half_life_unc"],
            "unit": "ms",
            "src_locator": f"NUBASE2020 line {nubase[(118, 294)]['line']}",
            "round_rule": "printed NUBASE2020",
            "scope": "measured_external_target",
        },
        {
            "record_id": "QEXT-FL298-TARGET",
            "nuclide_or_pair": "298Fl spherical target",
            "x_disp": "unobserved",
            "u_x": "not_applicable",
            "unit": "-",
            "src_locator": "Absent from AME2020 & NUBASE2020 (A<=295)",
            "round_rule": "none",
            "scope": "predicted_target_not_measured",
        },
    ]

    # 3. Companion nuclide Q_ext summary
    comp_qext: list[dict[str, Any]] = []
    for c in compute_companion_ledger():
        key = (c["z"], c["mass_a"])
        ame_rec = ame.get(key)
        nub_rec = nubase.get(key)
        comp_qext.append(
            {
                "isotope_id": c["isotope_id"],
                "inventory_tuple": c["inventory_tuple"],
                "ame_mass_excess_kev": ame_rec["mass_excess_kev"] if ame_rec else "ABSENT",
                "ame_binding_per_a_kev": ame_rec["binding_per_a_kev"] if ame_rec else "ABSENT",
                "nubase_half_life": nub_rec["half_life_disp"] if nub_rec else "ABSENT",
                "nubase_jpi": nub_rec["jpi_disp"] if nub_rec else "-",
                "source_locator": (
                    f"ame:L{ame_rec['line']};nub:L{nub_rec['line']}"
                    if (ame_rec and nub_rec)
                    else "HOLD_NOT_IN_AME2020_OR_NUBASE2020"
                ),
                "qext_gate": c["qext_gate"],
            }
        )

    return qext_118, precision_rows, comp_qext, source_hashes
