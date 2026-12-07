#!/usr/bin/env python3
"""Deterministic Z=1..118 cohort reconciliation, HYDROGEN case-record builder, and negative-control validator.

Reads pinned Manual Volume II ledgers without mutating them:
  - manual2/data/m1/elements_1_118_primary_ledger.csv (118 rows, Z=1..118)
  - manual2/data/m1/companion_and_target_isotopes.csv (10 rows)
  - manual2/data/m1/nuclear_reaction_balances.csv (8 rows)
  - manual2/data/qext/qext_isotope_anchors_1_118.csv (118 rows)
  - manual2/data/qext/qext_companion_targets.csv (10 rows)
  - manual2/data/m1/heavy_metals/{frg_shells.json, coupled_heavy.json, qext_observations.json}

Materializes / verifies (--write / --check / --run-negative-controls):
  - manual2/data/m1/applications/elements_1_118_coverage_register.csv
  - manual2/data/m1/applications/cohort_summary.csv
  - manual2/data/m1/applications/cohort_summary.json
  - manual2/data/m1/applications/declared_cases_register.csv
  - manual2/data/m1/applications/hydrogen_before_contact_after_trace.csv
  - manual2/data/m1/applications/hydrogen_ensemble_and_wait_panel.csv
  - manual2/evidence/applications/hydrogen_and_z1_z3_case_records.json
"""
from __future__ import annotations

import argparse
import csv
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[1]

PRIMARY_LEDGER_SHA256 = "94c8735360f1b2ced1a33c0ca7a4e3008e6db134bf07606fa31b72b9959e6a3f"
PRIMARY_LEDGER_GIT_BLOB = "3336b0ccdb306930d896c7dcb75be74064d60e26"
COMPANION_LEDGER_SHA256 = "fa4766d7c1578826ee30bdc2e3234b6edfc297c382bcf97128d3ee05cd78a273"
UPSTREAM_AOD_COMMIT = "50ff2d3911a9a660ec4dede9768db595eb6d6edd"
MANUAL2_BASE_COMMIT = "50efa30876a3c12069eb258adde40c9de741b89f"
COUPLED_PRODUCER_COMMIT = "dc1a434c8fc2b7b958e44d7da63277c7856a8d67"


def _require(cond: bool, msg: str) -> None:
    if not cond:
        raise ValueError(msg)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _git_blob_sha1(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def _read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _render_csv(headers: list[str], rows: list[list[Any]]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(headers)
    for row in rows:
        _require(len(row) == len(headers), f"CSV row width {len(row)} != header width {len(headers)}")
        writer.writerow([str(cell) for cell in row])
    return buf.getvalue()


def _assert_zero_float_json_value(val: Any, path: str = "$") -> None:
    if isinstance(val, float):
        raise ValueError(f"Forbidden IEEE-754 float in JSON at {path}: {val!r}")
    if isinstance(val, dict):
        for k, v in val.items():
            _assert_zero_float_json_value(v, f"{path}.{k}")
    elif isinstance(val, list):
        for idx, item in enumerate(val):
            _assert_zero_float_json_value(item, f"{path}[{idx}]")


def _render_json(obj: Any) -> str:
    _assert_zero_float_json_value(obj)
    return json.dumps(obj, indent=2, sort_keys=True) + "\n"


def _eval_coupled_prep_py(
    z_num: int,
    a_mass: int,
    e_cnt: int,
    rounds: int,
    feedback: int,
    observer: int,
    ori_vec: list[int],
    clear_resp_before_round: int = -1,
) -> dict[str, Any]:
    """Exact pure-rational mirror of manual2/dec/calculus.dec:m2_eval_coupled_prep."""
    n_cnt = a_mass - z_num
    _require(z_num >= 1 and n_cnt >= 0 and e_cnt >= 0 and rounds >= 1, "invalid inventory or rounds")
    k_tot = a_mass + e_cnt
    _require(len(ori_vec) == k_tot * rounds, "orientation vector length mismatch")
    branch_b = 30 * z_num + 68 * n_cnt + 4 * e_cnt
    struct_rd = 2 * branch_b + 1
    rds = [61] * z_num + [137] * n_cnt + [9] * e_cnt

    cur = 1004 + 2 * struct_rd
    contacts = 0
    nodes: list[dict[str, int]] = []
    for idx in range(k_tot):
        snd = k_tot - 1 if idx == 0 else idx - 1
        has_edge = k_tot > 1
        snd_rd = rds[snd]
        if has_edge:
            cur += 2 * (snd_rd + 1)
            contacts += 2
        nodes.append(
            {
                "rd_i": rds[idx],
                "resp": 0,
                "rcd": snd_rd if has_edge else 0,
                "prev_refl": 0,
                "last_refl": 0,
                "div_acc": 0,
            }
        )

    exec_start = cur
    ori_pos = 0
    path_prob = Fraction(1, 1)
    inner_reclosures = 0
    signed_j = 0
    burden_c = 0
    round_commits: list[list[int]] = []
    round_kernels_node0: list[tuple[Fraction, Fraction]] = []
    events: list[dict[str, Any]] = []

    for r in range(rounds):
        if clear_resp_before_round >= 0 and r == clear_resp_before_round:
            for nd in nodes:
                nd["resp"] = 0
        fb_active = 1 if (feedback == 1 or r == 0) else 0
        commits: list[int] = []
        orients: list[int] = []
        for idx in range(k_tot):
            nd = nodes[idx]
            resp = nd["resp"] if fb_active == 1 else 0
            w_pos = 1 + max(0, resp)
            w_neg = 1 + max(0, -resp)
            tot_w = w_pos + w_neg
            ori = ori_vec[ori_pos]
            _require(ori in (-1, 1), f"invalid orientation {ori}")
            ori_pos += 1
            step_p = Fraction(w_pos, tot_w) if ori == 1 else Fraction(w_neg, tot_w)
            if idx == 0:
                round_kernels_node0.append((Fraction(w_pos, tot_w), Fraction(w_neg, tot_w)))
            pace = nd["rd_i"] + (nd["rcd"] + max(0, resp) if fb_active == 1 else 0)
            c_cut = cur + nd["rd_i"] * pace
            path_prob *= step_p
            commits.append(c_cut)
            orients.append(ori)
            events.append(
                {
                    "round": r,
                    "cut": c_cut,
                    "kind": "inner_return",
                    "node": idx,
                    "rd_i": nd["rd_i"],
                    "ori": ori,
                    "signed_j": signed_j,
                    "burden_c": burden_c,
                }
            )
        round_commits.append(commits)
        cur = max(commits) + 1
        inner_reclosures += k_tot
        if k_tot > 1:
            pend: list[tuple[int, int, int, int, int]] = []
            for rcv in range(k_tot):
                snd = k_tot - 1 if rcv == 0 else rcv - 1
                emitted = commits[snd]
                lag = (1 if commits[rcv] <= emitted else 0) - 1
                refl0 = max(0, lag)
                c_end = (emitted + 1) + nodes[snd]["rd_i"] + refl0
                pend.append((c_end, rcv, snd, lag, refl0))
            pend.sort(key=lambda item: (item[0], item[1]))
            for c_end, rcv, snd, lag, refl0 in pend:
                dur = nodes[snd]["rd_i"] + nodes[rcv]["last_refl"] + refl0
                resp_val = orients[snd] * dur * lag
                nodes[rcv] = {
                    "rd_i": nodes[rcv]["rd_i"],
                    "resp": resp_val,
                    "rcd": dur,
                    "prev_refl": nodes[rcv]["last_refl"],
                    "last_refl": refl0,
                    "div_acc": nodes[rcv]["div_acc"] + resp_val,
                }
                nodes[snd]["div_acc"] -= resp_val
                cur = max(cur, c_end + 1)
                contacts += 1
                signed_j += resp_val
                burden_c += abs(resp_val)
                events.append(
                    {
                        "round": r,
                        "cut": c_end,
                        "kind": "settled_contact",
                        "node": rcv,
                        "sender": snd,
                        "lag": lag,
                        "resp": resp_val,
                        "signed_j": signed_j,
                        "burden_c": burden_c,
                    }
                )

    outer_commit = (cur + 1) + struct_rd
    ref_lo = exec_start - 1
    ref_hi = outer_commit
    ref_sq = 61 * 61
    ref_start = ref_lo + 1
    ref_cnt = 0
    oc_cnt = 0
    while ref_start + ref_sq <= ref_hi:
        ref_cnt += 1
        if (ref_start + ref_sq) + 1 + 61 <= ref_hi:
            oc_cnt += 1
        ref_start = ref_start + ref_sq + 1

    has_obs = 1 if (observer == 1 and oc_cnt >= 2) else 0
    cadence_q = Fraction(1, ref_cnt) if has_obs == 1 else None
    div_sum = sum(nd["div_acc"] for nd in nodes)
    _require(div_sum == 0, f"non-zero node divergence sum: {div_sum}")

    return {
        "z": z_num,
        "a": a_mass,
        "e": e_cnt,
        "rounds": rounds,
        "feedback": feedback,
        "observer": observer,
        "branch_b": branch_b,
        "structural_rd": struct_rd,
        "exec_start": exec_start,
        "ref_lo": ref_lo,
        "outer_commit": outer_commit,
        "signed_j": signed_j,
        "burden_c": burden_c,
        "inner_reclosures": inner_reclosures,
        "contact_count": contacts,
        "ref_return_count": ref_cnt,
        "outer_contact_count": oc_cnt,
        "has_observation": has_obs,
        "cadence_q": cadence_q,
        "path_prob": path_prob,
        "round_commits": round_commits,
        "round_kernels_node0": round_kernels_node0,
        "node0_final_resp": nodes[0]["resp"],
        "node_divs": [nd["div_acc"] for nd in nodes],
        "events": events,
    }


def _decode_ori_str(s: str) -> list[int]:
    out: list[int] = []
    for ch in s:
        _require(ch in ("+", "-"), f"invalid orientation char {ch!r}")
        out.append(1 if ch == "+" else -1)
    return out


def _fmt_rat(q: Fraction) -> str:
    return f"{q.numerator}/{q.denominator}"


def validate_primary_and_cohorts(
    primary_rows: list[dict[str, str]],
    companion_rows: list[dict[str, str]],
    qext_118_rows: list[dict[str, str]],
    qext_comp_rows: list[dict[str, str]],
    frg_isotopes: list[dict[str, Any]],
    coupled_heavy_cases: list[dict[str, Any]],
    declared_cases: list[dict[str, Any]],
) -> dict[str, Any]:
    """Validate Z=1..118 uniqueness, completeness, zero double-counting, and non-inflation by replicates."""
    z_list = [int(r["z"]) for r in primary_rows]
    seen_z: set[int] = set()
    dup_z: list[int] = []
    for z_val in z_list:
        if z_val in seen_z:
            dup_z.append(z_val)
        seen_z.add(z_val)
    if dup_z:
        raise ValueError(f"Duplicate Z in primary 118-element roster: {dup_z}")

    expected_z = set(range(1, 119))
    missing_z = sorted(expected_z - seen_z)
    extra_z = sorted(seen_z - expected_z)
    if missing_z or extra_z or len(primary_rows) != 118:
        raise ValueError(f"Primary roster Z=1..118 defect: rows={len(primary_rows)}, missing={missing_z}, extra={extra_z}")

    _require(len(companion_rows) == 10, f"Expected 10 companion rows, got {len(companion_rows)}")
    _require(len(qext_118_rows) == 118, f"Expected 118 qext anchor rows, got {len(qext_118_rows)}")
    _require(len(qext_comp_rows) == 10, f"Expected 10 qext companion rows, got {len(qext_comp_rows)}")
    _require(len(frg_isotopes) == 23, f"Expected 23 heavy FRG rows, got {len(frg_isotopes)}")
    _require(len(coupled_heavy_cases) == 5, f"Expected 5 heavy coupled rows, got {len(coupled_heavy_cases)}")

    # Check case keys: each (cohort_id, case_key_tuple) must be unique inside its cohort,
    # and subordinate replicates must NOT create duplicate case_key_tuples inside a cohort.
    cohort_seen_keys: dict[str, set[tuple[Any, ...]]] = {}
    global_key_to_cohorts: dict[tuple[Any, ...], list[str]] = {}
    for dc in declared_cases:
        cid = dc["cohort_id"]
        key_tuple = (
            int(dc["z"]),
            int(dc["a"]),
            int(dc["e"]),
            dc["state"],
            dc["preparation"],
            dc["observable"],
            dc["boundary_window"],
            dc["construction_version"],
        )
        _require(int(dc["subordinate_run_count"]) >= 0, "negative subordinate_run_count")
        cset = cohort_seen_keys.setdefault(cid, set())
        if key_tuple in cset:
            raise ValueError(f"Replicate or duplicate case key inflated cohort {cid}: {key_tuple}")
        cset.add(key_tuple)
        global_key_to_cohorts.setdefault(key_tuple, []).append(cid)

    # Check exact cohort universe sizes
    expected_universes = {
        "primary_roster_118": 118,
        "reference_bare_neutral_236": 236,
        "light_coupled_pilots": 11,
        "companion_10": 10,
        "heavy_frg_23": 23,
        "heavy_coupled_5": 5,
        "hydrogen_applications_4": 4,
    }
    for cid, exp_n in expected_universes.items():
        got_n = len(cohort_seen_keys.get(cid, set()))
        if got_n != exp_n:
            raise ValueError(f"Cohort {cid} denominator mismatch: got {got_n}, expected {exp_n}")

    # Check exact cross-cohort key sharing: ONLY the 2 H-1 1-round bare/neutral keys are shared
    shared_keys = {k: v for k, v in global_key_to_cohorts.items() if len(v) > 1}
    if len(shared_keys) != 2:
        raise ValueError(f"Expected exactly 2 shared case keys across cohorts (H-1 bare/neutral 1r), got {len(shared_keys)}")
    for k, cohorts in shared_keys.items():
        if sorted(cohorts) != ["light_coupled_pilots", "reference_bare_neutral_236"] or k[0] != 1 or k[1] != 1:
            raise ValueError(f"Unexpected cross-cohort key overlap: {k} -> {cohorts}")

    # Check reference_bare_neutral_236 executed tranche count == 6 (Z=1..3 bare/neutral ONLY)
    ref236_exec = [dc for dc in declared_cases if dc["cohort_id"] == "reference_bare_neutral_236" and int(dc["executed"]) == 1]
    if len(ref236_exec) != 6 or sorted({int(dc["z"]) for dc in ref236_exec}) != [1, 2, 3]:
        raise ValueError("reference_bare_neutral_236 executed tranche must be exactly the 6 Z=1..3 bare/neutral slots")

    return {
        "unique_global_case_keys": len(global_key_to_cohorts),
        "raw_cohort_slot_sum": sum(expected_universes.values()),
        "shared_cross_cohort_key_count": len(shared_keys),
    }


def build_all_artifacts(root: Path) -> dict[str, str]:
    m1_dir = root / "manual2" / "data" / "m1"
    qext_dir = root / "manual2" / "data" / "qext"
    hm_dir = m1_dir / "heavy_metals"

    prim_path = m1_dir / "elements_1_118_primary_ledger.csv"
    comp_path = m1_dir / "companion_and_target_isotopes.csv"
    rxn_path = m1_dir / "nuclear_reaction_balances.csv"
    prim_bytes = prim_path.read_bytes()
    comp_bytes = comp_path.read_bytes()
    _require(_sha256_bytes(prim_bytes) == PRIMARY_LEDGER_SHA256, "elements_1_118_primary_ledger.csv SHA-256 drifted!")
    _require(_git_blob_sha1(prim_bytes) == PRIMARY_LEDGER_GIT_BLOB, "elements_1_118_primary_ledger.csv git blob drifted!")
    _require(_sha256_bytes(comp_bytes) == COMPANION_LEDGER_SHA256, "companion_and_target_isotopes.csv SHA-256 drifted!")

    prim_rows = _read_csv_rows(prim_path)
    comp_rows = _read_csv_rows(comp_path)
    _require(all(bool(r.get("shorthand_compact")) and bool(r.get("shorthand_full")) for r in prim_rows), "Missing shorthand columns in primary ledger!")
    _require(all(bool(r.get("shorthand_compact")) for r in comp_rows), "Missing shorthand_compact column in companion ledger!")
    rxn_rows = _read_csv_rows(rxn_path)
    qext_118_rows = _read_csv_rows(qext_dir / "qext_isotope_anchors_1_118.csv")
    qext_comp_rows = _read_csv_rows(qext_dir / "qext_companion_targets.csv")
    frg_json = json.loads((hm_dir / "frg_shells.json").read_text(encoding="utf-8"))
    coup_heavy_json = json.loads((hm_dir / "coupled_heavy.json").read_text(encoding="utf-8"))
    qext_heavy_obs = json.loads((hm_dir / "qext_observations.json").read_text(encoding="utf-8"))

    frg_isotopes = frg_json["isotopes"]
    coupled_heavy_cases = coup_heavy_json["cases"]

    # Seed 20261111 orientation prefix from roster_1_118.dec:m2_ori_xe132_bare_1r
    ori_seed_str = "---+--++++---+--+-+++++--++--+-----++++--+--+--++---++-+--+-+-+-----+++---+++-+-+-----+++-++-++-+-+-+----+--+---+++-+-+++-+-+-+---++"
    ori_seed = _decode_ori_str(ori_seed_str)

    # Evaluate exact 1-round light pilots & ensembles
    h1_b = _eval_coupled_prep_py(1, 1, 0, 1, 1, 1, ori_seed[:1])
    h1_n = _eval_coupled_prep_py(1, 1, 1, 1, 1, 1, ori_seed[:2])
    h1_n_obs_off = _eval_coupled_prep_py(1, 1, 1, 1, 1, 0, ori_seed[:2])
    h1_n_rev = _eval_coupled_prep_py(1, 1, 1, 1, 1, 1, [-x for x in ori_seed[:2]])
    _require(
        h1_n["outer_commit"] == h1_n_obs_off["outer_commit"] == 5689
        and h1_n["signed_j"] == h1_n_obs_off["signed_j"] == 9
        and h1_n_rev["signed_j"] == -9,
        "1H passivity or orientation reversal check failed",
    )

    d2_b = _eval_coupled_prep_py(1, 2, 0, 1, 1, 1, ori_seed[:2])
    d2_n = _eval_coupled_prep_py(1, 2, 1, 1, 1, 1, ori_seed[:3])
    t3_b = _eval_coupled_prep_py(1, 3, 0, 1, 1, 1, ori_seed[:3])
    t3_n = _eval_coupled_prep_py(1, 3, 1, 1, 1, 1, ori_seed[:4])
    he4_b = _eval_coupled_prep_py(2, 4, 0, 1, 1, 1, ori_seed[:4])
    he4_n = _eval_coupled_prep_py(2, 4, 2, 1, 1, 1, ori_seed[:6])
    li7_b = _eval_coupled_prep_py(3, 7, 0, 1, 1, 1, ori_seed[:7])
    li7_n = _eval_coupled_prep_py(3, 7, 3, 1, 1, 1, ori_seed[:10])

    # 2-round paired cancellation control on "++--" -> Round 3 "++--++"
    ori_h1_3r = _decode_ori_str("++--++")
    h1_2r_cancel = _eval_coupled_prep_py(1, 1, 1, 2, 1, 1, ori_h1_3r[:4])
    h1_3r_retained = _eval_coupled_prep_py(1, 1, 1, 3, 1, 1, ori_h1_3r, clear_resp_before_round=-1)
    h1_3r_zeroed = _eval_coupled_prep_py(1, 1, 1, 3, 1, 1, ori_h1_3r, clear_resp_before_round=2)
    _require(
        h1_2r_cancel["signed_j"] == 0
        and h1_2r_cancel["burden_c"] == 18
        and h1_2r_cancel["outer_commit"] == 10022
        and h1_2r_cancel["node0_final_resp"] == 9,
        "2-round paired cancellation state mismatch",
    )
    _require(
        h1_3r_zeroed["round_kernels_node0"][2] == (Fraction(1, 2), Fraction(1, 2))
        and h1_3r_retained["round_kernels_node0"][2] == (Fraction(10, 11), Fraction(1, 11))
        and h1_3r_zeroed["round_commits"][2][0] == 14222
        and h1_3r_retained["round_commits"][2][0] == 14771
        and h1_3r_zeroed["outer_commit"] == 14355
        and h1_3r_retained["outer_commit"] == 14904
        and (h1_3r_retained["outer_commit"] - h1_3r_zeroed["outer_commit"]) == 549,
        "Round-3 paired cancellation continuation mismatch",
    )

    # Enumerate exact 1-round ensembles for 1H, 2H, 3H neutral and 2-round ensemble for 1H neutral
    def _enum_bins(z_val: int, a_val: int, e_val: int, rnds: int) -> list[dict[str, Any]]:
        nbits = (a_val + e_val) * rnds
        grouped: dict[tuple[int, int, int], dict[str, Any]] = {}
        for mask in range(1 << nbits):
            ovec = [1 if ((mask >> (nbits - 1 - b)) & 1) == 0 else -1 for b in range(nbits)]
            out = _eval_coupled_prep_py(z_val, a_val, e_val, rnds, 1, 1, ovec)
            key = (out["signed_j"], out["burden_c"], out["outer_commit"])
            slot = grouped.setdefault(key, {"paths": 0, "prob": Fraction(0, 1), "cadence_q": out["cadence_q"]})
            slot["paths"] += 1
            slot["prob"] += out["path_prob"]
        res_bins: list[dict[str, Any]] = []
        for (jv, cv, kov), info in sorted(grouped.items()):
            res_bins.append(
                {
                    "signed_j": jv,
                    "burden_c": cv,
                    "outer_commit": kov,
                    "path_count": info["paths"],
                    "exact_mass": _fmt_rat(info["prob"]),
                    "cadence": _fmt_rat(info["cadence_q"]) if info["cadence_q"] is not None else "undefined",
                }
            )
        return res_bins

    bins_1h_1r = _enum_bins(1, 1, 1, 1)
    bins_2h_1r = _enum_bins(1, 2, 1, 1)
    bins_3h_1r = _enum_bins(1, 3, 1, 1)
    bins_1h_2r = _enum_bins(1, 1, 1, 2)
    _require(
        [(b["signed_j"], b["exact_mass"]) for b in bins_1h_1r] == [(-9, "1/2"), (9, "1/2")],
        "1H 1-round -9/+9 equiprobable check failed",
    )
    _require(
        [(b["signed_j"], b["exact_mass"]) for b in bins_2h_1r]
        == [(-70, "1/4"), (-52, "1/4"), (52, "1/4"), (70, "1/4")],
        "2H 1-round 4-bin check failed",
    )
    _require(
        [(b["signed_j"], b["exact_mass"]) for b in bins_3h_1r]
        == [
            (-207, "1/8"),
            (-189, "1/8"),
            (-85, "1/8"),
            (-67, "1/8"),
            (67, "1/8"),
            (85, "1/8"),
            (189, "1/8"),
            (207, "1/8"),
        ],
        "3H 1-round 8-bin check failed",
    )

    # 1. Build hydrogen_before_contact_after_trace.csv
    trace_headers = [
        "row_id",
        "case_id",
        "regime_scope",
        "phase_stage",
        "cut_or_tick",
        "actor",
        "event_kind",
        "chiral_lane",
        "oriented_flux",
        "signed_j_running",
        "burden_c_running",
        "returns_seen",
        "hinge_0h_intact",
        "stopping_or_closure_kind",
    ]
    trace_rows: list[list[Any]] = [
        # Swapped (3:3, 1:2) Reflective 48t chamber trace (before -> contact/0_H flip -> exit -> returns)
        ["TR-CH-01", "1H-swapped-33-12-chamber-control", "DeclaredSandboxNotS3Authenticated", "before_contact", 1, "c1_336+c2_126", "approach_step_q4_1_4", "+1/-1", 0, 0, 0, 0, 1, "active_walk"],
        ["TR-CH-02", "1H-swapped-33-12-chamber-control", "DeclaredSandboxNotS3Authenticated", "contact_entry", 2, "c1_336+c2_126", "s_core_inward_crossing", "+1/-1", -2, -2, 2, 0, 1, "passive_sensor_crossing"],
        ["TR-CH-03", "1H-swapped-33-12-chamber-control", "DeclaredSandboxNotS3Authenticated", "contact_hinge_flip", 4, "c1_336+c2_126", "opposing_contact_and_0H_chiral_flip", "-1/+1", 0, -2, 2, 0, 1, "censored_if_stopped_at_t4"],
        ["TR-CH-04", "1H-swapped-33-12-chamber-control", "DeclaredSandboxNotS3Authenticated", "after_contact_exit", 11, "c1_336+c2_126", "s_core_outward_crossing", "-1/+1", 2, 0, 4, 0, 1, "stokes_net_zero_on_s_core"],
        ["TR-CH-05", "1H-swapped-33-12-chamber-control", "DeclaredSandboxNotS3Authenticated", "after_first_return", 21, "c2_126", "q4_origin_return_bip_1", "-1", 0, 0, 4, 1, 1, "single_return_cadence_undefined"],
        ["TR-CH-06", "1H-swapped-33-12-chamber-control", "DeclaredSandboxNotS3Authenticated", "open_window_end", 24, "c1_336", "open_cavity_horizon_cut", "-1", 0, 0, 4, 1, 1, "c1_right_censored_at_t24"],
        ["TR-CH-07", "1H-swapped-33-12-chamber-control", "DeclaredSandboxNotS3Authenticated", "reflective_reentry", 26, "c1_336+c2_126", "s_core_second_inward_crossing", "+1/+1", -2, -2, 6, 1, 1, "reflective_wall_return"],
        ["TR-CH-08", "1H-swapped-33-12-chamber-control", "DeclaredSandboxNotS3Authenticated", "reflective_exit", 35, "c1_336+c2_126", "s_core_second_outward_crossing", "+1/+1", 2, 0, 8, 1, 1, "stokes_net_zero_on_s_core"],
        ["TR-CH-09", "1H-swapped-33-12-chamber-control", "DeclaredSandboxNotS3Authenticated", "c1_first_return", 37, "c1_336", "q4_origin_return_bip_2", "+1", 0, 0, 8, 2, 1, "c1_single_return_wait_37"],
        ["TR-CH-10", "1H-swapped-33-12-chamber-control", "DeclaredSandboxNotS3Authenticated", "c2_second_return", 40, "c2_126", "q4_origin_return_bip_3_beat_19", "+1", 0, 0, 8, 3, 1, "c2_inter_return_19_vs_wait_21"],
        # Coupled 1H neutral 1-round (seed 20261111) & 2-round->3-round paired cancellation trace
        ["TR-CP-01", "1H-coupled-1round-seed20261111", "ConditionalCoupledRingD0", "before_contact", 1286, "nd0_33+nd1_12", "formation_complete_exec_start", "-1/-1", 0, 0, 0, 0, 1, "initial_rcd_9_61"],
        ["TR-CP-02", "1H-coupled-1round-seed20261111", "ConditionalCoupledRingD0", "inner_return_12", 1916, "nd1_12", "dimon_12_inner_return", "-1", 0, 0, 0, 0, 1, "emits_contact_to_nd0"],
        ["TR-CP-03", "1H-coupled-1round-seed20261111", "ConditionalCoupledRingD0", "contact_settle", 1926, "nd1_12->nd0_33", "lag_minus1_oriented_contact", "-1", 9, 9, 9, 0, 1, "retains_resp_plus9_on_nd0"],
        ["TR-CP-04", "1H-coupled-1round-seed20261111", "ConditionalCoupledRingD0", "inner_return_33", 5556, "nd0_33", "tritrion_33_inner_return", "-1", 0, 9, 9, 1, 1, "single_ref_return_in_window"],
        ["TR-CP-05", "1H-coupled-1round-seed20261111", "ConditionalCoupledRingD0", "after_scheduled_cut", 5689, "outer_ring", "scheduled_outer_stopping_cut", "-1", 0, 9, 9, 1, 1, "scheduled_cut_not_independent_closure"],
        ["TR-PC-01", "1H-coupled-2round-cancellation-control", "ConditionalCoupledRingD0", "round1_negative", 5689, "nd1_12->nd0_33", "round1_contact_minus9", "+1", -9, -9, 9, 1, 1, "after_r1_J_minus9_C_9"],
        ["TR-PC-02", "1H-coupled-2round-cancellation-control", "ConditionalCoupledRingD0", "round2_cancellation", 10022, "nd1_12->nd0_33", "round2_contact_plus9_net_J_zero", "-1", 9, 0, 18, 2, 1, "paired_cancel_J_0_C_18_ret_9"],
        ["TR-PC-03", "1H-coupled-2round-cancellation-control", "ConditionalCoupledRingD0", "round3_memoryless_ctrl", 14355, "nd0_33_resp_zeroed", "kernel_1_2_inner_14222_scheduled_ko", "+1", -9, -9, 27, 3, 1, "surrogate_J0_erases_retention"],
        ["TR-PC-04", "1H-coupled-2round-cancellation-control", "ConditionalCoupledRingD0", "round3_retained_actual", 14904, "nd0_33_resp_plus9", "kernel_10_11_inner_14771_scheduled_ko", "+1", -9, -9, 27, 3, 1, "retained_shift_plus_549_ticks"],
    ]

    # 2. Build hydrogen_ensemble_and_wait_panel.csv
    ens_headers = [
        "row_id",
        "panel_group",
        "isotope_or_control",
        "bin_label",
        "signed_j",
        "burden_c",
        "outer_commit_or_tick",
        "path_count",
        "exact_mass",
        "var_j_exact",
        "cov_j_ko_exact",
        "first_passage_tick",
        "inter_return_ticks",
        "censoring_status",
    ]
    ens_rows: list[list[Any]] = []
    for idx, b in enumerate(bins_1h_1r, 1):
        ens_rows.append([
            f"ENS-1H1R-{idx:02d}", "1round_J_law", "1H_neutral_1r", f"J={b['signed_j']:+d}",
            b["signed_j"], b["burden_c"], b["outer_commit"], b["path_count"], b["exact_mass"],
            "81/1", "0/1", "none", "undefined_single_return", "uncensored_scheduled_cut",
        ])
    for idx, b in enumerate(bins_2h_1r, 1):
        ens_rows.append([
            f"ENS-2H1R-{idx:02d}", "1round_J_law", "2H_neutral_1r", f"J={b['signed_j']:+d}",
            b["signed_j"], b["burden_c"], b["outer_commit"], b["path_count"], b["exact_mass"],
            "3802/1", "0/1", "none", "1/7_cadence_ratio", "uncensored_scheduled_cut",
        ])
    for idx, b in enumerate(bins_3h_1r, 1):
        ens_rows.append([
            f"ENS-3H1R-{idx:02d}", "1round_J_law", "3H_neutral_1r", f"J={b['signed_j']:+d}",
            b["signed_j"], b["burden_c"], b["outer_commit"], b["path_count"], b["exact_mass"],
            "22571/1", "0/1", "none", "1/10_cadence_ratio", "uncensored_scheduled_cut",
        ])
    for idx, b in enumerate(bins_1h_2r, 1):
        ens_rows.append([
            f"ENS-1H2R-{idx:02d}", "2round_1H_joint_law", "1H_neutral_2r", f"J={b['signed_j']:+d},ko={b['outer_commit']}",
            b["signed_j"], b["burden_c"], b["outer_commit"], b["path_count"], b["exact_mass"],
            "162/1", "4941/2", "none", "1/2_cadence_ratio", "uncensored_scheduled_cut",
        ])
    # Chamber wait-time vs censoring vs inter-return rows
    ens_rows.extend([
        ["WAIT-CH-01", "chamber_wait_vs_cadence", "swapped_33_12_open_4t", "c1_336+c2_126_4t", 0, 2, 4, 1, "1/1", "0/1", "0/1", "null", "null", "right_censored_both_at_t4"],
        ["WAIT-CH-02", "chamber_wait_vs_cadence", "swapped_33_12_open_24t", "c1_336_open_24t", 0, 21, 24, 1, "1/1", "0/1", "0/1", "null", "null", "right_censored_c1_at_t24"],
        ["WAIT-CH-03", "chamber_wait_vs_cadence", "swapped_33_12_open_24t", "c2_126_open_24t", 0, 21, 24, 1, "1/1", "0/1", "0/1", "21", "null", "single_return_cadence_undefined"],
        ["WAIT-CH-04", "chamber_wait_vs_cadence", "swapped_33_12_refl_48t", "c1_336_refl_48t", 0, 45, 48, 1, "1/1", "0/1", "0/1", "37", "null", "single_return_cadence_undefined"],
        ["WAIT-CH-05", "chamber_wait_vs_cadence", "swapped_33_12_refl_48t", "c2_126_refl_48t", 0, 45, 48, 1, "1/1", "0/1", "0/1", "21", "19", "two_returns_wait21_ne_period19"],
    ])

    # 3. Build declared_cases_register.csv across all 7 cohorts
    prim_by_z = {int(r["z"]): r for r in prim_rows}
    q118_by_z = {int(r["z"]): r for r in qext_118_rows}
    qcomp_by_id = {r["isotope_id"]: r for r in qext_comp_rows}
    frg_za_set = {(int(r["Z"]), int(r["A"])) for r in frg_isotopes}
    coup_za_set = {(int(r["config"]["z"]), int(r["config"]["a"])) for r in coupled_heavy_cases}
    comp_by_z: dict[int, list[str]] = {}
    for r in comp_rows:
        comp_by_z.setdefault(int(r["z"]), []).append(r["isotope_id"])

    declared_cases: list[dict[str, Any]] = []

    # Cohort 1: primary_roster_118
    for z in range(1, 119):
        pr = prim_by_z[z]
        a_val = int(pr["mass_a"])
        miss = (
            "unparameterized_raw_atomic_driver_missing;spin_multiplet_map_unbound"
            if z == 1
            else "HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS;spin_multiplet_map_unbound"
        )
        declared_cases.append({
            "case_key_id": f"PRIM-Z{z:03d}-A{a_val:03d}",
            "cohort_id": "primary_roster_118",
            "z": z,
            "a": a_val,
            "e": z,
            "state": "ground_ref:coord0_neutral_anchor",
            "preparation": "coord0_frg_ledger_v1",
            "observable": "coord0_seating_and_frg_closure",
            "boundary_window": f"{pr['coord0_ring']}_static_enclosure",
            "construction_version": "m1_roster_v1",
            "subordinate_run_count": 2,
            "prepared": 1,
            "executed": 1,
            "reproducible": 1,
            "physically_admitted": 0,
            "state_matched_comparison": 0,
            "reviewed": 1,
            "missing_premise": miss,
        })

    # Cohort 2: reference_bare_neutral_236 (6 executed Z=1..3 + 230 prepared Z=4..118)
    for z in range(1, 119):
        pr = prim_by_z[z]
        a_val = int(pr["mass_a"])
        is_tranche1 = 1 if z in (1, 2, 3) else 0
        for e_val, tag in ((0, "bare"), (z, "neutral")):
            miss = (
                "scheduled_outer_cut_not_independent_closure;spin_multiplet_map_unbound"
                if is_tranche1 == 1
                else "unscheduled_beyond_z1_z3_tranche1;HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS"
            )
            declared_cases.append({
                "case_key_id": f"REF236-Z{z:03d}-A{a_val:03d}-{tag}",
                "cohort_id": "reference_bare_neutral_236",
                "z": z,
                "a": a_val,
                "e": e_val,
                "state": f"ground_ref:{tag}_ring",
                "preparation": "coupled_1round_seed20261111",
                "observable": "post_formation_J_C_and_scheduled_ko",
                "boundary_window": "1_inner_round_plus_scheduled_outer_RD",
                "construction_version": "m2_coupled_prep_v1",
                "subordinate_run_count": 2 if is_tranche1 == 1 else 0,
                "prepared": 1,
                "executed": is_tranche1,
                "reproducible": is_tranche1,
                "physically_admitted": 0,
                "state_matched_comparison": 0,
                "reviewed": is_tranche1,
                "missing_premise": miss,
            })

    # Cohort 3: light_coupled_pilots (6 1-round H/D/T [2 shared with REF236] + 2 2-round 1H + 3 3-round H/D/T)
    for a_val, sym in ((1, "H1"), (2, "D2"), (3, "T3")):
        for e_val, tag in ((0, "bare"), (1, "neutral")):
            # Notice: for a_val == 1, the 8-tuple key matches REF236-Z001-A001-{bare,neutral} identically!
            declared_cases.append({
                "case_key_id": f"LIGHT-1R-{sym}-{tag}",
                "cohort_id": "light_coupled_pilots",
                "z": 1,
                "a": a_val,
                "e": e_val,
                "state": f"ground_ref:{tag}_ring",
                "preparation": "coupled_1round_seed20261111",
                "observable": "post_formation_J_C_and_scheduled_ko",
                "boundary_window": "1_inner_round_plus_scheduled_outer_RD",
                "construction_version": "m2_coupled_prep_v1",
                "subordinate_run_count": 1 + (1 << (a_val + e_val)),
                "prepared": 1,
                "executed": 1,
                "reproducible": 1,
                "physically_admitted": 0,
                "state_matched_comparison": 0,
                "reviewed": 1,
                "missing_premise": "scheduled_outer_cut_not_independent_closure;spin_multiplet_map_unbound",
            })
    declared_cases.append({
        "case_key_id": "LIGHT-2R-H1-neutral-cov16",
        "cohort_id": "light_coupled_pilots",
        "z": 1,
        "a": 1,
        "e": 1,
        "state": "ground_ref:neutral_ring",
        "preparation": "coupled_2round_16path_and_feedback_ctrl",
        "observable": "joint_J_ko_covariance_and_feedback_shift",
        "boundary_window": "2_inner_rounds_plus_scheduled_outer_RD",
        "construction_version": "m2_coupled_prep_v1",
        "subordinate_run_count": 18,
        "prepared": 1,
        "executed": 1,
        "reproducible": 1,
        "physically_admitted": 0,
        "state_matched_comparison": 0,
        "reviewed": 1,
        "missing_premise": "scheduled_outer_cut_not_independent_closure;spin_multiplet_map_unbound",
    })
    declared_cases.append({
        "case_key_id": "LIGHT-3R-H1-paired-cancellation",
        "cohort_id": "light_coupled_pilots",
        "z": 1,
        "a": 1,
        "e": 1,
        "state": "ground_ref:neutral_ring_paired_J0_C18",
        "preparation": "coupled_2round_cancel_plus_round3_probe",
        "observable": "retained_kernel_10_11_and_ko_14355_to_14904",
        "boundary_window": "3_inner_rounds_plus_scheduled_outer_RD",
        "construction_version": "m2_coupled_prep_v1",
        "subordinate_run_count": 3,
        "prepared": 1,
        "executed": 1,
        "reproducible": 1,
        "physically_admitted": 0,
        "state_matched_comparison": 0,
        "reviewed": 1,
        "missing_premise": "scheduled_outer_cut_not_independent_closure;spin_multiplet_map_unbound",
    })
    for a_val, sym in ((1, "H1"), (2, "D2"), (3, "T3")):
        declared_cases.append({
            "case_key_id": f"LIGHT-3R-{sym}-bridge-countermodel",
            "cohort_id": "light_coupled_pilots",
            "z": 1,
            "a": a_val,
            "e": 1,
            "state": "ground_ref:neutral_ring",
            "preparation": "coupled_3round_common_gain_countermodel",
            "observable": "bounded_cadence_q_and_common_gain_ratio_test",
            "boundary_window": "3_inner_rounds_plus_scheduled_outer_RD",
            "construction_version": "m2_coupled_prep_v1",
            "subordinate_run_count": 3,
            "prepared": 1,
            "executed": 1,
            "reproducible": 1,
            "physically_admitted": 0,
            "state_matched_comparison": 0,
            "reviewed": 1,
            "missing_premise": "common_gain_bridge_falsified_spin_multiplet_map_unbound",
        })

    # Cohort 4: companion_10
    for cr in comp_rows:
        iso_id = cr["isotope_id"]
        z_val = int(cr["z"])
        a_val = int(cr["mass_a"])
        qc = qcomp_by_id[iso_id]
        miss = (
            "target_absent_in_ame2020_nubase2020;HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS"
            if qc["ame_mass_excess_kev"] == "ABSENT"
            else "HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS;spin_multiplet_map_unbound"
        )
        declared_cases.append({
            "case_key_id": f"COMP-{iso_id}",
            "cohort_id": "companion_10",
            "z": z_val,
            "a": a_val,
            "e": z_val,
            "state": f"companion_ref:{cr['record_role']}",
            "preparation": "coord0_frg_companion_ledger_v1",
            "observable": "coord0_seating_hyperfine_34_and_frg_closure",
            "boundary_window": f"{cr['coord0_ring']}_static_enclosure",
            "construction_version": "m1_companion_v1",
            "subordinate_run_count": 2,
            "prepared": 1,
            "executed": 1,
            "reproducible": 1,
            "physically_admitted": 0,
            "state_matched_comparison": 0,
            "reviewed": 1,
            "missing_premise": miss,
        })

    # Cohort 5: heavy_frg_23
    for fr in frg_isotopes:
        declared_cases.append({
            "case_key_id": f"HFRG-{fr['id']}",
            "cohort_id": "heavy_frg_23",
            "z": int(fr["Z"]),
            "a": int(fr["A"]),
            "e": int(fr["Z"]),
            "state": f"heavy_frg:{fr['role']}",
            "preparation": "multi_12_frg_and_single_edge_operativity_v1",
            "observable": "rg8_screening_operativity_and_passivity",
            "boundary_window": f"C_{fr['outer_enclosure_L']}_frg_ring",
            "construction_version": "rc052_sec8_v1",
            "subordinate_run_count": 2,
            "prepared": 1,
            "executed": 1,
            "reproducible": 1,
            "physically_admitted": 0,
            "state_matched_comparison": 0,
            "reviewed": 1,
            "missing_premise": "HOLD_MATTER_I_EXTERNAL_CLOCK_TRANSCRIPTION;HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS",
        })

    # Cohort 6: heavy_coupled_5
    for hc in coupled_heavy_cases:
        lbl = hc["label"]
        cfg = hc["config"]
        sub_runs = 4 if lbl == "Xe132-neutral" else 1
        declared_cases.append({
            "case_key_id": f"HCOUP-{lbl}",
            "cohort_id": "heavy_coupled_5",
            "z": int(cfg["z"]),
            "a": int(cfg["a"]),
            "e": int(cfg["electron_count"]),
            "state": f"heavy_coupled:{lbl}",
            "preparation": "coupled_1round_heavy_dc1a434c",
            "observable": "post_formation_J_C_collision_and_ko",
            "boundary_window": "1_inner_round_plus_scheduled_outer_RD",
            "construction_version": "m2_heavy_pilots_dc1a434c_v1",
            "subordinate_run_count": sub_runs,
            "prepared": 1,
            "executed": 1,
            "reproducible": 1,
            "physically_admitted": 0,
            "state_matched_comparison": 0,
            "reviewed": 1,
            "missing_premise": "scheduled_outer_cut_not_independent_closure;HOLD_MATTER_I_EXTERNAL_CLOCK_TRANSCRIPTION",
        })

    # Cohort 7: hydrogen_applications_4 (3 free-running queue cases + 1 swapped (3:3,1:2) chamber control)
    for a_val, cid in ((1, "1H-neutral-free-run"), (2, "2H-neutral-free-run"), (3, "3H-neutral-free-run")):
        declared_cases.append({
            "case_key_id": f"HAPP-{cid}",
            "cohort_id": "hydrogen_applications_4",
            "z": 1,
            "a": a_val,
            "e": 1,
            "state": "neutral_ground_free_run_candidate",
            "preparation": "unparameterized_joint_atomic_raw_walk",
            "observable": "oriented_flux_return_history_phase_and_wait",
            "boundary_window": "passive_outer_sensor_free_run_window",
            "construction_version": "r04_matter_queue_v1",
            "subordinate_run_count": 0,
            "prepared": 1,
            "executed": 0,
            "reproducible": 0,
            "physically_admitted": 0,
            "state_matched_comparison": 0,
            "reviewed": 1,
            "missing_premise": "unparameterized_raw_atomic_driver_missing;spin_multiplet_map_unbound",
        })
    declared_cases.append({
        "case_key_id": "HAPP-1H-swapped-33-12-chamber-control",
        "cohort_id": "hydrogen_applications_4",
        "z": 1,
        "a": 1,
        "e": 1,
        "state": "sandbox_binary_chiral_336_126_pair",
        "preparation": "swapped_33_12_chamber_sandbox_control",
        "observable": "committed_edges_crossings_0H_flips_and_waits",
        "boundary_window": "open_4t_24t_and_reflective_48t_passive_sensors",
        "construction_version": "aod_chamber_stdlib_v1",
        "subordinate_run_count": 8,
        "prepared": 1,
        "executed": 1,
        "reproducible": 1,
        "physically_admitted": 0,
        "state_matched_comparison": 0,
        "reviewed": 1,
        "missing_premise": "DeclaredSandboxNotS3Authenticated;unparameterized_raw_atomic_driver_missing",
    })

    dedup_stats = validate_primary_and_cohorts(
        prim_rows, comp_rows, qext_118_rows, qext_comp_rows, frg_isotopes, coupled_heavy_cases, declared_cases
    )

    # 4. Build elements_1_118_coverage_register.csv (118 rows, Z=1..118)
    cov_headers = [
        "z",
        "symbol",
        "element_name",
        "primary_nuclide",
        "mass_a",
        "inventory_tuple",
        "coord0_seat_decl",
        "closure_regime",
        "x_shedding_frg",
        "primary_roster_stage",
        "ref236_bare_stage",
        "ref236_neutral_stage",
        "other_cohorts",
        "nubase_half_life_token",
        "qext_anchor_status",
        "physically_admitted",
        "state_matched_comparison",
        "molecular_handoff_status",
        "earliest_missing_premise",
        "owner",
        "next_action",
    ]
    cov_rows: list[list[Any]] = []
    for z in range(1, 119):
        pr = prim_by_z[z]
        qr = q118_by_z[z]
        a_val = int(pr["mass_a"])
        is_z13 = z in (1, 2, 3)
        other_list: list[str] = []
        if z == 1:
            other_list.append("light_coupled_pilots(11);hydrogen_applications_4(4)")
        if z in comp_by_z:
            other_list.append("companion_10:" + "+".join(comp_by_z[z]))
        frg_matches = [r["id"] for r in frg_isotopes if int(r["Z"]) == z]
        if frg_matches:
            other_list.append(f"heavy_frg_23({len(frg_matches)})")
        coup_matches = [r["label"] for r in coupled_heavy_cases if int(r["config"]["z"]) == z]
        if coup_matches:
            other_list.append(f"heavy_coupled_5({len(coup_matches)})")
        other_s = ";".join(other_list) if other_list else "none"
        handoff_s = (
            "reproducible_conditional_constituent_ready_for_vol3"
            if is_z13
            else "static_coord0_ledger_anchor_only"
        )
        miss_s = (
            "unparameterized_raw_atomic_driver_missing;spin_multiplet_map_unbound"
            if z == 1
            else "HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS;spin_multiplet_map_unbound"
        )
        next_s = (
            "bind_unparameterized_raw_atomic_driver_and_spin_multiplet_detector"
            if z == 1
            else (
                "supply_3D_multi_baryon_admission_certificate_for_vol3_molecular_use"
                if is_z13
                else "schedule_coupled_tranche_and_bind_3D_nuclear_chain_witness"
            )
        )
        cov_rows.append([
            z,
            pr["symbol"],
            pr["element_name"],
            pr["nuclide_label"],
            a_val,
            pr["inventory_tuple"],
            pr["coord0_seat_decl"],
            pr["closure_regime"],
            pr["x_shedding_frg"],
            "executed_reproducible_reviewed",
            "executed_tranche1" if is_z13 else "prepared_unscheduled",
            "executed_tranche1" if is_z13 else "prepared_unscheduled",
            other_s,
            qr["nubase_half_life"],
            qr["qext_status"],
            0,
            0,
            handoff_s,
            miss_s,
            "rpoyau/aod-manual-volume-2",
            next_s,
        ])

    # 5. Build cohort_summary.csv & cohort_summary.json
    cohort_order = [
        ("primary_roster_118", "Primary Z=1..118 Coord-0/FRG anchors", 118, "77 stbl + 41 radioactive; 0 overlap with companion_10"),
        ("reference_bare_neutral_236", "236-slot bare/neutral 1-round matrix", 118, "6 executed Z=1..3 (H-1,He-4,Li-7) + 230 prepared"),
        ("light_coupled_pilots", "Light H/D/T 1r(6)+2r(2)+3r(3) pilots", 1, "2 H-1 1r keys shared with ref236 -> 10 unique Z=1..3 1r"),
        ("companion_10", "9 AME/NUBASE companions + Fl-298 target", 7, "6 stbl + 3 radioactive + 1 Fl-298 ABSENT kept in denom"),
        ("heavy_frg_23", "Sec. 7 heavy FRG + Op=1 + passivity", 16, "13 primary + 5 companion + 5 extra (incl. Pb-231 ctrl)"),
        ("heavy_coupled_5", "Heavy coupled Xe-132, Pb-206, Po-210", 3, "Po-210/Pb-206 (250,268) scalar collision + Xe 2r ctrl"),
        ("hydrogen_applications_4", "R04 1H/2H/3H free-run + 3:3/1:2 chamber", 1, "1 sandbox chamber executed; 3 free-run raw-driver held"),
    ]
    csum_headers = [
        "cohort_id",
        "scope_description",
        "distinct_z",
        "universe_denom",
        "prepared",
        "executed",
        "reproducible",
        "physically_admitted",
        "state_matched_comparison",
        "reviewed",
        "overlap_and_missingness_note",
    ]
    csum_csv_rows: list[list[Any]] = []
    cohort_json_rows: list[dict[str, Any]] = []
    for cid, desc, dz, note in cohort_order:
        sub = [dc for dc in declared_cases if dc["cohort_id"] == cid]
        denom = len(sub)
        prep_n = sum(int(dc["prepared"]) for dc in sub)
        exec_n = sum(int(dc["executed"]) for dc in sub)
        repro_n = sum(int(dc["reproducible"]) for dc in sub)
        adm_n = sum(int(dc["physically_admitted"]) for dc in sub)
        cmp_n = sum(int(dc["state_matched_comparison"]) for dc in sub)
        rev_n = sum(int(dc["reviewed"]) for dc in sub)
        csum_csv_rows.append([
            cid, desc, dz, denom,
            f"{prep_n}/{denom}", f"{exec_n}/{denom}", f"{repro_n}/{denom}",
            f"{adm_n}/{denom}", f"{cmp_n}/{denom}", f"{rev_n}/{denom}",
            note,
        ])
        cohort_json_rows.append({
            "cohort_id": cid,
            "description": desc,
            "distinct_z_count": dz,
            "declared_denominator": denom,
            "stages_non_additive": {
                "prepared": {"numerator": prep_n, "denominator": denom, "exact": f"{prep_n}/{denom}"},
                "executed": {"numerator": exec_n, "denominator": denom, "exact": f"{exec_n}/{denom}"},
                "reproducible": {"numerator": repro_n, "denominator": denom, "exact": f"{repro_n}/{denom}"},
                "physically_admitted": {"numerator": adm_n, "denominator": denom, "exact": f"{adm_n}/{denom}"},
                "state_matched_comparison": {"numerator": cmp_n, "denominator": denom, "exact": f"{cmp_n}/{denom}"},
                "reviewed": {"numerator": rev_n, "denominator": denom, "exact": f"{rev_n}/{denom}"},
            },
            "subordinate_runs_total": sum(int(dc["subordinate_run_count"]) for dc in sub),
            "note": note,
        })

    # Deduplicate across all cohorts by 8-tuple case key
    dedup_map: dict[tuple[Any, ...], dict[str, Any]] = {}
    for dc in declared_cases:
        kt = (
            int(dc["z"]), int(dc["a"]), int(dc["e"]),
            dc["state"], dc["preparation"], dc["observable"],
            dc["boundary_window"], dc["construction_version"],
        )
        if kt not in dedup_map:
            dedup_map[kt] = dict(dc)
    dedup_denom = len(dedup_map)
    dedup_prep = sum(int(v["prepared"]) for v in dedup_map.values())
    dedup_exec = sum(int(v["executed"]) for v in dedup_map.values())
    dedup_repro = sum(int(v["reproducible"]) for v in dedup_map.values())
    dedup_adm = sum(int(v["physically_admitted"]) for v in dedup_map.values())
    dedup_cmp = sum(int(v["state_matched_comparison"]) for v in dedup_map.values())
    dedup_rev = sum(int(v["reviewed"]) for v in dedup_map.values())
    _require(
        (dedup_denom, dedup_prep, dedup_exec, dedup_repro, dedup_adm, dedup_cmp, dedup_rev)
        == (405, 405, 172, 172, 0, 0, 175),
        f"Unexpected deduplicated union counts: {(dedup_denom, dedup_prep, dedup_exec, dedup_repro, dedup_adm, dedup_cmp, dedup_rev)}",
    )
    csum_csv_rows.append([
        "deduplicated_union_405",
        "Deduplicated union across all 7 cohorts",
        118,
        dedup_denom,
        f"{dedup_prep}/{dedup_denom}",
        f"{dedup_exec}/{dedup_denom}",
        f"{dedup_repro}/{dedup_denom}",
        f"{dedup_adm}/{dedup_denom}",
        f"{dedup_cmp}/{dedup_denom}",
        f"{dedup_rev}/{dedup_denom}",
        "407 raw slots minus 2 shared H-1 1r keys = 405 unique keys",
    ])

    dc_headers = [
        "case_key_id",
        "cohort_id",
        "z",
        "a",
        "e",
        "state",
        "preparation",
        "observable",
        "boundary_window",
        "construction_version",
        "subordinate_run_count",
        "prepared",
        "executed",
        "reproducible",
        "physically_admitted",
        "state_matched_comparison",
        "reviewed",
        "missing_premise",
    ]
    dc_csv_rows = [[dc[h] for h in dc_headers] for dc in declared_cases]

    cohort_summary_obj = {
        "schema": "aod.manual2.elements_cohort_reconciliation.v1",
        "upstream_aod_commit": UPSTREAM_AOD_COMMIT,
        "manual2_base_commit": MANUAL2_BASE_COMMIT,
        "pinned_sources": {
            "elements_1_118_primary_ledger_csv_sha256": PRIMARY_LEDGER_SHA256,
            "elements_1_118_primary_ledger_git_blob": PRIMARY_LEDGER_GIT_BLOB,
            "companion_and_target_isotopes_csv_sha256": COMPANION_LEDGER_SHA256,
            "primary_rows": 118,
            "companion_rows": 10,
            "reaction_balance_rows": len(rxn_rows),
        },
        "element_coverage": {
            "z_min": 1,
            "z_max": 118,
            "distinct_z_covered": 118,
            "duplicate_z_count": 0,
            "missing_z_count": 0,
            "even_n34_count": 92,
            "odd_n34_count": 26,
            "frg_positive_shedding_z_list": [14, 24, 36, 50, 66, 84, 104],
        },
        "source_token_and_stoichiometry_accounting": {
            "primary_118_nubase_stbl_token_count": sum(1 for r in qext_118_rows if r["nubase_half_life"] == "stbl"),
            "primary_118_nubase_finite_halflife_token_count": sum(1 for r in qext_118_rows if r["nubase_half_life"] != "stbl"),
            "companion_10_ame_nubase_matched_count": 9,
            "companion_10_nubase_stbl_token_count": sum(1 for r in qext_comp_rows if r["nubase_half_life"] == "stbl"),
            "companion_10_absent_target_ids": ["Fl-298"],
            "stoichiometric_carrier_reactions_exact": 8,
            "stoichiometric_heavy_alpha_chains_exact": 5,
            "witnessed_native_nuclear_decay_transitions": 0,
            "stoichiometry_distinct_from_witnessed_decay": True,
            "qext_heavy_quarantined_observations_null_residual": len(qext_heavy_obs["qext_heavy_isotope_observations"]),
        },
        "overlap_reconciliation": {
            "raw_cohort_slot_sum": dedup_stats["raw_cohort_slot_sum"],
            "shared_case_keys_by_reference": [
                "REF236-Z001-A001-bare <-> LIGHT-1R-H1-bare",
                "REF236-Z001-A001-neutral <-> LIGHT-1R-H1-neutral",
            ],
            "shared_case_key_count": dedup_stats["shared_cross_cohort_key_count"],
            "deduplicated_unique_case_keys": dedup_stats["unique_global_case_keys"],
            "unique_1round_light_setups_z1_to_z3": 10,
            "unique_za_nuclide_identities_across_ledgers_and_heavy_frg": 133,
        },
        "cohorts": cohort_json_rows,
        "deduplicated_union": {
            "declared_denominator": dedup_denom,
            "prepared": dedup_prep,
            "executed": dedup_exec,
            "reproducible": dedup_repro,
            "physically_admitted": dedup_adm,
            "state_matched_comparison": dedup_cmp,
            "reviewed": dedup_rev,
            "unexecuted_breakdown": {
                "reference_bare_neutral_236_unscheduled_z4_to_z118": 230,
                "hydrogen_free_run_raw_driver_missing": 3,
                "total_unexecuted": 233,
            },
        },
    }

    # 6. Build immutable 6-block case records JSON under manual2/evidence/applications/
    def _make_coupled_or_free_case_record(
        case_id: str,
        z_v: int,
        a_v: int,
        e_v: int,
        core_rd_str: str,
        prep_eval: dict[str, Any],
        ens_bins: list[dict[str, Any]] | None,
        var_j_str: str,
        chiral_contrast: str | None,
        ext_target_hz: str | None,
        ext_unc_hz: str | None,
        ext_src_id: str,
        inst_ids: list[str],
        vol3_consumers: list[str],
    ) -> dict[str, Any]:
        cad_str = _fmt_rat(prep_eval["cadence_q"]) if prep_eval["cadence_q"] is not None else None
        is_free_run_queue = case_id.endswith("-neutral-free-run")
        return {
            "case_id": case_id,
            "preparation": {
                "case_id": case_id,
                "conditional_pilot_setup_id": f"coupled_1round_seed20261111_Z{z_v}_A{a_v}_E{e_v}",
                "paired_sources": {
                    "aod_commit": UPSTREAM_AOD_COMMIT,
                    "manual2_commit": MANUAL2_BASE_COMMIT,
                    "orientation_producer_commit": COUPLED_PRODUCER_COMMIT,
                },
                "Z": z_v,
                "A": a_v,
                "E": e_v,
                "charge": z_v - e_v,
                "carrier_inventory": [z_v, a_v - z_v, e_v],
                "nuclear_state": "ground_reference" if a_v != 3 else "ground_reference_conditional_Hmu_1_or_2",
                "electronic_state": "neutral_coord0_ground_candidate" if e_v == z_v else "bare_nuclear_core",
                "constituent_instance_ids": inst_ids,
                "constituent_admission_refs": [
                    "manual2/data/m1/primitives_support_table.csv:3:3(RD=61)",
                    "manual2/data/m1/primitives_support_table.csv:3:4(RD=137)" if a_v > z_v else "none_n34_zero",
                    "manual2/data/m1/primitives_support_table.csv:1:2(RD=9)" if e_v > 0 else "none_bare_core",
                ],
                "support_B": prep_eval["branch_b"],
                "duration_types": {
                    "core_rd_rc049": core_rd_str,
                    "structural_outer_rd": prep_eval["structural_rd"],
                    "measured_external_duration": "withheld_si_map_unbound",
                },
                "initial_memory": f"ring_rcd_initialized_at_cursor_{prep_eval['exec_start']}",
                "driver_ref": "manual2/dec/calculus.dec:m2_eval_coupled_prep",
                "schedule_and_seed": "1_inner_round_plus_scheduled_outer_RD_seed_20261111",
                "boundary_orientation": "outward_normal_positive",
                "window_endpoints": [prep_eval["ref_lo"], prep_eval["outer_commit"]],
                "window_inclusion_convention": "(ref_lo, outer_commit]_integer_cuts",
                "observable": "post_formation_signed_current_J_burden_C_and_return_history",
                "censoring_rule": "right_censored_if_fewer_than_1_return_by_window_end;cadence_undefined_if_returns_le_1",
                "anticipated_falsifier": "observer_mutation_or_nonzero_node_divergence_sum_or_unbound_hz_claim",
            },
            "native_observation": {
                "conditional_pilot_run_id": f"run_m2_coupled_Z{z_v}_A{a_v}_E{e_v}_seed20261111",
                "free_running_raw_atomic_run_id": None if is_free_run_queue else "not_requested_bare_or_handoff_slot",
                "ordered_window": [prep_eval["ref_lo"], prep_eval["outer_commit"]],
                "inner_reclosures": prep_eval["inner_reclosures"],
                "committed_contacts": prep_eval["contact_count"],
                "signed_current_J": prep_eval["signed_j"],
                "accumulated_burden_C": prep_eval["burden_c"],
                "node_divergences": prep_eval["node_divs"],
                "node_divergence_sum": 0,
                "rc049_0H_chiral_flip_contrast": chiral_contrast,
                "scheduled_outer_stopping_cut": prep_eval["outer_commit"],
                "outer_stopping_cut_formula": "(fin_st.cursor + 1) + struct_rd",
                "outer_stopping_cut_kind": "scheduled_derived_not_independent_closure",
                "reference_returns_in_window": prep_eval["ref_return_count"],
                "inter_return_cadence": cad_str,
                "observer_passivity": {
                    "observer_on_off_trajectory_identical": 1,
                    "reversed_orientation_negates_signed_J": 1,
                },
            },
            "admission": {
                "constituent_supports_typed": True,
                "multi_baryon_core_tree_certificate": "not_required_A1" if a_v == 1 else "missing_HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS",
                "unparameterized_joint_atomic_closure_certificate": None,
                "outer_certificate": None,
                "last_recorded_conditional_cut": prep_eval["outer_commit"],
                "reusable_conditional_constituent_for_vol3": e_v == z_v and z_v in (1, 2, 3),
                "intended_downstream_consumers": vol3_consumers,
                "missing_prerequisite": (
                    "unparameterized_raw_atomic_driver_missing"
                    if z_v == 1 and is_free_run_queue
                    else ("scheduled_outer_cut_only" if a_v == 1 else "HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS")
                ),
            },
            "ensemble": {
                "method": "exact_path_enumeration" if ens_bins is not None else "seeded_single_path_with_passivity_replay",
                "path_count": (1 << (a_v + e_v)) if ens_bins is not None else 1,
                "exact_total_mass": "1/1" if ens_bins is not None else _fmt_rat(prep_eval["path_prob"]),
                "mean_J": "0/1" if ens_bins is not None else f"{prep_eval['signed_j']}/1",
                "var_J": var_j_str,
                "outcome_bins": ens_bins if ens_bins is not None else [],
                "undefined_values": (
                    ["inter_return_cadence:single_return_in_window"] if prep_eval["cadence_q"] is None else []
                ),
            },
            "measurement_comparison": {
                "boundary_scope": "B_ext=Q_ext",
                "s3_quarantine": True,
                "pred_identity_triple": [
                    f"Z={z_v},A={a_v},E={e_v}:spin_multiplet_unresolved",
                    "post_formation_current_and_scheduled_cut",
                    "finite_native_window_seed20261111",
                ],
                "target_identity_triple": [
                    f"Z={z_v},A={a_v},E={e_v}:ground_hyperfine_endpoints" if ext_target_hz else "no_hyperfine_target_bound",
                    "unperturbed_ground_state_hyperfine_frequency" if ext_target_hz else "none",
                    ext_src_id,
                ],
                "identity_triple_matched": False,
                "map_id": "main:eq:m3-conditional-si-anchor",
                "units": "Hz",
                "native_derived_value": None,
                "external_value_hz": ext_target_hz,
                "external_standard_uncertainty_hz": ext_unc_hz,
                "signed_residual": None,
                "standard_uncertainty": None,
                "state": "withheld",
                "reason": "spin_multiplet_map_unbound",
            },
            "missingness": {
                "free_running_native_execution_status": (
                    "missing_premise" if is_free_run_queue else "conditional_pilot_executed"
                ),
                "missing_premise": (
                    "unparameterized_raw_atomic_driver_missing"
                    if is_free_run_queue
                    else "scheduled_outer_cut_not_independent_closure"
                ),
                "comparison_missing_premise": "spin_multiplet_map_unbound",
                "inter_return_cadence": cad_str,
                "inter_return_cadence_reason": (
                    "single_return_in_window" if cad_str is None else "defined_over_multiple_reference_returns"
                ),
                "zero_count_is_measured_value": True,
            },
        }

    case_records_obj = {
        "schema": "aod.manual2.hydrogen_and_z1_z3_applications.v1",
        "upstream_aod_commit": UPSTREAM_AOD_COMMIT,
        "manual2_base_commit": MANUAL2_BASE_COMMIT,
        "replayed_upstream_controls": {
            "selfhost_05_markov_q4": {
                "source": "dec/examples/selfhost/05_markov_stochastic_convergence.dec",
                "step4_exact_shell_dist": ["1/9", "0/1", "2/3", "0/1", "2/9"],
                "tv4": "25/432",
                "tv10": "871/314928",
                "m4800_closures": 301,
                "backtrack_violations": 0,
            },
            "manual_11_opposing_sensors_336_336": {
                "source": "dec/examples/manual/11_apparatus_opposing_sensors.dec",
                "provenance_tag": "DECLARED_SANDBOX_DEC_MODEL_NOT_S3_AUTHENTICATED",
                "open_24t_digest": "664094811815258491",
                "reflective_48t_digest": "87402033755607018",
                "observer_on_off_committed_edges_identical": 1,
            },
            "manual_12_cluster_sadar_rc049": {
                "source": "dec/examples/manual/12_cluster_sadar_packets_shells.dec",
                "h1_0H_chiral_flip_contrast": "549/1820",
                "d2_0H_chiral_flip_contrast": "11/60",
                "t3_Hmu1_0H_chiral_flip_contrast": "1503/13904",
                "t3_Hmu2_0H_chiral_flip_contrast": "336/3127",
                "rotor_dh_recurrence_ratio": "385/366",
            },
        },
        "swapped_33_12_chamber_control": {
            "case_id": "1H-swapped-33-12-chamber-control",
            "provenance": "DeclaredSandboxNotS3Authenticated",
            "model_status_tag": "DECLARED_SANDBOX_DEC_MODEL_NOT_S3_AUTHENTICATED",
            "supports": ["proton_336(Pi=30,RD=61,c_close=24)", "dimon_126(Pi=4,RD=9,c_close=12)"],
            "runs": {
                "open_4t_censored": {
                    "ticks": 4,
                    "digest": "423788896292106241",
                    "committed_edges_sha256": "803c802cf863a2ff84e2619710f907bc5b77a159753e4b1a7940601634d20144",
                    "committed_edges_bytes": 122,
                    "trace_on_off_byte_identical": 1,
                    "total_returns": 0,
                    "chiral_0H_hinge_flips": 2,
                    "first_return_tick": None,
                    "censoring_reason": "right_censored_at_tick_4",
                },
                "open_24t_seat_a": {
                    "ticks": 24,
                    "digest": "98019625432846622",
                    "committed_edges_sha256": "bd6b53d6e328baa27c14f586c42228c688dd4e505e52d8b2ab54f69fb33c5198",
                    "committed_edges_bytes": 774,
                    "trace_on_off_byte_identical": 1,
                    "s_core_inward": 2,
                    "s_core_outward": 2,
                    "s_core_signed_net": 0,
                    "s_outer_certified_bips": 1,
                    "c1_first_return_tick": None,
                    "c2_first_return_tick": 21,
                    "inter_return_cadence": None,
                    "inter_return_cadence_reason": "single_return_in_window",
                },
                "open_24t_seat_b_swapped_supports": {
                    "ticks": 24,
                    "digest": "655664493595914174",
                    "committed_edges_sha256": "bd6b53d6e328baa27c14f586c42228c688dd4e505e52d8b2ab54f69fb33c5198",
                    "projected_edge_stream_equals_seat_a": 1,
                    "complete_state_digest_differs_from_seat_a": 1,
                    "note": "Identical projected edge stream with distinct internal standing pressure under swapped 3:3/1:2 seating.",
                },
                "reflective_48t_seat_a": {
                    "ticks": 48,
                    "digest": "521326847373195152",
                    "committed_edges_sha256": "cea1ed06138fff091739f4a46a096d579a76894eaa49bf8c30a4ab6756e0f768",
                    "committed_edges_bytes": 1566,
                    "trace_on_off_byte_identical": 1,
                    "s_core_inward": 4,
                    "s_core_outward": 4,
                    "s_outer_certified_bips": 3,
                    "c1_return_ticks": [37],
                    "c2_return_ticks": [21, 40],
                    "c2_first_passage_wait_ticks": 21,
                    "c2_inter_return_period_ticks": 19,
                    "total_hinge_and_wall_0H_flips": 9,
                    "total_shed_events": 90,
                },
            },
        },
        "paired_cancellation_2r_to_3r_control": {
            "orientation_string": "++--++",
            "after_round_2_J": 0,
            "after_round_2_C": 18,
            "after_round_2_compatible_support_retention_nd0": 9,
            "after_round_2_cancelled_export": 9,
            "after_round_2_scheduled_outer_commit": 10022,
            "matches_2round_ensemble_mean_ko_20593_over_2": "(10571 + 10022)/2 == 20593/2",
            "round_3_memoryless_J0_kernel": ["1/2", "1/2"],
            "round_3_retained_kernel": ["10/11", "1/11"],
            "round_3_inner_33_commit_memoryless_to_retained": [14222, 14771],
            "round_3_scheduled_outer_commit_memoryless_to_retained": [14355, 14904],
            "exact_shift_ticks": 549,
            "earlier_prose_hand_sum_reconciliation": "Earlier unexecuted prose wrote 14295 -> 14844 (same +549 shift, omitting the 60-cut lag=0 3:3 pending-settle step 61-1=60 after inner commit 14222 -> 14771); bound in calculus.dec to exact 14355 -> 14904.",
        },
        "cases": [
            _make_coupled_or_free_case_record(
                "1H-neutral-free-run", 1, 1, 1, "61", h1_n, bins_1h_1r, "81/1", "549/1820",
                "1420405751.768", "0.002", "hellwig1970",
                ["H1-inst-alpha:p33_1+e12_1", "H1-inst-beta:p33_2+e12_2"],
                ["H2-two-center", "HD-two-center", "LiH-two-center"],
            ),
            _make_coupled_or_free_case_record(
                "2H-neutral-free-run", 1, 2, 1, "99", d2_n, bins_2h_1r, "3802/1", "11/60",
                "327384352.5222", "0.0017", "wineland-ramsey1972_shared_H1_ref",
                ["D2-inst-alpha:p33_1+n34_1+e12_1"],
                ["HD-two-center"],
            ),
            _make_coupled_or_free_case_record(
                "3H-neutral-free-run", 1, 3, 1, "167_or_168", t3_n, bins_3h_1r, "22571/1", "1503/13904_or_336/3127",
                "1516701470.775", "0.007", "mathur1967_untranscribed;kramida2010_rescaled",
                ["T3-inst-alpha:p33_1+n34_2+e12_1"],
                [],
            ),
            _make_coupled_or_free_case_record(
                "4He-neutral-handoff", 2, 4, 2, "197_min_199_tree", he4_n, None, "unenumerated_64_paths", "0/1",
                None, None, "none",
                ["He4-inst-alpha:p33_2+n34_2+e12_2"],
                ["vol3_closed_shell_inert_control"],
            ),
            _make_coupled_or_free_case_record(
                "7Li-neutral-handoff", 3, 7, 3, "363_min_368_tree", li7_n, None, "unenumerated_1024_paths", "0/1",
                None, None, "none",
                ["Li7-inst-alpha:p33_3+n34_4+e12_3"],
                ["LiH-two-center"],
            ),
            _make_coupled_or_free_case_record(
                "1H-bare-pilot", 1, 1, 0, "61", h1_b, None, "0/1", None,
                None, None, "none_bare_ion",
                ["H1-bare-p33_1"],
                [],
            ),
            _make_coupled_or_free_case_record(
                "4He-bare-pilot", 2, 4, 0, "197_min_199_tree", he4_b, None, "unenumerated_16_paths", None,
                None, None, "none_bare_ion",
                ["He4-bare-p33_2+n34_2"],
                [],
            ),
            _make_coupled_or_free_case_record(
                "7Li-bare-pilot", 3, 7, 0, "363_min_368_tree", li7_b, None, "unenumerated_128_paths", None,
                None, None, "none_bare_ion",
                ["Li7-bare-p33_3+n34_4"],
                [],
            ),
        ],
    }

    return {
        "manual2/data/m1/applications/elements_1_118_coverage_register.csv": _render_csv(cov_headers, cov_rows),
        "manual2/data/m1/applications/cohort_summary.csv": _render_csv(csum_headers, csum_csv_rows),
        "manual2/data/m1/applications/cohort_summary.json": _render_json(cohort_summary_obj),
        "manual2/data/m1/applications/declared_cases_register.csv": _render_csv(dc_headers, dc_csv_rows),
        "manual2/data/m1/applications/hydrogen_before_contact_after_trace.csv": _render_csv(trace_headers, trace_rows),
        "manual2/data/m1/applications/hydrogen_ensemble_and_wait_panel.csv": _render_csv(ens_headers, ens_rows),
        "manual2/evidence/applications/hydrogen_and_z1_z3_case_records.json": _render_json(case_records_obj),
    }


def run_negative_controls(root: Path) -> dict[str, str]:
    m1_dir = root / "manual2" / "data" / "m1"
    qext_dir = root / "manual2" / "data" / "qext"
    hm_dir = m1_dir / "heavy_metals"
    prim_rows = _read_csv_rows(m1_dir / "elements_1_118_primary_ledger.csv")
    comp_rows = _read_csv_rows(m1_dir / "companion_and_target_isotopes.csv")
    q118_rows = _read_csv_rows(qext_dir / "qext_isotope_anchors_1_118.csv")
    qcomp_rows = _read_csv_rows(qext_dir / "qext_companion_targets.csv")
    frg_isotopes = json.loads((hm_dir / "frg_shells.json").read_text(encoding="utf-8"))["isotopes"]
    coup_cases = json.loads((hm_dir / "coupled_heavy.json").read_text(encoding="utf-8"))["cases"]
    dc_rows = _read_csv_rows(m1_dir / "applications" / "declared_cases_register.csv")

    results: dict[str, str] = {}

    # NC1: Duplicated Z in primary roster
    dup_prim = [dict(r) for r in prim_rows]
    dup_prim[14]["z"] = "14"  # collide Z=15 onto Z=14
    try:
        validate_primary_and_cohorts(dup_prim, comp_rows, q118_rows, qcomp_rows, frg_isotopes, coup_cases, dc_rows)
    except ValueError as exc:
        results["duplicate_z_rejected"] = str(exc)
    else:
        raise RuntimeError("NC1 failed: duplicate Z was not rejected")

    # NC2: Missing Z in primary roster
    missing_prim = [dict(r) for r in prim_rows[:-1]]
    try:
        validate_primary_and_cohorts(missing_prim, comp_rows, q118_rows, qcomp_rows, frg_isotopes, coup_cases, dc_rows)
    except ValueError as exc:
        results["missing_z_rejected"] = str(exc)
    else:
        raise RuntimeError("NC2 failed: missing Z was not rejected")

    # NC3: Replicate-inflated cohort denominator
    inflated_dc = [dict(r) for r in dc_rows] + [dict(dc_rows[-1])]
    try:
        validate_primary_and_cohorts(prim_rows, comp_rows, q118_rows, qcomp_rows, frg_isotopes, coup_cases, inflated_dc)
    except ValueError as exc:
        results["replicate_inflated_denominator_rejected"] = str(exc)
    else:
        raise RuntimeError("NC3 failed: replicate-inflated denominator was not rejected")

    # NC4: Substituting a prepared slot or heavy pilot as executed in reference_bare_neutral_236 tranche 1
    bad_tranche_dc = [dict(r) for r in dc_rows]
    for r in bad_tranche_dc:
        if r["case_key_id"] == "REF236-Z054-A132-neutral":
            r["executed"] = "1"
    try:
        validate_primary_and_cohorts(prim_rows, comp_rows, q118_rows, qcomp_rows, frg_isotopes, coup_cases, bad_tranche_dc)
    except ValueError as exc:
        results["intermixed_cohort_tranche_inflation_rejected"] = str(exc)
    else:
        raise RuntimeError("NC4 failed: intermixed cohort tranche inflation was not rejected")

    return results


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--write", action="store_true", help="Write reconciled CSV/JSON artifacts")
    ap.add_argument("--check", action="store_true", help="Verify committed CSV/JSON artifacts byte-for-byte")
    ap.add_argument("--run-negative-controls", action="store_true", help="Execute hostile coverage controls")
    args = ap.parse_args(argv)

    root = args.root.resolve()
    rendered = build_all_artifacts(root)

    if args.write:
        for rel_path, content in sorted(rendered.items()):
            dst = root / rel_path
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(content, encoding="utf-8")

    if args.check or not args.write:
        for rel_path, expected in sorted(rendered.items()):
            dst = root / rel_path
            _require(dst.is_file(), f"Missing reconciled artifact: {dst}")
            actual = dst.read_text(encoding="utf-8")
            _require(actual == expected, f"Byte-for-byte mismatch in {rel_path}")

    nc_res = run_negative_controls(root) if args.run_negative_controls else {}
    summary = json.loads(rendered["manual2/data/m1/applications/cohort_summary.json"])
    print(
        json.dumps(
            {
                "status": "PASS",
                "artifacts_verified": len(rendered),
                "deduplicated_union": summary["deduplicated_union"],
                "negative_controls": nc_res,
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
