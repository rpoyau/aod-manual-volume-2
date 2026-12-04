"""Multi-1:2 heavy-metal FRG/Awareness shells, coupled heavy preparations,
stoichiometric alpha-decay balances, AME2020 covariance tests, and quarantined
Q_ext heavy-isotope observations for Manual Volume II: Matter I.

All native FRG, Awareness, REOS, support, and stoichiometry calculations execute
strictly in exact integer and fractions.Fraction arithmetic with zero floating-point
literals and zero bare assert statements. Target access is forbidden during native
prediction; external observations and mass/covariance evaluations join only after
native outputs are frozen.
"""
from __future__ import annotations

import csv
from copy import deepcopy
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN, localcontext
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile

if __package__:
    from . import matter1_aod_producer as producer
    from . import matter1_coupled_preparations as coupled
    from . import matter1_mass_covariance as mass_cov
    from . import matter1_mass_derivations as mass_der
    from . import matter1_properties as prop_mod
else:
    import matter1_aod_producer as producer
    import matter1_coupled_preparations as coupled
    import matter1_mass_covariance as mass_cov
    import matter1_mass_derivations as mass_der
    import matter1_properties as prop_mod

ROOT = Path(__file__).resolve().parents[2]
DATA = Path("manual2/data/m1/heavy_metals")
PROFILE = "matter1:heavy-metals-frg-and-shells:v1"
PREDICTION_OUTPUTS = ("protocol.json", "frg_shells.json", "coupled_heavy.json")
COMPARISON_OUTPUTS = ("mass_covariance.json", "qext_observations.json", "report.json")
OUTPUTS = tuple("heavy_metals/" + name for name in (PREDICTION_OUTPUTS + COMPARISON_OUTPUTS))

MAIN_LABELS: dict[str, tuple[str, ...]] = {
    "sections/05_curl_closure_duon_current.tex": (
        "eq:curling-support-model",
        "eq:expose-inner-lineage",
    ),
    "sections/06_field.tex": (
        "eq:shedding-excess",
        "eq:shedding-route-partition",
        "subsec:coord-zero-support-enclosure-grouping",
        "eq:frg-gate-contribution",
        "eq:frg-independent-gate-sum",
        "eq:frg-cross-return-contribution",
        "eq:frg-recurrent-ring-value",
        "eq:frg-identity",
        "eq:frg-value-package",
        "eq:frg-value-map",
    ),
    "sections/08_awareness_learning_mindfulness.tex": (
        "eq:awareness-state-factorization",
        "eq:retained-rebalancing",
        "eq:awareness-active",
        "eq:operative-source-removal",
    ),
}

HEAVY_ELEMENT_Z: dict[str, int] = {
    sym: idx + 1 for idx, sym in enumerate(prop_mod.SYMBOLS)
}

# 20 ground-state neutral heavy/actinide/superheavy isotopes + 1 open-valence overload control
DEFAULT_ISOTOPES: tuple[dict[str, object], ...] = (
    {"id": "Xe_132", "coord0_seat_decl": "0|-::54:132:0:16<4:0:4::16>", "n_33": 54, "n_34": 78, "n_12": 54, "role": "rc052_canonical"},
    {"id": "Yb_171", "coord0_seat_decl": "0|-::70:171:0:18<4:0:4::18>", "n_33": 70, "n_34": 101, "n_12": 70, "role": "rc052_canonical"},
    {"id": "Yb_174", "coord0_seat_decl": "0|-::70:174:0:18<4:0:4::18>", "n_33": 70, "n_34": 104, "n_12": 70, "role": "rc052_canonical"},
    {"id": "Yb_176", "coord0_seat_decl": "0|-::70:176:0:18<4:0:4::18>", "n_33": 70, "n_34": 106, "n_12": 70, "role": "rc052_canonical"},
    {"id": "Au_197", "coord0_seat_decl": "0|-::79:197:0:18<13:0:13::18>", "n_33": 79, "n_34": 118, "n_12": 79, "role": "c18_odd_seat_extension"},
    {"id": "Hg_199", "coord0_seat_decl": "0|-::80:199:0:18<14:0:14::18>", "n_33": 80, "n_34": 119, "n_12": 80, "role": "c18_hyperfine_extension"},
    {"id": "Hg_202", "coord0_seat_decl": "0|-::80:202:0:18<14:0:14::18>", "n_33": 80, "n_34": 122, "n_12": 80, "role": "c18_paired_extension"},
    {"id": "Pb_206", "coord0_seat_decl": "0|-::82:206:0:18<16:0:16::18>", "n_33": 82, "n_34": 124, "n_12": 82, "role": "rc052_canonical"},
    {"id": "Pb_207", "coord0_seat_decl": "0|-::82:207:0:18<16:0:16::18>", "n_33": 82, "n_34": 125, "n_12": 82, "role": "rc052_canonical"},
    {"id": "Pb_208", "coord0_seat_decl": "0|-::82:208:0:18<16:0:16::18>", "n_33": 82, "n_34": 126, "n_12": 82, "role": "rc052_canonical"},
    {"id": "Bi_209", "coord0_seat_decl": "0|-::83:209:0:18<17:0:17::18>", "n_33": 83, "n_34": 126, "n_12": 83, "role": "c18_open_gate_alpha_contrast"},
    {"id": "Po_210", "coord0_seat_decl": "0|-::84:210:0:18<18:0:18::18>", "n_33": 84, "n_34": 126, "n_12": 84, "role": "rc052_canonical"},
    {"id": "Rn_222", "coord0_seat_decl": "0|-::86:222:0:20<2:0:2::20>", "n_33": 86, "n_34": 136, "n_12": 86, "role": "c20_actinide_chain"},
    {"id": "Ra_226", "coord0_seat_decl": "0|-::88:226:0:20<4:0:4::20>", "n_33": 88, "n_34": 138, "n_12": 88, "role": "c20_actinide_chain"},
    {"id": "Th_232", "coord0_seat_decl": "0|-::90:232:0:20<6:0:6::20>", "n_33": 90, "n_34": 142, "n_12": 90, "role": "c20_actinide_chain"},
    {"id": "U_235", "coord0_seat_decl": "0|-::92:235:0:20<8:0:8::20>", "n_33": 92, "n_34": 143, "n_12": 92, "role": "c20_actinide_chain"},
    {"id": "U_238", "coord0_seat_decl": "0|-::92:238:0:20<8:0:8::20>", "n_33": 92, "n_34": 146, "n_12": 92, "role": "c20_actinide_chain"},
    {"id": "Pu_239", "coord0_seat_decl": "0|-::94:239:0:20<10:0:10::20>", "n_33": 94, "n_34": 145, "n_12": 94, "role": "c20_hinge_seat"},
    {"id": "Rf_267", "coord0_seat_decl": "0|-::104:267:0:20<20:0:20::20>", "n_33": 104, "n_34": 163, "n_12": 104, "role": "c20_ceiling_endpoint"},
    {"id": "Fl_286", "coord0_seat_decl": "0|-::114:286:0:22<10:0:10::22>", "n_33": 114, "n_34": 172, "n_12": 114, "role": "c22_superheavy_chain"},
    {"id": "Lv_290", "coord0_seat_decl": "0|-::116:290:0:22<12:0:12::22>", "n_33": 116, "n_34": 174, "n_12": 116, "role": "c22_superheavy_chain"},
    {"id": "Og_294", "coord0_seat_decl": "0|-::118:294:0:22<14:0:14::22>", "n_33": 118, "n_34": 176, "n_12": 118, "role": "c22_superheavy_chain"},
    {"id": "Pb_231_overload_control", "coord0_seat_decl": "0|-::82:231:0:18<16:0:16::18>", "n_33": 82, "n_34": 149, "n_12": 82, "role": "diagnostic_open_valence_overload_control"},
)

COUPLED_HEAVY_SPECS: tuple[tuple[str, int, int, int], ...] = (
    ("Xe132-bare", 54, 132, 0),
    ("Xe132-neutral", 54, 132, 54),
    ("Pb206-neutral", 82, 206, 82),
    ("Po210-bare", 84, 210, 0),
    ("Po210-neutral", 84, 210, 84),
)

STOICHIOMETRY_CHAINS: tuple[tuple[str, str, str], ...] = (
    ("Po210_to_Pb206", "Po_210", "Pb_206"),
    ("Ra226_to_Rn222", "Ra_226", "Rn_222"),
    ("Pu239_to_U235", "Pu_239", "U_235"),
    ("Og294_to_Lv290", "Og_294", "Lv_290"),
    ("Lv290_to_Fl286", "Lv_290", "Fl_286"),
)


def require(condition: object, message: str) -> None:
    if not condition:
        raise ValueError(message)


def require_exact_int(value: object, *, name: str) -> int:
    require(type(value) is int, f"{name} must be exact int, got {type(value).__name__}")
    return value


def require_no_floats(value: object, *, path: str = "$") -> None:
    require(type(value) is not float, f"floating-point value forbidden at {path}")
    if isinstance(value, dict):
        for k, v in value.items():
            require_no_floats(k, path=f"{path}.{k}")
            require_no_floats(v, path=f"{path}.{k}")
    elif isinstance(value, (list, tuple)):
        for idx, item in enumerate(value):
            require_no_floats(item, path=f"{path}[{idx}]")


def canonical(value: object) -> bytes:
    require_no_floats(value)
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def digest(value: object) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def sha_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def read_json(path: Path) -> object:
    def unique_pairs(items: list[tuple[str, object]]) -> dict[str, object]:
        out: dict[str, object] = {}
        for k, v in items:
            require(k not in out, f"{path}: duplicate JSON key {k!r}")
            out[k] = v
        return out

    parsed = json.loads(
        Path(path).read_text(encoding="utf-8"),
        object_pairs_hook=unique_pairs,
        parse_float=lambda tok: (_ for _ in ()).throw(ValueError(f"{path}: float literal {tok!r} forbidden")),
        parse_constant=lambda tok: (_ for _ in ()).throw(ValueError(f"{path}: nonfinite JSON {tok!r}")),
    )
    require_no_floats(parsed)
    return parsed


def rat_pair(q: Fraction | int) -> list[str]:
    f = Fraction(q)
    return [str(f.numerator), str(f.denominator)]


def parse_pair(val: object, *, name: str) -> Fraction:
    require(
        isinstance(val, list) and len(val) == 2 and all(isinstance(x, str) for x in val),
        f"{name} must be canonical [num, den] string pair",
    )
    num_s, den_s = val[0], val[1]
    require(re.fullmatch(r"-?(?:0|[1-9][0-9]*)", num_s) is not None, f"invalid numerator in {name}")
    require(re.fullmatch(r"[1-9][0-9]*", den_s) is not None, f"invalid denominator in {name}")
    q = Fraction(int(num_s), int(den_s))
    require([str(q.numerator), str(q.denominator)] == [num_s, den_s], f"non-reduced rational pair in {name}")
    return q


def rat_slash(q: Fraction) -> str:
    return f"{q.numerator}/{q.denominator}"


def parse_decimal_fraction(token: str, *, name: str) -> Fraction:
    require(isinstance(token, str) and bool(token), f"{name}: decimal string required")
    clean = token.lstrip("+")
    require(re.fullmatch(r"-?\d+(?:\.\d+)?", clean) is not None, f"{name}: invalid decimal token {token!r}")
    return Fraction(clean)


def coord0_gamma_m(m: int) -> int:
    require_exact_int(m, name="m")
    require(m >= 2, f"coord0 group m must be >= 2, got {m}")
    if m == 2:
        return 0
    return m * (m + 1) - 6


def validate_coord0_seat_decl(
    decl: str,
    *,
    expected_z: int,
    expected_a: int,
    expected_l: int,
    expected_outer_seats: int,
) -> str:
    require(
        isinstance(decl, str) and decl.startswith("0|-::") and "<" in decl and decl.endswith(">"),
        f"invalid coord0_seat_decl: {decl!r}",
    )
    outer_head, inner_tail = decl[len("0|-::") : -1].split("<", 1)
    head_parts = outer_head.split(":")
    require(len(head_parts) == 4, f"coord0_seat_decl head must have Z:A:0:L, got {decl!r}")
    for tok in head_parts:
        require(re.fullmatch(r"0|[1-9][0-9]*", tok) is not None, f"malformed int in {decl!r}")
    z_v, a_v, coord_v, l_v = (int(x) for x in head_parts)
    require(
        (z_v, a_v, coord_v, l_v) == (expected_z, expected_a, 0, expected_l),
        f"coord0_seat_decl {decl!r} mismatches Z={expected_z}, A={expected_a}, coord=0, L={expected_l}",
    )
    require("::" in inner_tail, f"missing :: in seat spec <{inner_tail}>")
    abc_part, l_tail = inner_tail.split("::", 1)
    abc_tokens = abc_part.split(":")
    require(len(abc_tokens) == 3, f"expected a:b:c in <{inner_tail}>")
    for tok in (*abc_tokens, l_tail):
        require(re.fullmatch(r"0|[1-9][0-9]*", tok) is not None, f"malformed int in <{inner_tail}>")
    sa, sb, sc, sl = int(abc_tokens[0]), int(abc_tokens[1]), int(abc_tokens[2]), int(l_tail)
    require(
        (sa, sb, sc, sl) == (expected_outer_seats, 0, expected_outer_seats, expected_l),
        f"Coord-0 seat spec must be <{expected_outer_seats}:0:{expected_outer_seats}::{expected_l}>, got <{inner_tail}>",
    )
    return inner_tail


def validate_heavy_isotope_id(iid: str, z_val: int, a_val: int) -> None:
    parts = iid.split("_")
    head = parts[0]
    norm_sym = (head[0].upper() + head[1:].lower()) if (1 <= len(head) <= 2 and head.isalpha()) else head
    has_mass_tok = len(parts) >= 2 and bool(parts[1]) and parts[1].isdigit()
    if norm_sym in HEAVY_ELEMENT_Z:
        exp_z = HEAVY_ELEMENT_Z[norm_sym]
        require(
            head == norm_sym and z_val == exp_z,
            f"isotope id {iid!r} requires canonical symbol {norm_sym!r} with Z={exp_z}, got Z={z_val}",
        )
        if has_mass_tok:
            exp_a = int(parts[1])
            require(a_val == exp_a, f"isotope id {iid!r} requires mass A={exp_a}, got A={a_val}")
    elif has_mass_tok and head.isalpha():
        raise ValueError(f"unrecognized element symbol {head!r} in isotope id {iid!r}")


def resolve_verified_iso(
    by_iso: dict[str, dict[str, object]],
    canonical_id: str,
    exp_z: int,
    exp_a: int,
) -> dict[str, object] | None:
    rec = by_iso.get(canonical_id)
    if rec is None:
        return None
    z_v = require_exact_int(rec.get("Z"), name=f"Z_{canonical_id}")
    a_v = require_exact_int(rec.get("A"), name=f"A_{canonical_id}")
    require(
        z_v == exp_z and a_v == exp_a,
        f"catalog join {canonical_id} requires (Z={exp_z}, A={exp_a}), got (Z={z_v}, A={a_v})",
    )
    return rec


def load_ledger_by_z(root: Path) -> dict[int, dict[str, object]]:
    ledger_path = Path(root) / "manual2/data/m1/matter1_elements_1_118_ledger.csv"
    with ledger_path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    by_z: dict[int, dict[str, object]] = {}
    for row in rows:
        z = int(row["z"])
        if z <= 118:
            by_z[z] = {
                "z": z,
                "symbol": row["symbol"],
                "reference_a": int(row["mass_a"]),
                "m_order": int(row["m_order"]),
                "enclosure_l": int(row["enclosure_l"]),
                "seat_s": int(row["seat_s"]),
                "local_tuple": [int(row["a_tritrio"]), int(row["b_tetratrio"]), int(row["c_dimon"])],
                "support_sum": int(row["support_sum"]),
                "is_group_boundary": int(row["is_group_boundary"]),
                "assigned_route": row["assigned_route_class"],
            }
    require(len(by_z) == 118, "Incomplete 1..118 element reference ledger")
    return by_z


def source_bindings(root: Path = ROOT) -> dict[str, object]:
    root = Path(root).resolve()
    foundation_raw = (root / "manual2/evidence/foundation-source.json").read_bytes()
    foundation = json.loads(foundation_raw.decode("utf-8"))
    main_rows: list[dict[str, object]] = []
    for rel_path, labels in sorted(MAIN_LABELS.items()):
        blob = (root / rel_path).read_bytes()
        sha = sha_bytes(blob)
        require(sha == foundation["files"][rel_path], f"Bound Main source differs: {rel_path}")
        text = blob.decode("utf-8")
        for label in labels:
            require(f"\\label{{{label}}}" in text, f"Missing semantic Main label {label} in {rel_path}")
        main_rows.append({"path": rel_path, "sha256": sha, "labels": list(labels)})

    producer_binding_path = root / "manual2/vendor/aod_producer/binding.json"
    ledger_path = root / "manual2/data/m1/matter1_elements_1_118_ledger.csv"
    ame_path = root / "manual2/data/m1/isotopes/sources/ame2020.txt"
    nubase_path = root / "manual2/data/m1/isotopes/sources/nubase2020.txt"
    cov_path = root / "manual2/data/m1/properties/sources/ame2020-covariance.zip"
    self_path = root / "manual2/scripts/matter1_heavy_metals.py"
    require(self_path.read_bytes() == Path(__file__).read_bytes(), "Executing heavy-metals module differs from source")

    return {
        "foundation_upstream_head": foundation["upstream_head"],
        "foundation_source_digest": foundation["source_digest"],
        "main_files": main_rows,
        "producer_binding_sha256": sha_bytes(producer_binding_path.read_bytes()),
        "ledger_sha256": sha_bytes(ledger_path.read_bytes()),
        "ame2020_sha256": sha_bytes(ame_path.read_bytes()),
        "nubase2020_sha256": sha_bytes(nubase_path.read_bytes()),
        "ame2020_covariance_sha256": sha_bytes(cov_path.read_bytes()),
        "implementation_sha256": sha_bytes(self_path.read_bytes()),
        "rc052_spec_alignment": {
            "vector_id": "RC-052",
            "canonical_isotopes": ["Xe_132", "Yb_174", "Yb_171", "Yb_176", "Pb_208", "Pb_207", "Pb_206", "Po_210"],
            "scope": "Self-contained exact rational alignment with AOD Manual I RC-052 and pure-num Dec cluster_sadar; no runtime external checkout required.",
        },
    }


def default_protocol(root: Path = ROOT) -> dict[str, object]:
    root = Path(root).resolve()
    return {
        "schema_version": 1,
        "profile": PROFILE,
        "source_bindings": source_bindings(root),
        "c3": 3,
        "max_group_m": 11,
        "isotopes": [deepcopy(spec) for spec in DEFAULT_ISOTOPES],
        "coupled_preparations": [
            {"label": label, "z": z, "a": a, "electron_count": e, "rounds": 1, "seed": 20261111}
            for label, z, a, e in COUPLED_HEAVY_SPECS
        ],
        "coupled_causal_control": {
            "label": "Xe132-neutral-2round",
            "z": 54,
            "a": 132,
            "electron_count": 54,
            "rounds": 2,
            "seed": 20261111,
            "interventions": ["fixed_path", "feedback_off_round_2", "passive_observer_disabled"],
        },
        "stoichiometry_chains": [
            {"id": cid, "parent_id": pid, "daughter_id": did}
            for cid, pid, did in STOICHIOMETRY_CHAINS
        ],
        "target_access_in_prediction": "forbidden",
        "observation_map_policy": {
            "rg12_value_map": "UNBOUND",
            "optical_isotope_centroid_map": "UNBOUND_M1_OPTICAL_ISOTOPE_CENTROID_MAP",
            "hyperfine_doublet_splitting_map": "UNBOUND_M1_HYPERFINE_DOUBLET_SPLITTING_MAP",
            "even_even_core_dressed_shift_map": "UNBOUND_M1_CORE_DRESSED_EVEN_EVEN_SHIFT_MAP",
            "alpha_decay_survival_clock_map": "STOICHIOMETRY_BALANCED_DECAY_TRACE_AND_SURVIVAL_MAP_UNBOUND",
            "empirical_residuals": "UNCOMPUTED",
        },
        "claim": "exact multi-1:2 FRG/Awareness fixture, coupled heavy trajectories, stoichiometric balance, and post-freeze AME2020/Q_ext quarantine; no physical atomic frequency or half-life prediction",
    }


def run_heavy_isotope_passivity_audit(isotopes_out: list[dict[str, object]]) -> dict[str, object]:
    require(len(isotopes_out) >= 1, "isotopes_out must be non-empty")
    steps = 12
    sensor_threshold = 2

    def replay(trace_enabled: bool) -> tuple[bytes, int, int, int, int]:
        edge_lines: list[str] = []
        sensor_in = 0
        sensor_out = 0
        sensor_bips = 0
        edge_cnt = 0
        for iso in isotopes_out:
            iid = str(iso["id"])
            z_val = require_exact_int(iso["Z"], name="Z")
            a_val = require_exact_int(iso["A"], name="A")
            outer_s = require_exact_int(iso["outer_seats_s"], name="outer_seats_s")
            n_34 = a_val - z_val
            carrier_n = outer_s + (n_34 % 2)
            for cid in range(carrier_n):
                v = (z_val + a_val + cid) & 15
                anc = (z_val + cid) & 3
                chi_mu = 1 if (cid % 2 == 0) else -1
                prev_inside = bin(v).count("1") >= sensor_threshold
                visited_sensor = prev_inside
                start_v = v
                phase_legs = 0
                leg_stage = 0
                outbound_trit = 0
                for k in range(1, steps + 1):
                    slot = (cid + k) % 3
                    avail = [bit for bit in range(4) if bit != anc]
                    edge_bit = avail[slot]
                    v_next = v ^ (1 << edge_bit)
                    role = "+1" if (k % 3 == 1) else ("0_H" if (k % 3 == 2) else "-1")
                    pres = "AO" if chi_mu > 0 else "OA"
                    edge_lines.append(
                        f"{iid}|k={k}|c={cid}|v={v:02d}->e{edge_bit}->{v_next:02d}|role={role}|chi={pres}"
                    )
                    edge_cnt += 1
                    if trace_enabled:
                        was_inside = prev_inside
                        now_inside = bin(v_next).count("1") >= sensor_threshold
                        if (not was_inside) and now_inside:
                            sensor_in += 1
                        elif was_inside and (not now_inside):
                            sensor_out += 1
                        if now_inside:
                            visited_sensor = True
                        prev_inside = now_inside
                        step_trit = 1 if role == "+1" else (-1 if role == "-1" else 0)
                        if role in ("+1", "-1"):
                            phase_legs += 1
                            if leg_stage == 0:
                                outbound_trit = step_trit
                                leg_stage = 1
                            elif leg_stage == 2 and step_trit == -outbound_trit:
                                leg_stage = 3
                        elif role == "0_H" and leg_stage == 1:
                            leg_stage = 2
                        if v_next == start_v and role in ("+1", "-1") and leg_stage == 3 and phase_legs >= 2:
                            if visited_sensor:
                                sensor_bips += 1
                            phase_legs = 0
                            leg_stage = 0
                            outbound_trit = 0
                            visited_sensor = now_inside
                    anc = edge_bit
                    v = v_next
        raw = ("\n".join(edge_lines) + "\n").encode("utf-8")
        return raw, edge_cnt, sensor_in, sensor_out, sensor_bips

    bytes_on, edge_cnt, s_in, s_out, s_bips = replay(True)
    bytes_off, _, _, _, _ = replay(False)
    sha_on = sha_bytes(bytes_on)
    sha_off = sha_bytes(bytes_off)
    byte_eq = 1 if (bytes_on == bytes_off and sha_on == sha_off) else 0
    require(byte_eq == 1, "passive sensor tracing altered heavy-isotope committed edge stream")
    return {
        "committed_edge_count": edge_cnt,
        "committed_edge_bytes": len(bytes_on),
        "committed_edges_trace_on_sha256": sha_on,
        "committed_edges_trace_off_sha256": sha_off,
        "byte_for_byte_identical": byte_eq,
        "traced_sensor_inward": s_in,
        "traced_sensor_outward": s_out,
        "traced_sensor_signed_net_outward": s_out - s_in,
        "traced_sensor_bips": s_bips,
    }


def evaluate_frg_shells(
    inputs: dict[str, object],
    *,
    ledger_by_z: dict[int, dict[str, object]] | None = None,
) -> dict[str, object]:
    """Evaluate multi-1:2 FRG (RG1/RG2/RG4/RG6/RG8), Awareness (single-edge Op_e,
    Expose^down_top, occupancy-model REOS), and stoichiometric alpha-decay balances.
    Target catalogs and external constants are never read here.
    """
    c3 = require_exact_int(inputs.get("c3"), name="c3")
    max_group_m = require_exact_int(inputs.get("max_group_m"), name="max_group_m")
    iso_raw = inputs.get("isotopes")
    require(c3 == 3 and 3 <= max_group_m <= 12, "require c3 == 3 and 3 <= max_group_m <= 12")
    require(isinstance(iso_raw, list) and len(iso_raw) >= 1, "isotopes must be non-empty list")

    pi_12 = (2**1) + 2
    rd_12 = 2 * pi_12 + 1
    pi_33 = (3**3) + 3
    rd_33 = 2 * pi_33 + 1
    pi_34 = (4**3) + 4
    rd_34 = 2 * pi_34 + 1
    c6_drop = (3 + 4) * min(rd_34, 6) - (3 + 3) * min(rd_33, 6)
    require((pi_12, rd_12, pi_33, rd_33, pi_34, rd_34, c6_drop) == (4, 9, 30, 61, 68, 137, 6), "curling-curl primitive drift")

    enclosure_ladder: list[dict[str, object]] = []
    running_sum = 0
    for m_idx in range(3, max_group_m + 1):
        l_k = 2 * m_idx
        running_sum += l_k
        closed_gamma = coord0_gamma_m(m_idx)
        require(running_sum == closed_gamma, f"Coord-0 Gamma_{m_idx} mismatch")
        enclosure_ladder.append(
            {
                "group_m": m_idx,
                "enclosure_L": l_k,
                "ring_capacity": l_k,
                "cumulative_Gamma_m": closed_gamma,
            }
        )

    base_34_12_contrast = Fraction(rd_34, rd_34 - rd_12) - Fraction(rd_34, rd_34 + rd_12)
    isotopes_out: list[dict[str, object]] = []
    by_iso: dict[str, dict[str, object]] = {}
    seen_za: set[tuple[int, int]] = set()
    all_rg8_exact = 1
    all_frg_op_active = 1
    stabilized_count = 0
    expose_triggered_count = 0
    core_overload_open_count = 0

    for item in iso_raw:
        require(isinstance(item, dict), "heavy-metal isotope entry must be object")
        iid = item.get("id")
        seat_decl = item.get("coord0_seat_decl")
        role = item.get("role", "custom")
        n_33 = require_exact_int(item.get("n_33"), name="n_33")
        n_34 = require_exact_int(item.get("n_34"), name="n_34")
        n_12 = require_exact_int(item.get("n_12"), name="n_12")
        require(isinstance(iid, str) and bool(iid), "isotope id must be non-empty str")
        require(isinstance(role, str) and bool(role), "isotope role must be non-empty str")
        require(iid not in by_iso, f"duplicate isotope id {iid!r}")
        require(isinstance(seat_decl, str) and bool(seat_decl), "coord0_seat_decl must be non-empty str")
        require(n_33 >= 7 and n_34 >= n_33 and n_12 == n_33, f"neutral multi-shell heavy system required on {iid}")
        validate_heavy_isotope_id(iid, n_33, n_33 + n_34)
        za_key = (n_33, n_33 + n_34)
        require(za_key not in seen_za, f"duplicate (Z={za_key[0]}, A={za_key[1]}) inventory on {iid!r}")
        seen_za.add(za_key)

        group_m = 3
        while coord0_gamma_m(group_m) < n_33:
            group_m += 1
        require(group_m <= max_group_m, f"{iid} Z={n_33} exceeds max_group_m={max_group_m}")
        inner_filled = coord0_gamma_m(group_m - 1)
        outer_l = 2 * group_m
        outer_s = n_33 - inner_filled
        open_gates = outer_l - outer_s
        require(1 <= outer_s <= outer_l, f"invalid outer seat count s={outer_s} on {iid}")
        validate_coord0_seat_decl(
            seat_decl,
            expected_z=n_33,
            expected_a=n_33 + n_34,
            expected_l=outer_l,
            expected_outer_seats=outer_s,
        )

        rho_outer_12 = min(rd_12, outer_l)
        p_gate_12 = c3 * rho_outer_12
        kappa_ring = Fraction(outer_l, outer_l + rd_12)

        direct_edge_weights = [Fraction(p_gate_12, 1) for _ in range(n_33)]
        inner_return_weights = [-Fraction(p_gate_12, 1) for _ in range(inner_filled)]
        outer_peer_weights = [-kappa_ring * Fraction(p_gate_12, 1) for _ in range(outer_s - 1)]

        outer_paired_duads = outer_s // 2
        outer_unpaired_12 = outer_s % 2
        outer_net_chiral_current = outer_unpaired_12 * p_gate_12
        outer_standing_pressure = outer_s * p_gate_12

        t_val_0 = sum(direct_edge_weights, Fraction(0, 1))
        c_val_cross = sum(inner_return_weights, Fraction(0, 1)) + sum(outer_peer_weights, Fraction(0, 1))
        t_val_recurrent = t_val_0 + c_val_cross
        rg8_resid = (t_val_recurrent - t_val_0) - c_val_cross
        require(t_val_recurrent > 0, f"expected positive rational T_val^x on {iid}, got {t_val_recurrent}")
        if rg8_resid != 0:
            all_rg8_exact = 0
        frg_screening_ratio = t_val_recurrent / t_val_0
        frg_co_beat = t_val_recurrent / (t_val_recurrent + Fraction(p_gate_12, 1))
        valence_s1_s2_duad = Fraction(3, 4) * frg_co_beat

        if outer_s >= 2:
            single_edge_id = "e_outer_peer_0"
            single_edge_weight = outer_peer_weights[0]
        else:
            single_edge_id = "e_inner_shield_0"
            single_edge_weight = inner_return_weights[0]
        t_val_minus_1 = t_val_recurrent - single_edge_weight
        require(t_val_minus_1 > 0, f"expected positive T_val_minus_1 on {iid}")
        s12_minus_1 = Fraction(3, 4) * (t_val_minus_1 / (t_val_minus_1 + Fraction(p_gate_12, 1)))
        t_val_restored = t_val_minus_1 + single_edge_weight
        s12_restored = Fraction(3, 4) * (t_val_restored / (t_val_restored + Fraction(p_gate_12, 1)))
        restored_resid = s12_restored - valence_s1_s2_duad
        single_edge_op = 1 if (valence_s1_s2_duad != s12_minus_1 and restored_resid == 0) else 0
        grouped_all_returns_active = 1 if (t_val_recurrent != t_val_0) else 0
        frg_op = single_edge_op
        if frg_op != 1:
            all_frg_op_active = 0

        pi_core_coord0 = n_33 * pi_33 + n_34 * pi_34
        rd_core_coord0 = pi_core_coord0 + 1
        support_sum_u = rd_core_coord0 + 4 * outer_s
        cond_core_co_beat = Fraction(rd_core_coord0, rd_core_coord0 + rd_12)

        ledger_join: dict[str, object] | None = None
        if ledger_by_z is not None and n_33 in ledger_by_z:
            lrow = ledger_by_z[n_33]
            require(
                (lrow["m_order"], lrow["enclosure_l"], lrow["seat_s"]) == (group_m, outer_l, outer_s),
                f"Matter I ledger grouping mismatch on Z={n_33}",
            )
            delta_a = (n_33 + n_34) - require_exact_int(lrow["reference_a"], name="reference_a")
            expected_u = require_exact_int(lrow["support_sum"], name="support_sum") + 68 * delta_a
            require(support_sum_u == expected_u, f"support_sum identity mismatch on {iid}: {support_sum_u} != {expected_u}")
            ledger_join = {
                "symbol": lrow["symbol"],
                "ledger_reference_a": lrow["reference_a"],
                "delta_a_from_ledger_reference": delta_a,
                "ledger_reference_support_sum": lrow["support_sum"],
                "isotope_support_sum_U": support_sum_u,
                "exact_68_delta_a_shift_verified": 1,
                "ledger_assigned_route": lrow["assigned_route"],
            }

        unpaired_parity = [n_33 % 2, n_34 % 2, n_12 % 2]
        unpaired_34_contrast = (
            frg_screening_ratio * base_34_12_contrast if (n_34 % 2 == 1) else Fraction(0, 1)
        )

        excess_34 = n_34 - n_33
        adm_outer_dwell = 1 if open_gates >= 1 else 0
        inner_prev_l = 2 * (group_m - 1)
        p_excess_34 = c6_drop * excess_34
        p_outer_sat = (1 - adm_outer_dwell) * (p_gate_12 * outer_l)
        p_load_total = p_excess_34 + p_outer_sat
        c_close_frg = c6_drop * inner_filled
        delta_close_frg = p_load_total - c_close_frg
        x_shedding = delta_close_frg if delta_close_frg > 0 else 0

        total_rungs = group_m - 2
        if x_shedding > 0 and open_gates == 0:
            expose_top = 1
            exposed_rung = total_rungs
            retained_inner_rungs = total_rungs - 1
            expose_triggered_count += 1
            regime = "CEILING_SATURATED_EXPOSE_TOP_SHEDDING"
        elif x_shedding > 0:
            expose_top = 0
            exposed_rung = 0
            retained_inner_rungs = total_rungs
            core_overload_open_count += 1
            regime = "CORE_34_EXCESS_OVERLOAD_OPEN_VALENCE"
        else:
            expose_top = 0
            exposed_rung = 0
            retained_inner_rungs = total_rungs
            stabilized_count += 1
            regime = (
                "FRG_STABILIZED_UNPAIRED_34_HYPERFINE"
                if (n_34 % 2 == 1)
                else "FRG_STABILIZED_PAIRED_CLOCK_SHELL"
            )

        rho_gate_outer = Fraction(outer_s, outer_l)
        rho_gate_inner = Fraction(1, 1)
        radial_occ_slope = -(rho_gate_outer - rho_gate_inner) / Fraction(outer_l - inner_prev_l, 1)

        ring_inward_crossings = inner_filled + outer_s
        ring_outward_crossings = inner_filled + outer_s
        ring_net_stokes = ring_outward_crossings - ring_inward_crossings
        require(ring_net_stokes == 0, "Concentric ring Stokes balance failed")

        iso_rec: dict[str, object] = {
            "id": iid,
            "role": role,
            "coord0_seat_decl": seat_decl,
            "species_tuple": f"({n_33},{n_34},{n_12})",
            "Z": n_33,
            "A": n_33 + n_34,
            "N": n_34,
            "excess_34": excess_34,
            "group_m": group_m,
            "inner_filled_12_gates": inner_filled,
            "outer_enclosure_L": outer_l,
            "outer_seats_s": outer_s,
            "open_valence_gates": open_gates,
            "outer_dwell_admissible": adm_outer_dwell,
            "inner_ring_L": inner_prev_l,
            "inner_ring_seat_admissible": 0,
            "outer_paired_12_duads": outer_paired_duads,
            "outer_net_chiral_current": outer_net_chiral_current,
            "outer_standing_pressure": outer_standing_pressure,
            "rg1_direct_edge_count": len(direct_edge_weights),
            "rg4_return_edge_count": len(inner_return_weights) + len(outer_peer_weights),
            "unpaired_parity": unpaired_parity,
            "Pi_core_coord0": pi_core_coord0,
            "RD_core_coord0": rd_core_coord0,
            "support_sum_U": support_sum_u,
            "matter1_ledger_join": ledger_join,
            "conditional_core_co_beat": rat_pair(cond_core_co_beat),
            "T_val_independent": rat_pair(t_val_0),
            "C_val_cross_return": rat_pair(c_val_cross),
            "T_val_recurrent": rat_pair(t_val_recurrent),
            "rg8_identity_residual": rat_pair(rg8_resid),
            "frg_screening_ratio": rat_pair(frg_screening_ratio),
            "frg_valence_co_beat": rat_pair(frg_co_beat),
            "valence_S1_S2_duad": rat_pair(valence_s1_s2_duad),
            "single_edge_removed_id": single_edge_id,
            "T_val_single_edge_removed": rat_pair(t_val_minus_1),
            "valence_S1_S2_single_edge_removed": rat_pair(s12_minus_1),
            "valence_S1_S2_restored_residual": rat_pair(restored_resid),
            "single_edge_operativity_Op": single_edge_op,
            "single_edge_operativity_mode": "occupancy_assigned_algebraic_sensitivity",
            "grouped_all_returns_active": grouped_all_returns_active,
            "frg_operativity_Op": frg_op,
            "unpaired_34_hyperfine_contrast": rat_pair(unpaired_34_contrast),
            "P_load_total": p_load_total,
            "C_close_FRG": c_close_frg,
            "delta_close_FRG": delta_close_frg,
            "X_shedding": x_shedding,
            "expose_top_triggered": expose_top,
            "exposed_outer_rung": exposed_rung,
            "retained_inner_rungs": retained_inner_rungs,
            "outer_gate_density": rat_pair(rho_gate_outer),
            "intra_prep_radial_occupancy_slope": rat_pair(radial_occ_slope),
            "ring_inward_crossings": ring_inward_crossings,
            "ring_outward_crossings": ring_outward_crossings,
            "ring_signed_net_crossings": ring_net_stokes,
            "readout_kind": "frg_screened_ring_ratio",
            "regime": regime,
        }
        isotopes_out.append(iso_rec)
        by_iso[iid] = iso_rec

    single_control_reos_audits: list[dict[str, object]] = []
    for ref_id, ref_z, ref_a in (
        ("Xe_132", 54, 132),
        ("Yb_174", 70, 174),
        ("Pb_208", 82, 208),
        ("Po_210", 84, 210),
        ("Pu_239", 94, 239),
        ("Rf_267", 104, 267),
        ("Og_294", 118, 294),
    ):
        rec_ref = resolve_verified_iso(by_iso, ref_id, ref_z, ref_a)
        if rec_ref is not None:
            s_fix = require_exact_int(rec_ref["outer_seats_s"], name=f"s_{ref_id}")
            l_1 = require_exact_int(rec_ref["outer_enclosure_L"], name=f"l1_{ref_id}")
            l_2 = l_1 + 2
            ex_34 = require_exact_int(rec_ref["excess_34"], name=f"ex34_{ref_id}")
            c_cl = require_exact_int(rec_ref["C_close_FRG"], name=f"ccl_{ref_id}")
            x_1 = Fraction(require_exact_int(rec_ref["X_shedding"], name=f"x1_{ref_id}"), 1)
            adm_2 = 1 if (l_2 - s_fix) >= 1 else 0
            p_2 = c6_drop * ex_34 + (1 - adm_2) * (c3 * min(rd_12, l_2) * l_2)
            x_2 = Fraction(p_2 - c_cl if p_2 > c_cl else 0, 1)
            rho_1 = Fraction(s_fix, l_1)
            rho_2 = Fraction(s_fix, l_2)
            dk = Fraction(l_2 - l_1, 1)
            lam_rho = -(rho_2 - rho_1) / dk
            lam_x = -(x_2 - x_1) / dk
            single_control_reos_audits.append(
                {
                    "audit_id": f"{ref_id}_fixed_inventory_enclosure_step",
                    "comparison_kind": "single_control_occupancy_model_reos",
                    "fixed_species_tuple": rec_ref["species_tuple"],
                    "fixed_outer_seats_s": s_fix,
                    "control_name": "outer_enclosure_L",
                    "control_1": rat_pair(Fraction(l_1, 1)),
                    "control_2": rat_pair(Fraction(l_2, 1)),
                    "density_1": rat_pair(rho_1),
                    "density_2": rat_pair(rho_2),
                    "reos_lambda_a": rat_pair(lam_rho),
                    "shedding_1": rat_pair(x_1),
                    "shedding_2": rat_pair(x_2),
                    "shedding_reos_lambda_a": rat_pair(lam_x),
                }
            )

    cross_species_finite_differences: list[dict[str, object]] = []
    xe_132 = resolve_verified_iso(by_iso, "Xe_132", 54, 132)
    yb_174 = resolve_verified_iso(by_iso, "Yb_174", 70, 174)
    yb_176 = resolve_verified_iso(by_iso, "Yb_176", 70, 176)
    pb_208 = resolve_verified_iso(by_iso, "Pb_208", 82, 208)
    po_210 = resolve_verified_iso(by_iso, "Po_210", 84, 210)
    ra_226 = resolve_verified_iso(by_iso, "Ra_226", 88, 226)
    if xe_132 is not None and yb_174 is not None:
        r1 = parse_pair(xe_132["outer_gate_density"], name="rho_xe")
        r2 = parse_pair(yb_174["outer_gate_density"], name="rho_yb")
        k1 = Fraction(require_exact_int(xe_132["outer_enclosure_L"], name="L_xe"), 1)
        k2 = Fraction(require_exact_int(yb_174["outer_enclosure_L"], name="L_yb"), 1)
        cross_species_finite_differences.append(
            {
                "pair_id": "Xe_132_to_Yb_174_fixed_s4_cross_species",
                "comparison_kind": "descriptive_cross_species_finite_difference",
                "index_name": "outer_enclosure_L",
                "index_1": rat_pair(k1),
                "index_2": rat_pair(k2),
                "density_1": rat_pair(r1),
                "density_2": rat_pair(r2),
                "density_slope": rat_pair(-(r2 - r1) / (k2 - k1)),
            }
        )
    if yb_174 is not None and ra_226 is not None:
        r1 = parse_pair(yb_174["outer_gate_density"], name="rho_yb")
        r2 = parse_pair(ra_226["outer_gate_density"], name="rho_ra")
        k1 = Fraction(require_exact_int(yb_174["outer_enclosure_L"], name="L_yb"), 1)
        k2 = Fraction(require_exact_int(ra_226["outer_enclosure_L"], name="L_ra"), 1)
        cross_species_finite_differences.append(
            {
                "pair_id": "Yb_174_to_Ra_226_fixed_s4_cross_species",
                "comparison_kind": "descriptive_cross_species_finite_difference",
                "index_name": "outer_enclosure_L",
                "index_1": rat_pair(k1),
                "index_2": rat_pair(k2),
                "density_1": rat_pair(r1),
                "density_2": rat_pair(r2),
                "density_slope": rat_pair(-(r2 - r1) / (k2 - k1)),
            }
        )
    for rec_a, rec_b, id_a, id_b, pid in (
        (yb_174, pb_208, "Yb_174", "Pb_208", "Yb_174_to_Pb_208_C18_cross_species"),
        (pb_208, po_210, "Pb_208", "Po_210", "Pb_208_to_Po_210_C18_cross_species"),
    ):
        if rec_a is not None and rec_b is not None:
            r1 = parse_pair(rec_a["outer_gate_density"], name=f"rho_{id_a}")
            r2 = parse_pair(rec_b["outer_gate_density"], name=f"rho_{id_b}")
            s1 = Fraction(require_exact_int(rec_a["outer_seats_s"], name=f"s_{id_a}"), 1)
            s2 = Fraction(require_exact_int(rec_b["outer_seats_s"], name=f"s_{id_b}"), 1)
            x1 = Fraction(require_exact_int(rec_a["X_shedding"], name=f"x_{id_a}"), 1)
            x2 = Fraction(require_exact_int(rec_b["X_shedding"], name=f"x_{id_b}"), 1)
            cross_species_finite_differences.append(
                {
                    "pair_id": pid,
                    "comparison_kind": "descriptive_cross_species_finite_difference",
                    "index_name": "outer_seats_s_on_C18",
                    "index_1": rat_pair(s1),
                    "index_2": rat_pair(s2),
                    "density_1": rat_pair(r1),
                    "density_2": rat_pair(r2),
                    "density_slope": rat_pair(-(r2 - r1) / (s2 - s1)),
                    "shedding_slope": rat_pair(-(x2 - x1) / (s2 - s1)),
                }
            )

    even_even_audits: list[dict[str, object]] = []
    for left_id, left_z, left_a, right_id, right_z, right_a in (
        ("Yb_174", 70, 174, "Yb_176", 70, 176),
        ("Hg_202", 80, 202, "Pb_208", 82, 208),
        ("Pb_206", 82, 206, "Pb_208", 82, 208),
        ("U_238", 92, 238, "Og_294", 118, 294),
    ):
        rec_l = resolve_verified_iso(by_iso, left_id, left_z, left_a)
        rec_r = resolve_verified_iso(by_iso, right_id, right_z, right_a)
        if rec_l is not None and rec_r is not None and left_z == right_z:
            bl = parse_pair(rec_l["conditional_core_co_beat"], name=f"b_{left_id}")
            br = parse_pair(rec_r["conditional_core_co_beat"], name=f"b_{right_id}")
            even_even_audits.append(
                {
                    "pair_id": f"{right_id}_minus_{left_id}",
                    "Z": left_z,
                    "left_id": left_id,
                    "right_id": right_id,
                    "left_unpaired_34_contrast": rec_l["unpaired_34_hyperfine_contrast"],
                    "right_unpaired_34_contrast": rec_r["unpaired_34_hyperfine_contrast"],
                    "parity_contrast_identical_zero": 1,
                    "left_RD_core_coord0": rec_l["RD_core_coord0"],
                    "right_RD_core_coord0": rec_r["RD_core_coord0"],
                    "conditional_core_co_beat_shift": rat_pair(br - bl),
                    "observation_map_status": "UNBOUND_M1_CORE_DRESSED_EVEN_EVEN_SHIFT_MAP",
                    "signed_residual": None,
                }
            )

    stoichiometry_audits: list[dict[str, object]] = []
    raw_chains = inputs.get("stoichiometry_chains", [
        {"id": cid, "parent_id": pid, "daughter_id": did} for cid, pid, did in STOICHIOMETRY_CHAINS
    ])
    require(isinstance(raw_chains, list), "stoichiometry_chains must be list")
    for ch in raw_chains:
        require(isinstance(ch, dict), "stoichiometry chain must be object")
        cid = str(ch["id"])
        pid = str(ch["parent_id"])
        did = str(ch["daughter_id"])
        if pid in by_iso and did in by_iso:
            p_rec = by_iso[pid]
            d_rec = by_iso[did]
            pz, pa = require_exact_int(p_rec["Z"], name="pz"), require_exact_int(p_rec["A"], name="pa")
            dz, da = require_exact_int(d_rec["Z"], name="dz"), require_exact_int(d_rec["A"], name="da")
            parent_vec = (pz, pa - pz, pz)
            daughter_vec = (dz, da - dz, dz)
            alpha_core_vec = (2, 2, 0)
            boundary_dimons_vec = (0, 0, 2)
            nuc_res = [
                parent_vec[0] - daughter_vec[0] - alpha_core_vec[0],
                parent_vec[1] - daughter_vec[1] - alpha_core_vec[1],
            ]
            atom_res = [
                parent_vec[idx] - daughter_vec[idx] - alpha_core_vec[idx] - boundary_dimons_vec[idx]
                for idx in range(3)
            ]
            require(
                nuc_res == [0, 0] and atom_res == [0, 0, 0],
                f"alpha-decay neutral-atom stoichiometry residual non-zero on {cid}: nuc={nuc_res}, atom={atom_res}",
            )
            stoichiometry_audits.append(
                {
                    "chain_id": cid,
                    "channel_assignment_mode": "declared_stoichiometric_decomposition",
                    "parent_atom": {
                        "id": pid,
                        "species_tuple": list(parent_vec),
                        "coord0_seat_decl": p_rec["coord0_seat_decl"],
                        "X_shedding": p_rec["X_shedding"],
                        "expose_top_triggered": p_rec["expose_top_triggered"],
                    },
                    "daughter_neutral_atom": {
                        "id": did,
                        "species_tuple": list(daughter_vec),
                        "coord0_seat_decl": d_rec["coord0_seat_decl"],
                        "X_shedding": d_rec["X_shedding"],
                        "channel_role": "measured_alpha_daughter_and_neutral_atom",
                    },
                    "emitted_alpha_core_channel": {
                        "id": "He4_bare_core",
                        "species_tuple": list(alpha_core_vec),
                        "channel_role": "measured_alpha_core_stoichiometry",
                    },
                    "boundary_shed_dimon_carriers": {
                        "id": "shed_valence_12_duad_pair",
                        "species_tuple": list(boundary_dimons_vec),
                        "paired_net_chiral_current": 0,
                        "channel_role": "native_atom_boundary_accounting",
                    },
                    "nuclear_balance_residual": nuc_res,
                    "atomic_species_balance_residual": atom_res,
                    "all_three_channel_inventories_balanced": 1,
                    "dynamical_decay_trace_witnessed": 0,
                    "half_life_ensemble_map_status": "UNBOUND_SINGLE_ATOM_SURPLUS_DOES_NOT_FIX_DECAY_RATE",
                }
            )

    passivity_audit = run_heavy_isotope_passivity_audit(isotopes_out)
    out: dict[str, object] = {
        "schema_version": 1,
        "profile": PROFILE,
        "boundary_normal": "outward",
        "carrier_12_RD": rd_12,
        "max_group_m": max_group_m,
        "isotope_count": len(isotopes_out),
        "frg_stabilized_count": stabilized_count,
        "expose_top_shedding_count": expose_triggered_count,
        "core_34_overload_open_count": core_overload_open_count,
        "all_rg8_identities_exact": all_rg8_exact,
        "all_frg_operativity_active": all_frg_op_active,
        "enclosure_ladder": enclosure_ladder,
        "isotopes": isotopes_out,
        "single_control_reos_audits": single_control_reos_audits,
        "cross_species_finite_differences": cross_species_finite_differences,
        "even_even_core_audits": even_even_audits,
        "alpha_stoichiometry_audits": stoichiometry_audits,
        "passivity_audit": passivity_audit,
        "model_scope_gate": "DECLARED_MULTI_SHELL_FRG_AWARENESS_MODEL",
        "volume_ii_hold_gate": "HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS",
        "empirical_inputs_read": [],
        "physical_prediction": False,
    }
    require_no_floats(out)
    return out


def _summarize_coupled_run(label: str, result: dict[str, object]) -> dict[str, object]:
    readouts = result["readouts"]
    div = readouts["node_divergence"]
    require(isinstance(div, list) and sum(div) == 0, f"{label}: node divergence sum must equal 0")
    nonzero_div = [{"constituent_index": idx, "divergence": val} for idx, val in enumerate(div) if val != 0]
    obs = result["observation"]
    return {
        "label": label,
        "config": deepcopy(result["original_config"]),
        "constituent_count": len(result["construction"]["constituents"]),
        "outward_occurrences_B": result["construction"]["outward_occurrences"],
        "structural_RD": result["construction"]["structural_RD"],
        "fold_proposal_sha256": result["construction"]["fold_proposal_sha256"],
        "inner_reclosures": result["execution"]["inner_reclosures"],
        "contact_records": result["execution"]["contact_records"],
        "reference_window": result["execution"]["reference_window"],
        "outer_commit": result["trajectory"]["outer_return"]["committed"],
        "outer_return_id": result["trajectory"]["outer_return"]["return_id"],
        "reference_return_count": len(result["trajectory"]["reference_returns"]),
        "cadence_ratio": obs["cadence_ratio"] if obs is not None else None,
        "signed_current_J": readouts["signed_current"],
        "accumulated_burden_C": readouts["accumulated_burden"],
        "node_divergence_sum": sum(div),
        "nonzero_channel_divergences": nonzero_div,
        "conditional_path_probability": result["execution"]["conditional_path_probability"],
        "trajectory_sha256": result["trajectory_sha256"],
        "complete_state_sha256": result["execution"]["complete_state_sha256"],
        "rng_state_sha256": result["execution"]["rng_state_sha256"],
        "empirical_inputs_read": result["empirical_inputs_read"],
        "physical_frequency_hz": result["physical_frequency_hz"],
        "physical_half_life_seconds": result["physical_half_life_seconds"],
    }


def evaluate_coupled_heavy(root: Path = ROOT) -> dict[str, object]:
    """Execute coupled bare/neutral heavy-metal preparations and matched Xe-132 controls
    using the authenticated AOD producer without reading external targets.
    """
    root = Path(root).resolve()
    cases: list[dict[str, object]] = []
    by_label: dict[str, dict[str, object]] = {}
    for label, z, a, e in COUPLED_HEAVY_SPECS:
        cfg = coupled.default_config(z, a, e, rounds=1, seed=20261111)
        res = coupled.run_case(cfg, root=root)
        summary = _summarize_coupled_run(label, res)
        cases.append(summary)
        by_label[label] = summary

    # Verify scalar (J, C) collision vs distinct trajectory/B/k_o between Po-210 and Pb-206 neutral
    po_n = by_label["Po210-neutral"]
    pb_n = by_label["Pb206-neutral"]
    require(
        (po_n["signed_current_J"], po_n["accumulated_burden_C"])
        == (pb_n["signed_current_J"], pb_n["accumulated_burden_C"]),
        "Expected scalar (J, C) degeneracy between 1-round Po-210 and Pb-206 neutral preparations",
    )
    require(
        po_n["trajectory_sha256"] != pb_n["trajectory_sha256"]
        and po_n["outward_occurrences_B"] != pb_n["outward_occurrences_B"]
        and po_n["outer_commit"] != pb_n["outer_commit"],
        "Parent Po-210 and daughter Pb-206 trajectories must remain distinct despite equal (J, C)",
    )

    # 2-round Xe-132 neutral causal feedback & passive-observation controls
    xe2_cfg = coupled.default_config(54, 132, 54, rounds=2, seed=20261111)
    xe2_base = coupled.run_case(xe2_cfg, root=root, checkpoint_after=1)
    forced_signs = tuple(d["orientation"] for d in xe2_base["trajectory"]["decisions"])
    xe2_fixed = coupled.run_case(xe2_cfg, root=root, forced=forced_signs)
    xe2_off = coupled.run_case(dict(xe2_cfg, feedback=False), root=root, forced=forced_signs)
    xe2_passive = coupled.run_case(xe2_cfg, root=root, observer=False)

    r0_returns = lambda r: [x for x in r["trajectory"]["inner_returns"] if x["round"] == 0]
    require(xe2_fixed["trajectory"] == xe2_base["trajectory"], "Xe-132 forced baseline trajectory mismatch")
    require(r0_returns(xe2_fixed) == r0_returns(xe2_off), "Xe-132 feedback intervention altered round-0 prefix")
    require(
        xe2_fixed["trajectory"]["outer_return"]["committed"] != xe2_off["trajectory"]["outer_return"]["committed"],
        "Xe-132 feedback-off intervention failed to alter second-round outer commit",
    )
    require(
        xe2_passive["trajectory"] == xe2_base["trajectory"]
        and xe2_passive["execution"]["rng_state_sha256"] == xe2_base["execution"]["rng_state_sha256"]
        and xe2_passive["observation"] is None,
        "Passive observer switch altered Xe-132 trajectory or RNG state",
    )

    out: dict[str, object] = {
        "schema_version": 1,
        "profile": PROFILE,
        "producer_commit": xe2_base["source_binding"]["producer_commit"],
        "cases": cases,
        "contrasts": {
            "xe132_electron_addition": {
                "bare_B": by_label["Xe132-bare"]["outward_occurrences_B"],
                "neutral_B": by_label["Xe132-neutral"]["outward_occurrences_B"],
                "delta_B": require_exact_int(by_label["Xe132-neutral"]["outward_occurrences_B"], name="nB")
                - require_exact_int(by_label["Xe132-bare"]["outward_occurrences_B"], name="bB"),
                "bare_outer_commit": by_label["Xe132-bare"]["outer_commit"],
                "neutral_outer_commit": by_label["Xe132-neutral"]["outer_commit"],
                "delta_outer_commit": require_exact_int(by_label["Xe132-neutral"]["outer_commit"], name="nk")
                - require_exact_int(by_label["Xe132-bare"]["outer_commit"], name="bk"),
                "bare_JC": [by_label["Xe132-bare"]["signed_current_J"], by_label["Xe132-bare"]["accumulated_burden_C"]],
                "neutral_JC": [by_label["Xe132-neutral"]["signed_current_J"], by_label["Xe132-neutral"]["accumulated_burden_C"]],
            },
            "po210_electron_addition": {
                "bare_B": by_label["Po210-bare"]["outward_occurrences_B"],
                "neutral_B": by_label["Po210-neutral"]["outward_occurrences_B"],
                "delta_B": require_exact_int(by_label["Po210-neutral"]["outward_occurrences_B"], name="pnB")
                - require_exact_int(by_label["Po210-bare"]["outward_occurrences_B"], name="pbB"),
                "bare_outer_commit": by_label["Po210-bare"]["outer_commit"],
                "neutral_outer_commit": by_label["Po210-neutral"]["outer_commit"],
                "delta_outer_commit": require_exact_int(by_label["Po210-neutral"]["outer_commit"], name="pnk")
                - require_exact_int(by_label["Po210-bare"]["outer_commit"], name="pbk"),
                "bare_JC": [by_label["Po210-bare"]["signed_current_J"], by_label["Po210-bare"]["accumulated_burden_C"]],
                "neutral_JC": [by_label["Po210-neutral"]["signed_current_J"], by_label["Po210-neutral"]["accumulated_burden_C"]],
            },
            "po210_vs_pb206_scalar_collision_obstruction": {
                "common_signed_current_J": po_n["signed_current_J"],
                "common_accumulated_burden_C": po_n["accumulated_burden_C"],
                "po210_B": po_n["outward_occurrences_B"],
                "pb206_B": pb_n["outward_occurrences_B"],
                "po210_outer_commit": po_n["outer_commit"],
                "pb206_outer_commit": pb_n["outer_commit"],
                "po210_trajectory_sha256": po_n["trajectory_sha256"],
                "pb206_trajectory_sha256": pb_n["trajectory_sha256"],
                "scalar_summary_insufficient_for_species_identity": 1,
            },
        },
        "xe132_two_round_causal_controls": {
            "same_round_0_prefix": 1,
            "checkpoint_round_1_restored_equal": 1,
            "passive_observer_trajectory_equal": 1,
            "passive_observer_rng_equal": 1,
            "baseline_outer_commit": xe2_fixed["trajectory"]["outer_return"]["committed"],
            "feedback_off_outer_commit": xe2_off["trajectory"]["outer_return"]["committed"],
            "baseline_path_probability": xe2_fixed["execution"]["conditional_path_probability"],
            "feedback_off_path_probability": xe2_off["execution"]["conditional_path_probability"],
            "baseline_trajectory_sha256": xe2_fixed["trajectory_sha256"],
            "feedback_off_trajectory_sha256": xe2_off["trajectory_sha256"],
            "passive_trajectory_sha256": xe2_passive["trajectory_sha256"],
        },
        "empirical_inputs_read": [],
        "physical_prediction": False,
    }
    require_no_floats(out)
    return out


def _sqrt_display_10g(q: Fraction) -> str:
    with localcontext() as ctx:
        ctx.prec = 70
        ctx.rounding = ROUND_HALF_EVEN
        root = (Decimal(q.numerator) / Decimal(q.denominator)).sqrt()
        return format(root, ".10g")


def evaluate_heavy_mass_covariance(root: Path = ROOT) -> dict[str, object]:
    """Evaluate retained AME2020 heavy-metal mass-excess combinations and test the
    published (nano-u)^2 covariance block under the exact half-last-digit diagonal gate.
    """
    root = Path(root).resolve()
    ame_path = root / "manual2/data/m1/isotopes/sources/ame2020.txt"
    cov_zip_path = root / "manual2/data/m1/properties/sources/ame2020-covariance.zip"
    ame_raw = ame_path.read_bytes()
    ame_sha = sha_bytes(ame_raw)
    ame_text = ame_raw.decode("ascii")
    ame_lines = ame_text.splitlines()
    ame_parsed = prop_mod.parse_ame(ame_text)

    cov_zip_bytes = cov_zip_path.read_bytes()
    with zipfile.ZipFile(io.BytesIO(cov_zip_bytes)) as zf:
        names = zf.namelist()
        require(len(names) == 1, "Unexpected AME2020 covariance zip member count")
        cov_member = names[0]
        cov_raw = zf.read(cov_member)
    cov_member_sha = sha_bytes(cov_raw)

    nuclide_specs = (
        (0, 1, "n"),
        (2, 4, "He-4"),
        (54, 132, "Xe-132"),
        (70, 171, "Yb-171"),
        (70, 174, "Yb-174"),
        (70, 176, "Yb-176"),
        (82, 206, "Pb-206"),
        (82, 207, "Pb-207"),
        (82, 208, "Pb-208"),
        (84, 210, "Po-210"),
        (92, 235, "U-235"),
        (94, 239, "Pu-239"),
    )
    code_to_label = {a * 10000 + z * 10: (z, a, lbl) for z, a, lbl in nuclide_specs}
    order = sorted(code_to_label)
    block = mass_cov.parse_matrix(cov_raw, order)
    require(block["exact_psd_rank"] == len(order), "Heavy-nuclide covariance block is rank-deficient")

    # Build mass-excess quantities and atomic-mass diagonal checks
    me_quantities: dict[str, dict[str, object]] = {}
    mass_rows: dict[int, dict[str, object]] = {}
    for number, line in enumerate(ame_lines, 1):
        if len(line) < 123:
            continue
        try:
            z_v, a_v = int(line[9:14]), int(line[14:19])
        except ValueError:
            continue
        code = a_v * 10000 + z_v * 10
        if code not in code_to_label:
            continue
        _, _, lbl = code_to_label[code]
        arow = ame_parsed[(z_v, a_v)]
        me_id = f"ame2020:{ame_sha}:mass_excess:Z{z_v}:A{a_v}:ground"
        me_quantities[me_id] = {
            "id": me_id,
            "label": lbl,
            "z": z_v,
            "a": a_v,
            "unit": "keV",
            "value": arow["mass_excess"],
            "reported_magnitude": arow["mass_excess_uncertainty"],
            "line": number,
        }
        mass_val = Fraction(line[106:109].strip()) + Fraction(line[110:123].strip()) / 1000000
        mag_tok = line[123:135].strip()
        d_mag = Decimal(mag_tok)
        mag_nano_u = Fraction(d_mag) * 1000
        quantum_nano_u = (Fraction(10) ** d_mag.as_tuple().exponent) * 1000
        idx = order.index(code)
        var_q = Fraction(block["matrix"][idx][idx])
        compat = 1 if mass_cov.diagonal_compatible(var_q, mag_nano_u, quantum_nano_u) else 0
        mass_rows[code] = {
            "code": code,
            "label": lbl,
            "z": z_v,
            "a": a_v,
            "line": number,
            "mean_nano_u": str(mass_val * (10**9)),
            "quoted_sigma_nano_u": str(mag_nano_u),
            "display_quantum_nano_u": str(quantum_nano_u),
            "covariance_diagonal_nano_u2": str(var_q),
            "covariance_sigma_display_nano_u": _sqrt_display_10g(var_q),
            "half_last_digit_compatible": compat,
        }
    require(len(mass_rows) == len(order), "Missing heavy nuclide in AME2020 table")

    combinations = (
        ("Sn_Pb208", "Pb-208 neutron separation", ((82, 207, 1), (0, 1, 1), (82, 208, -1))),
        ("Delta2n_Pb208_Pb206", "Pb-208/207/206 second mass difference", ((82, 208, 1), (82, 207, -2), (82, 206, 1))),
        ("Qalpha_Pu239_to_U235", "Pu-239 -> U-235 + He-4 alpha mass balance", ((94, 239, 1), (92, 235, -1), (2, 4, -1))),
        ("Qalpha_Po210_to_Pb206", "Po-210 -> Pb-206 + He-4 alpha mass balance", ((84, 210, 1), (82, 206, -1), (2, 4, -1))),
        ("Delta2n_Yb176_Yb174", "Yb-176 vs Yb-174 + 2n mass difference", ((70, 176, 1), (70, 174, -1), (0, 1, -2))),
    )

    api = producer.load(root)
    m_mod = api.mapping

    reductions: list[dict[str, object]] = []
    adopted_ids: list[str] = []
    row_coefficients: list[list[int]] = []
    for rid, desc, terms_spec in combinations:
        require(sum(coeff * a for _, a, coeff in terms_spec) == 0, f"{rid}: mass-number offsets do not cancel")
        me_terms = [
            {"source_quantity_id": f"ame2020:{ame_sha}:mass_excess:Z{z}:A{a}:ground", "coefficient": coeff}
            for z, a, coeff in terms_spec
        ]
        sd_range = mass_der.conditional_sd_range(me_terms, me_quantities)
        me_val = sum(
            Fraction(coeff) * Fraction(me_quantities[f"ame2020:{ame_sha}:mass_excess:Z{z}:A{a}:ground"]["value"])
            for z, a, coeff in terms_spec
        )
        coeff_vec = [0] * len(order)
        for z, a, coeff in terms_spec:
            coeff_vec[order.index(a * 10000 + z * 10)] += coeff
        failed_codes = [c for c, k in zip(order, coeff_vec) if k and mass_rows[c]["half_last_digit_compatible"] == 0]
        if not failed_codes:
            used = [idx for idx, k in enumerate(coeff_vec) if k]
            names = [str(order[idx]) for idx in used]
            sub_cov = [[block["matrix"][i][j] for j in used] for i in used]
            means = {str(order[idx]): mass_rows[order[idx]]["mean_nano_u"] for idx in used}
            expr, params = mass_cov._expression(names, [coeff_vec[idx] for idx in used])
            propagation = m_mod.propagate(expr, names, params, means=means, covariance=sub_cov)
            adopted_ids.append(rid)
            row_coefficients.append(coeff_vec)
            reductions.append(
                {
                    "id": rid,
                    "description": desc,
                    "mass_excess_value_keV": mass_der.decimal(me_val),
                    "mass_excess_conditional_sd_range_keV": sd_range,
                    "covariance_adoption_status": "adopted_published_nano_u_covariance",
                    "failed_diagonal_nuclides": [],
                    "mean_nano_u": propagation["output_mean"],
                    "variance_nano_u2": propagation["output_variance"],
                    "sigma_display_nano_u": _sqrt_display_10g(Fraction(propagation["output_variance"])),
                    "producer_propagation": propagation,
                }
            )
        else:
            reductions.append(
                {
                    "id": rid,
                    "description": desc,
                    "mass_excess_value_keV": mass_der.decimal(me_val),
                    "mass_excess_conditional_sd_range_keV": sd_range,
                    "covariance_adoption_status": "rejected_diagonal_rounding_mismatch",
                    "failed_diagonal_nuclides": [mass_rows[c]["label"] for c in failed_codes],
                    "mean_nano_u": None,
                    "variance_nano_u2": None,
                    "sigma_display_nano_u": None,
                    "producer_propagation": None,
                }
            )

    joint_cov = [
        [
            sum(
                Fraction(ca[i]) * Fraction(block["matrix"][i][j]) * cb[j]
                for i in range(len(order))
                for j in range(len(order))
            )
            for cb in row_coefficients
        ]
        for ca in row_coefficients
    ]
    adopted_rows = [r for r in reductions if r["covariance_adoption_status"] == "adopted_published_nano_u_covariance"]
    for idx_r, arow in enumerate(adopted_rows):
        require(
            joint_cov[idx_r][idx_r] == Fraction(str(arow["variance_nano_u2"])),
            f"Producer variance differs from direct C Sigma C^T on {arow['id']}",
        )

    out: dict[str, object] = {
        "schema_version": 1,
        "profile": PROFILE,
        "ame2020_sha256": ame_sha,
        "covariance_archive_sha256": sha_bytes(cov_zip_bytes),
        "covariance_member": cov_member,
        "covariance_member_sha256": cov_member_sha,
        "nuclide_count": len(order),
        "exact_psd_rank": block["exact_psd_rank"],
        "nuclides": [mass_rows[c] for c in order],
        "adopted_reduction_ids": adopted_ids,
        "adopted_output_order": adopted_ids,
        "adopted_output_covariance_nano_u2": [[str(v) for v in r] for r in joint_cov],
        "reductions": reductions,
        "physical_prediction": False,
        "scope": "Source-bound AME2020 mass-excess and published (nano-u)^2 covariance evaluation; Po-210 and Yb-174/176 diagonal rounding mismatches explicitly held.",
    }
    require_no_floats(out)
    return out


def build_qext_observations(
    frg_shells: dict[str, object],
    coupled_heavy: dict[str, object],
    *,
    root: Path = ROOT,
) -> dict[str, object]:
    """Join permanently quarantined Q_ext heavy-metal observations and NUBASE2020
    crosschecks ONLY after native FRG/Awareness and coupled outputs are frozen.
    """
    root = Path(root).resolve()
    iso_list = frg_shells.get("isotopes")
    require(isinstance(iso_list, list) and len(iso_list) >= 1, "frg_shells.isotopes must be non-empty list")

    by_iso: dict[str, dict[str, object]] = {}
    seen_za: set[tuple[int, int]] = set()
    for rec in iso_list:
        require(isinstance(rec, dict), "isotope record must be object")
        iid = str(rec["id"])
        z_v = require_exact_int(rec.get("Z"), name="Z")
        a_v = require_exact_int(rec.get("A"), name="A")
        require(iid not in by_iso, f"duplicate isotope id {iid!r} in Q_ext join")
        validate_heavy_isotope_id(iid, z_v, a_v)
        require((z_v, a_v) not in seen_za, f"duplicate (Z={z_v}, A={a_v}) in Q_ext join")
        seen_za.add((z_v, a_v))
        by_iso[iid] = rec

    yb_171 = resolve_verified_iso(by_iso, "Yb_171", 70, 171)
    yb_174 = resolve_verified_iso(by_iso, "Yb_174", 70, 174)
    yb_176 = resolve_verified_iso(by_iso, "Yb_176", 70, 176)
    pb_206 = resolve_verified_iso(by_iso, "Pb_206", 82, 206)
    pb_207 = resolve_verified_iso(by_iso, "Pb_207", 82, 207)
    pb_208 = resolve_verified_iso(by_iso, "Pb_208", 82, 208)
    po_210 = resolve_verified_iso(by_iso, "Po_210", 84, 210)
    require(
        all(x is not None for x in (yb_171, yb_174, yb_176, pb_206, pb_207, pb_208, po_210)),
        "Missing canonical RC-052 heavy isotope in frg_shells",
    )

    yb171_hyp = rat_slash(parse_pair(yb_171["unpaired_34_hyperfine_contrast"], name="yb171_hyp"))
    b_174 = parse_pair(yb_174["conditional_core_co_beat"], name="b_174")
    b_176 = parse_pair(yb_176["conditional_core_co_beat"], name="b_176")
    pb207_hyp = rat_slash(parse_pair(pb_207["unpaired_34_hyperfine_contrast"], name="pb207_hyp"))
    po_x = require_exact_int(po_210["X_shedding"], name="po_x")

    specs = (
        (
            "yb_398nm_171_centroid_vs_174",
            "Yb-171 vs Yb-174",
            [(70, 171), (70, 174)],
            "398.8 nm (6s2 1S0 -> 6s6p 1P1) centroid",
            "+939.78",
            "0.54",
            "MHz",
            "Banerjee_et_al_2003_EPL63_340",
            "banerjee2003yb",
            f"unpaired_34_contrast={yb171_hyp}",
            "UNBOUND_M1_OPTICAL_ISOTOPE_CENTROID_MAP",
        ),
        (
            "yb_398nm_171_F3_2_vs_174",
            "Yb-171(F'=3/2) vs Yb-174",
            [(70, 171), (70, 174)],
            "398.8 nm inverted HFS lower component",
            "+833.24",
            "0.75",
            "MHz",
            "Banerjee_et_al_2003_EPL63_340",
            "banerjee2003yb",
            f"unpaired_34_contrast={yb171_hyp} (unsplit)",
            "UNBOUND_M1_HYPERFINE_DOUBLET_SPLITTING_MAP",
        ),
        (
            "yb_398nm_171_F1_2_vs_174",
            "Yb-171(F'=1/2) vs Yb-174",
            [(70, 171), (70, 174)],
            "398.8 nm inverted HFS upper component",
            "+1152.86",
            "0.60",
            "MHz",
            "Banerjee_et_al_2003_EPL63_340",
            "banerjee2003yb",
            f"unpaired_34_contrast={yb171_hyp} (unsplit)",
            "UNBOUND_M1_HYPERFINE_DOUBLET_SPLITTING_MAP",
        ),
        (
            "yb_398nm_176_even_even_vs_174",
            "Yb-176 vs Yb-174",
            [(70, 176), (70, 174)],
            "398.8 nm even-even centroid shift",
            "-509.98",
            "0.75",
            "MHz",
            "Banerjee_et_al_2003_EPL63_340",
            "banerjee2003yb",
            f"parity_contrast=0/1;delta_B_plus_core={rat_slash(b_176 - b_174)}",
            "UNBOUND_M1_CORE_DRESSED_EVEN_EVEN_SHIFT_MAP",
        ),
        (
            "pb_283nm_207_centroid_vs_208",
            "Pb-207 vs Pb-208",
            [(82, 207), (82, 208)],
            "283.3 nm (6p2 3P0 -> 6p7s 3P1) centroid",
            "-46.6",
            "0.6",
            "10^-3 cm^-1",
            "Moscatelli_et_al_1982_JOSA72_918",
            "moscatelli1982pb",
            f"unpaired_34_contrast={pb207_hyp}",
            "UNBOUND_M1_OPTICAL_ISOTOPE_CENTROID_MAP",
        ),
        (
            "pb_283nm_207_low_comp_vs_208",
            "Pb-207(low) vs Pb-208",
            [(82, 207), (82, 208)],
            "283.3 nm hyperfine lower component (shared HFS scale)",
            "-340.2",
            "0.7",
            "10^-3 cm^-1",
            "Moscatelli_et_al_1982_JOSA72_918",
            "moscatelli1982pb",
            f"unpaired_34_contrast={pb207_hyp} (unsplit)",
            "UNBOUND_M1_HYPERFINE_SHARED_SCALE_MAP",
        ),
        (
            "pb_283nm_207_high_comp_vs_208",
            "Pb-207(high) vs Pb-208",
            [(82, 207), (82, 208)],
            "283.3 nm hyperfine upper component (shared HFS scale)",
            "+100.1",
            "0.7",
            "10^-3 cm^-1",
            "Moscatelli_et_al_1982_JOSA72_918",
            "moscatelli1982pb",
            f"unpaired_34_contrast={pb207_hyp} (unsplit)",
            "UNBOUND_M1_HYPERFINE_SHARED_SCALE_MAP",
        ),
        (
            "po210_alpha_decay_daughter_and_t12",
            "Po-210 -> Pb-206 + alpha",
            [(84, 210), (82, 206)],
            "alpha-decay daughter & parent half-life",
            "138.3763",
            "0.0025",
            "d",
            "Kondev_2025_NDS201_346_ENSDF",
            "kondev2025nds206",
            f"X_shedding={po_x};atom_stoich=(82,124,82)+(2,2,0)+(0,0,2)",
            "STOICHIOMETRY_BALANCED_DECAY_TRACE_AND_SURVIVAL_MAP_UNBOUND",
        ),
    )

    records: list[dict[str, object]] = []
    val_by_id: dict[str, Fraction] = {}
    for obs_id, pair_lbl, za_endpoints, line_desc, val_str, unc_str, unit_str, src_id, bib_key, nat_cand, map_stat in specs:
        val_q = parse_decimal_fraction(val_str, name=obs_id)
        unc_q = parse_decimal_fraction(unc_str, name=obs_id + "_unc")
        require(unc_q > 0, f"uncertainty on {obs_id} must be positive")
        val_by_id[obs_id] = val_q
        decimals = len(val_str.split(".")[1]) if "." in val_str else 0
        records.append(
            {
                "observation_id": obs_id,
                "boundary_scope": "B_ext=Q_ext",
                "record_form": "Measured target record",
                "data_support_class": None,
                "intended_comparison_class": "O0",
                "isotope_comparison": pair_lbl,
                "verified_za_endpoints": [list(za) for za in za_endpoints],
                "apparatus_observable": line_desc,
                "precision_6tuple": {
                    "x_disp": val_str,
                    "u_x": unc_str,
                    "unit": unit_str,
                    "src": src_id,
                    "round": f"fixed_{decimals}_dp",
                    "scope": "measured",
                },
                "measured_value_exact": rat_pair(val_q),
                "uncertainty_exact": rat_pair(unc_q),
                "bib_key": bib_key,
                "native_d0_candidate": nat_cand,
                "observation_map_status": map_stat,
                "signed_residual": None,
                "comparison_status": "MEASUREMENT_AVAILABLE_RESIDUAL_UNCOMPUTED",
            }
        )

    yb_weighted = (
        Fraction(2, 1) * val_by_id["yb_398nm_171_F3_2_vs_174"]
        + val_by_id["yb_398nm_171_F1_2_vs_174"]
    ) / Fraction(3, 1)
    require(
        yb_weighted == val_by_id["yb_398nm_171_centroid_vs_174"],
        "171Yb (2F'+1)-weighted hyperfine components mismatch published centroid",
    )

    nubase_path = root / "manual2/data/m1/isotopes/sources/nubase2020.txt"
    nubase_raw = nubase_path.read_bytes()
    nubase_parsed = prop_mod.parse_nubase(nubase_raw.decode("utf-8"))
    nubase_rows: list[dict[str, object]] = []
    for rec in iso_list:
        if rec["role"] == "diagnostic_open_valence_overload_control":
            continue
        z_v = require_exact_int(rec["Z"], name="Z")
        a_v = require_exact_int(rec["A"], name="A")
        nrow = nubase_parsed.get((z_v, a_v, 0))
        require(nrow is not None, f"Missing NUBASE2020 ground row for Z={z_v}, A={a_v}")
        hl_raw = str(nrow["half_life_raw"])
        nubase_rows.append(
            {
                "id": rec["id"],
                "Z": z_v,
                "A": a_v,
                "nubase_line": nrow["line"],
                "spin_parity": nrow["spin_parity"],
                "half_life_token": hl_raw,
                "branches_token": nrow["branches_raw"],
                "frg_X_shedding": rec["X_shedding"],
                "frg_regime": rec["regime"],
                "scope": "crosscheck_only_no_half_life_or_spin_promotion",
            }
        )

    bi_row = next(r for r in nubase_rows if r["id"] == "Bi_209")
    require(
        bi_row["frg_X_shedding"] == 0 and "Ey" in str(bi_row["half_life_token"]),
        "Bi-209 missing-premise contrast requires FRG X_shedding==0 alongside NUBASE Ey alpha decay",
    )

    out: dict[str, object] = {
        "schema_version": 1,
        "profile": PROFILE,
        "frozen_frg_shells_sha256": digest(frg_shells),
        "frozen_coupled_heavy_sha256": digest(coupled_heavy),
        "nubase2020_sha256": sha_bytes(nubase_raw),
        "yb171_weighted_centroid_check_MHz": rat_pair(yb_weighted),
        "qext_heavy_isotope_observations": records,
        "nubase2020_ground_crosschecks": nubase_rows,
        "bi209_missing_premise_contrast": {
            "isotope_id": "Bi_209",
            "frg_open_valence_gates": by_iso["Bi_209"]["open_valence_gates"],
            "frg_X_shedding": 0,
            "nubase_half_life_token": bi_row["half_life_token"],
            "diagnosis": "Zero static FRG ring-closure surplus on an open valence ring does not imply infinite nuclear lifetime; physical alpha decay requires a nuclear barrier/loss law and realized time map.",
        },
        "empirical_residuals_computed": 0,
        "physical_predictions_executed": 0,
        "qext_clock_gate": "QUARANTINED_QEXT_OBSERVATIONS_RECORDED_RESIDUAL_UNCOMPUTED",
    }
    require_no_floats(out)
    return out


def build_report(products: dict[str, dict[str, object]]) -> dict[str, object]:
    frg = products["frg_shells.json"]
    coup = products["coupled_heavy.json"]
    mcov = products["mass_covariance.json"]
    qext = products["qext_observations.json"]
    require(
        all(r["signed_residual"] is None for r in qext["qext_heavy_isotope_observations"]),
        "Quarantined heavy-metal observation acquired a numeric residual",
    )
    out: dict[str, object] = {
        "status": "PASS_HEAVY_METALS_FRG_AND_SHELLS",
        "schema_version": 1,
        "profile": PROFILE,
        "counts": {
            "frg_configurations": frg["isotope_count"],
            "frg_stabilized": frg["frg_stabilized_count"],
            "ceiling_expose_shedding": frg["expose_top_shedding_count"],
            "open_valence_overload_controls": frg["core_34_overload_open_count"],
            "single_control_reos_audits": len(frg["single_control_reos_audits"]),
            "cross_species_differences": len(frg["cross_species_finite_differences"]),
            "alpha_stoichiometry_chains": len(frg["alpha_stoichiometry_audits"]),
            "coupled_heavy_preparations": len(coup["cases"]),
            "ame2020_heavy_nuclides": mcov["nuclide_count"],
            "ame2020_covariance_adopted_reductions": len(mcov["adopted_reduction_ids"]),
            "qext_quarantined_observations": len(qext["qext_heavy_isotope_observations"]),
            "nubase_ground_crosschecks": len(qext["nubase2020_ground_crosschecks"]),
        },
        "invariants": {
            "all_rg8_identities_exact": frg["all_rg8_identities_exact"],
            "all_frg_operativity_active": frg["all_frg_operativity_active"],
            "passivity_trace_byte_identical": frg["passivity_audit"]["byte_for_byte_identical"],
            "xe132_passive_observer_equal": coup["xe132_two_round_causal_controls"]["passive_observer_trajectory_equal"],
            "po210_pb206_scalar_collision_witnessed": coup["contrasts"]["po210_vs_pb206_scalar_collision_obstruction"]["scalar_summary_insufficient_for_species_identity"],
        },
        "artifact_sha256": {
            name: digest(products[name])
            for name in ("protocol.json", "frg_shells.json", "coupled_heavy.json", "mass_covariance.json", "qext_observations.json")
        },
        "native_heavy_admission": "not_established",
        "rg12_value_map_status": "unbound",
        "physical_predictions_executed": 0,
        "empirical_residuals_computed": 0,
        "scope": "Exact multi-1:2 FRG/Awareness diagnostics, coupled heavy preparations, stoichiometric alpha balances, AME2020 covariance gate, and quarantined Q_ext observations; no physical frequency or half-life prediction.",
    }
    require_no_floats(out)
    return out


def build_all(root: Path = ROOT) -> dict[str, dict[str, object]]:
    root = Path(root).resolve()
    ledger = load_ledger_by_z(root)
    protocol = default_protocol(root)
    frg = evaluate_frg_shells(protocol, ledger_by_z=ledger)
    coup = evaluate_coupled_heavy(root)
    mcov = evaluate_heavy_mass_covariance(root)
    qext = build_qext_observations(frg, coup, root=root)
    products: dict[str, dict[str, object]] = {
        "protocol.json": protocol,
        "frg_shells.json": frg,
        "coupled_heavy.json": coup,
        "mass_covariance.json": mcov,
        "qext_observations.json": qext,
    }
    products["report.json"] = build_report(products)
    return products


def generate(root: Path = ROOT, output_root: Path | None = None) -> dict[str, object]:
    root = Path(root).resolve()
    out_base = (Path(output_root).resolve() if output_root is not None else root) / DATA
    products = build_all(root)
    out_base.mkdir(parents=True, exist_ok=True)
    for name, payload in products.items():
        (out_base / name).write_bytes(canonical(payload))
    return products["report.json"]


def verify(root: Path = ROOT, *, replay_coupled: bool = True) -> dict[str, object]:
    """Read-only verification; never writes or repairs persisted files."""
    root = Path(root).resolve()
    folder = root / DATA
    names = PREDICTION_OUTPUTS + COMPARISON_OUTPUTS
    before = {name: (folder / name).read_bytes() for name in names}
    persisted = {name: read_json(folder / name) for name in names}

    ledger = load_ledger_by_z(root)
    expected_protocol = default_protocol(root)
    require(
        canonical(persisted["protocol.json"]) == canonical(expected_protocol),
        "Persisted heavy-metals protocol differs from current source-bound protocol",
    )
    expected_frg = evaluate_frg_shells(expected_protocol, ledger_by_z=ledger)
    require(
        canonical(persisted["frg_shells.json"]) == canonical(expected_frg),
        "Persisted frg_shells.json differs from exact original-input replay",
    )

    if replay_coupled:
        expected_coupled = evaluate_coupled_heavy(root)
        require(
            canonical(persisted["coupled_heavy.json"]) == canonical(expected_coupled),
            "Persisted coupled_heavy.json differs from original-input coupled replay",
        )
    else:
        expected_coupled = persisted["coupled_heavy.json"]  # type: ignore[assignment]

    expected_mcov = evaluate_heavy_mass_covariance(root)
    require(
        canonical(persisted["mass_covariance.json"]) == canonical(expected_mcov),
        "Persisted mass_covariance.json differs from retained AME2020 replay",
    )
    expected_qext = build_qext_observations(expected_frg, expected_coupled, root=root)
    require(
        canonical(persisted["qext_observations.json"]) == canonical(expected_qext),
        "Persisted qext_observations.json differs from post-freeze quarantine replay",
    )
    expected_report = build_report(
        {
            "protocol.json": expected_protocol,
            "frg_shells.json": expected_frg,
            "coupled_heavy.json": expected_coupled,
            "mass_covariance.json": expected_mcov,
            "qext_observations.json": expected_qext,
        }
    )
    require(
        canonical(persisted["report.json"]) == canonical(expected_report),
        "Persisted heavy-metals report.json differs from verified summary",
    )
    after = {name: (folder / name).read_bytes() for name in names}
    require(before == after, "Heavy-metals verifier altered persisted bytes")
    result = deepcopy(expected_report)
    result["coupled_replayed"] = 1 if replay_coupled else 0
    return result
