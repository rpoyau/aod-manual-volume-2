#!/usr/bin/env python3
"""R04 METROLOGY M3 Conditional SI Observation Interface, Pre-Freeze Guard, & Uncertainty Evaluator.

Implements spec/METROLOGY.md and checks/check_si_fixture.py for Manual Volume II:
  1. Synthetic arithmetic covariance control:
     A=3 cycles, R=2 cycles, F=100 Hz, M=149 Hz, Var(F)=Var(M)=1 Hz^2, Cov(F,M)=1/2 Hz^2
     -> f=150 Hz, d=+1 Hz, Var(d)=7/4 Hz^2 vs independent control 13/4 Hz^2;
     rejects Cov^2 > Var(F)*Var(M), negative variances, and calibration circularity;
     withholds R <= 0, F <= 0, unmatched state endpoints, and single-return cadence.
  2. Pre-freeze native SHA-256 verification strictly BEFORE reading external Q_ext target JSONs,
     plus negative control proving substitution of external target literals into native input is caught.
  3. Quarantined S3 observation maps for Hellwig 1970 1H maser, BIPM / NIST-F2 133Cs fountain,
     Wineland & Ramsey 1972 2H (shared H-1 reference covariance), and Mathur 1967 / Kramida 2010 3H
     two-tier provenance, emitting state="withheld", signed_residual=null, standard_uncertainty=null
     with reason="spin_multiplet_and_apparatus_gain_map_unbound" under permanent s3=true,
     while preserving the falsified common-gain countermodel (D/H = 3/22, T/H = 3/35).
"""
from __future__ import annotations

import argparse
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path
import re
from typing import Any

ROOT = Path(__file__).resolve().parents[3]

EXPECTED_PRIMARY_SHA256 = "94c8735360f1b2ced1a33c0ca7a4e3008e6db134bf07606fa31b72b9959e6a3f"
EXPECTED_COMPANION_SHA256 = "fa4766d7c1578826ee30bdc2e3234b6edfc297c382bcf97128d3ee05cd78a273"
EXPECTED_COUPLED_HEAVY_SHA256 = "a738d0177ff5447bebbe3eecb846a1ae8cb2583a2e93e3417dfab8debe978505"
EXPECTED_HYP_INV_SHA256 = "487f08751082a1fe528c46350b16153984a54d3c1ea3c517744b5008a5f64b42"
EXPECTED_DT_EXT_SHA256 = "30251fef71a7304b3b71830e6c5110398afe9d1604fde0f919cbf4bcfd489f1a"

FORBIDDEN_TARGET_TOKENS_IN_NATIVE = (
    "1420405751.768",
    "1420405751768",
    "327384352.5222",
    "1636921762611",
    "1516701470.775",
    "60668058831",
    "177550718971",
)


def _require(cond: bool, msg: str) -> None:
    if not cond:
        raise ValueError(msg)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _fmt_q(val: Q) -> str:
    return f"{val.numerator}/{val.denominator}" if val.denominator != 1 else str(val.numerator)


def _assert_zero_float_json(val: Any, path: str = "$") -> None:
    if isinstance(val, float):
        raise ValueError(f"Forbidden IEEE-754 float in JSON at {path}: {val!r}")
    if isinstance(val, dict):
        for k, v in val.items():
            _assert_zero_float_json(v, f"{path}.{k}")
    elif isinstance(val, list):
        for idx, item in enumerate(val):
            _assert_zero_float_json(item, f"{path}[{idx}]")


def _render_json(obj: Any) -> str:
    _assert_zero_float_json(obj)
    return json.dumps(obj, indent=2, sort_keys=True) + "\n"


def normalize_advance_to_cycles(advance_val: Q, phase_unit: str) -> Q:
    """Normalize angular advance to cycles before ratio evaluation (spec/METROLOGY.md:9)."""
    if phase_unit == "cycles":
        return advance_val
    if phase_unit == "tau_radians":
        # Value is supplied in radian units expressed as an exact multiple of tau (1 turn = tau rad);
        # dividing radian advance (k * tau) by tau yields k cycles.
        return advance_val
    raise ValueError(f"Unsupported phase unit {phase_unit!r}; declare 'cycles' or 'tau_radians'")


def evaluate_m3_linear_comparison(
    a_cycles: Q,
    r_cycles: Q,
    f_ref_hz: Q,
    measured_hz: Q,
    matched: bool,
    var_f_hz2: Q,
    var_m_hz2: Q,
    cov_fm_hz2: Q,
    var_a_cyc2: Q = Q(0),
    var_r_cyc2: Q = Q(0),
    cov_ar_cyc2: Q = Q(0),
    target_used_in_gain_calibration: bool = False,
) -> dict[str, Any]:
    """Exact rational M3 phase/frequency map & covariance propagator (spec/METROLOGY.md:8-11)."""
    if target_used_in_gain_calibration:
        raise ValueError("calibration_circularity_detected: target M cannot calibrate gain and test it")
    if min(var_f_hz2, var_m_hz2, var_a_cyc2, var_r_cyc2) < 0:
        raise ValueError("invalid negative variance in M3 covariance matrix")
    if cov_fm_hz2 * cov_fm_hz2 > var_f_hz2 * var_m_hz2:
        raise ValueError("invalid reference/target covariance: Cov(F,M)^2 > Var(F)*Var(M)")
    if cov_ar_cyc2 * cov_ar_cyc2 > var_a_cyc2 * var_r_cyc2:
        raise ValueError("invalid advance covariance: Cov(A,R)^2 > Var(A)*Var(R)")

    if not matched or r_cycles <= 0 or f_ref_hz <= 0:
        reason = (
            "endpoint_state_or_observation_map_unmatched"
            if not matched
            else ("nonpositive_reference_advance_R" if r_cycles <= 0 else "nonpositive_reference_frequency_F")
        )
        return {
            "state": "withheld",
            "inferred_interval_s": None,
            "mapped_frequency_hz": None,
            "signed_residual_hz": None,
            "variance_hz2": None,
            "gradient_d": None,
            "reason": reason,
            "s3": True,
        }

    interval_s = r_cycles / f_ref_hz
    ratio = a_cycles / r_cycles
    mapped_f = ratio * f_ref_hz
    residual_d = mapped_f - measured_hz

    # Exact gradient g = (dd/dA, dd/dR, dd/dF, dd/dM) = (F/R, -A*F/R^2, A/R, -1)
    g_a = f_ref_hz / r_cycles
    g_r = -(a_cycles * f_ref_hz) / (r_cycles * r_cycles)
    g_f = ratio
    g_m = Q(-1)

    variance_d = (
        g_a * g_a * var_a_cyc2
        + g_r * g_r * var_r_cyc2
        + 2 * g_a * g_r * cov_ar_cyc2
        + g_f * g_f * var_f_hz2
        + g_m * g_m * var_m_hz2
        + 2 * g_f * g_m * cov_fm_hz2
    )
    _require(variance_d >= 0, "computed negative residual variance")

    return {
        "state": "evaluated",
        "inferred_interval_s": _fmt_q(interval_s),
        "advance_ratio_A_over_R": _fmt_q(ratio),
        "mapped_frequency_hz": _fmt_q(mapped_f),
        "measured_frequency_hz": _fmt_q(measured_hz),
        "signed_residual_hz": _fmt_q(residual_d),
        "variance_hz2": _fmt_q(variance_d),
        "gradient_d": {
            "dd_dA_hz_per_cycle": _fmt_q(g_a),
            "dd_dR_hz_per_cycle": _fmt_q(g_r),
            "dd_dF_dimensionless": _fmt_q(g_f),
            "dd_dM_dimensionless": _fmt_q(g_m),
        },
        "reason": "exact_first_order_covariance_propagation",
        "s3": True,
    }


def evaluate_inter_return_cadence(return_ticks: list[int]) -> dict[str, Any]:
    """Enforce that 0 or 1 returns in a finite window cannot supply an inter-return cadence."""
    if len(return_ticks) == 0:
        return {"returns": 0, "inter_return_cadence": None, "reason": "no_return_in_window_right_censored"}
    if len(return_ticks) == 1:
        return {
            "returns": 1,
            "first_passage_tick": return_ticks[0],
            "inter_return_cadence": None,
            "reason": "single_return_in_window",
        }
    for i in range(1, len(return_ticks)):
        _require(return_ticks[i] > return_ticks[i - 1], "return_ticks must be strictly increasing")
    span = return_ticks[-1] - return_ticks[0]
    beats = len(return_ticks) - 1
    return {
        "returns": len(return_ticks),
        "beats": beats,
        "first_passage_tick": return_ticks[0],
        "mean_inter_return_ticks": _fmt_q(Q(span, beats)),
        "inter_return_cadence": _fmt_q(Q(beats, span)),
        "reason": "multiple_certified_returns_observed",
    }


def verify_native_freeze_before_targets(
    native_payload_bytes: dict[str, bytes],
    expected_hashes: dict[str, str],
) -> dict[str, Any]:
    """Verify frozen native SHA-256 digests and absence of external target literals BEFORE target read."""
    verified_hashes: dict[str, str] = {}
    for name, raw_b in sorted(native_payload_bytes.items()):
        actual_sha = _sha256_bytes(raw_b)
        if name in expected_hashes and actual_sha != expected_hashes[name]:
            raise ValueError(f"target_substitution_or_post_target_native_mutation_detected: {name} hash mismatch")
        text = raw_b.decode("utf-8")
        for tok in FORBIDDEN_TARGET_TOKENS_IN_NATIVE:
            if re.search(rf"\b{re.escape(tok)}\b", text):
                raise ValueError(
                    f"target_substitution_in_native_input_detected: forbidden target token {tok!r} in {name}"
                )
        verified_hashes[name] = actual_sha
    return {
        "native_freeze_verified": True,
        "verified_native_sha256": verified_hashes,
    }


def build_metrology_outputs(root: Path) -> dict[str, str]:
    # STEP 1: Freeze & verify purely native inputs BEFORE opening external Q_ext JSONs!
    audit_sequence: list[dict[str, Any]] = []
    prim_p = root / "manual2" / "data" / "m1" / "elements_1_118_primary_ledger.csv"
    comp_p = root / "manual2" / "data" / "m1" / "companion_and_target_isotopes.csv"
    coup_p = root / "manual2" / "data" / "m1" / "heavy_metals" / "coupled_heavy.json"
    trace_p = root / "manual2" / "data" / "m1" / "applications" / "hydrogen_before_contact_after_trace.csv"
    ens_p = root / "manual2" / "data" / "m1" / "applications" / "hydrogen_ensemble_and_wait_panel.csv"

    native_bytes = {
        "elements_1_118_primary_ledger.csv": prim_p.read_bytes(),
        "companion_and_target_isotopes.csv": comp_p.read_bytes(),
        "coupled_heavy.json": coup_p.read_bytes(),
        "hydrogen_before_contact_after_trace.csv": trace_p.read_bytes(),
        "hydrogen_ensemble_and_wait_panel.csv": ens_p.read_bytes(),
    }
    freeze_res = verify_native_freeze_before_targets(
        native_bytes,
        {
            "elements_1_118_primary_ledger.csv": EXPECTED_PRIMARY_SHA256,
            "companion_and_target_isotopes.csv": EXPECTED_COMPANION_SHA256,
            "coupled_heavy.json": EXPECTED_COUPLED_HEAVY_SHA256,
        },
    )
    audit_sequence.append({"step": 1, "event": "native_outputs_and_detector_frozen_before_target_read", "ok": True})

    # Negative control: substituting external target literal into native input MUST fail closed!
    tampered_native = dict(native_bytes)
    tampered_native["hydrogen_before_contact_after_trace.csv"] = (
        native_bytes["hydrogen_before_contact_after_trace.csv"] + b"# injected 1420405751.768\n"
    )
    target_sub_caught = False
    target_sub_err = ""
    try:
        verify_native_freeze_before_targets(tampered_native, {})
    except ValueError as exc:
        target_sub_caught = True
        target_sub_err = str(exc)
    _require(target_sub_caught, "Target-substitution negative control failed to trigger!")

    # Also test hash-tampering negative control!
    hash_tamper_caught = False
    try:
        verify_native_freeze_before_targets(
            {"elements_1_118_primary_ledger.csv": native_bytes["elements_1_118_primary_ledger.csv"] + b"\n"},
            {"elements_1_118_primary_ledger.csv": EXPECTED_PRIMARY_SHA256},
        )
    except ValueError:
        hash_tamper_caught = True
    _require(hash_tamper_caught, "Native hash-tamper negative control failed to trigger!")

    # STEP 2: Run Synthetic Arithmetic Covariance & Acceptance Controls (zero isotope data)
    a_c = normalize_advance_to_cycles(Q(3), "cycles")
    r_c = normalize_advance_to_cycles(Q(2), "tau_radians")
    f_c = Q(100)
    m_c = Q(149)
    syn_corr = evaluate_m3_linear_comparison(a_c, r_c, f_c, m_c, True, Q(1), Q(1), Q(1, 2))
    syn_indep = evaluate_m3_linear_comparison(a_c, r_c, f_c, m_c, True, Q(1), Q(1), Q(0))
    _require(
        (syn_corr["mapped_frequency_hz"], syn_corr["signed_residual_hz"], syn_corr["variance_hz2"])
        == ("150", "1", "7/4"),
        f"Synthetic correlated control mismatch: {syn_corr}",
    )
    _require(syn_indep["variance_hz2"] == "13/4", f"Synthetic independent control mismatch: {syn_indep}")

    syn_unmatched = evaluate_m3_linear_comparison(a_c, r_c, f_c, m_c, False, Q(1), Q(1), Q(0))
    syn_zero_r = evaluate_m3_linear_comparison(a_c, Q(0), f_c, m_c, True, Q(1), Q(1), Q(0))
    syn_neg_r = evaluate_m3_linear_comparison(a_c, Q(-1), f_c, m_c, True, Q(1), Q(1), Q(0))
    _require(
        syn_unmatched["state"] == "withheld"
        and syn_unmatched["signed_residual_hz"] is None
        and syn_zero_r["state"] == "withheld"
        and syn_neg_r["state"] == "withheld",
        "Withheld controls failed",
    )

    invalid_cov_caught = False
    try:
        evaluate_m3_linear_comparison(a_c, r_c, f_c, m_c, True, Q(1), Q(1), Q(2))
    except ValueError:
        invalid_cov_caught = True
    _require(invalid_cov_caught, "Invalid covariance Cov=2 > sqrt(1*1) was not rejected")

    circular_cal_caught = False
    try:
        evaluate_m3_linear_comparison(
            a_c, r_c, f_c, m_c, True, Q(1), Q(1), Q(0), target_used_in_gain_calibration=True
        )
    except ValueError:
        circular_cal_caught = True
    _require(circular_cal_caught, "Calibration circularity was not rejected")

    cad_censored = evaluate_inter_return_cadence([])
    cad_single = evaluate_inter_return_cadence([21])
    cad_double = evaluate_inter_return_cadence([21, 40])
    _require(
        cad_censored["inter_return_cadence"] is None
        and cad_single["inter_return_cadence"] is None
        and cad_single["reason"] == "single_return_in_window"
        and cad_double["inter_return_cadence"] == "1/19",
        "Single-return vs two-return cadence controls failed",
    )
    audit_sequence.append({"step": 2, "event": "synthetic_arithmetic_and_negative_controls_verified", "ok": True})

    # STEP 3: Now (and ONLY after freeze verification) read quarantined Q_ext target sources!
    hyp_path = root / "manual2" / "data" / "qext" / "sources" / "hyperfine_target_inventory.json"
    dt_path = root / "manual2" / "data" / "qext" / "sources" / "dt_external_transitions.json"
    _require(_sha256_file(hyp_path) == EXPECTED_HYP_INV_SHA256, "hyperfine_target_inventory.json SHA-256 mismatch")
    _require(_sha256_file(dt_path) == EXPECTED_DT_EXT_SHA256, "dt_external_transitions.json SHA-256 mismatch")
    hyp_inv = json.loads(hyp_path.read_text(encoding="utf-8"))
    dt_ext = json.loads(dt_path.read_text(encoding="utf-8"))
    audit_sequence.append({"step": 3, "event": "quarantined_qext_sources_authenticated_post_freeze", "ok": True})

    tr_by_id = {t["transition_id"]: t for t in hyp_inv["transitions"]}
    dt_by_id = {r["id"]: r for r in dt_ext["records"]}

    h1_tr = tr_by_id["atom:Z001:A001:q0:ground:clock"]
    cs_tr = tr_by_id["atom:Z055:A133:q0:ground:clock"]
    d2_rec = dt_by_id["D2-ground-hfs-WinelandRamsey1972"]
    t3_prim = dt_by_id["T3-ground-hfs-Mathur1967-untranscribed"]
    t3_kram = dt_by_id["T3-ground-hfs-Kramida2010-rescaled-Mathur1967"]

    # Verify exact source values and common-gain countermodel falsification
    nu_h1 = Q(h1_tr["frequency_hz"])
    u_h1 = Q(h1_tr["standard_uncertainty_hz"])
    nu_cs = Q(cs_tr["frequency_hz"])
    nu_d2 = Q(d2_rec["value_hz"])
    u_d2 = Q(d2_rec["uncertainty_hz"])
    nu_t3 = Q(t3_kram["value_hz"])
    u_t3 = Q(t3_kram["uncertainty_hz"])

    _require(nu_h1 == Q(1420405751768, 1000) and u_h1 == Q(2, 1000), "Hellwig 1970 1H value/sigma mismatch")
    _require(nu_cs == Q(9192631770, 1), "BIPM 133Cs defining frequency mismatch")
    _require(nu_d2 == Q(1636921762611, 5000) and u_d2 == Q(17, 10000), "Wineland 1972 2H value/sigma mismatch")
    _require(t3_prim["value_hz"] is None and t3_prim["uncertainty_hz"] is None, "Mathur 1967 primary must remain null")
    _require(nu_t3 == Q(60668058831, 40) and u_t3 == Q(7, 1000), "Kramida 2010 3H value/sigma mismatch")

    # Common-gain countermodel check: D/H = 3/22 and T/H = 3/35 lie strictly outside 50-sigma source envelopes
    dh_model = Q(3, 22)
    th_model = Q(3, 35)
    dh_obs_lo = (nu_d2 - 50 * u_d2) / (nu_h1 + 50 * u_h1)
    th_obs_lo = (nu_t3 - 50 * u_t3) / (nu_h1 + 50 * u_h1)
    _require(dh_model < dh_obs_lo and th_model < th_obs_lo, "Common-gain countermodel envelope check failed")

    synthetic_sidecar = {
        "schema": "aod.manual2.metrology_m3.synthetic_control.v1",
        "spec_ref": "spec/METROLOGY.md:17",
        "inputs": {
            "A_cycles": "3",
            "R_cycles": "2",
            "F_hz": "100",
            "M_hz": "149",
            "var_F_hz2": "1",
            "var_M_hz2": "1",
            "cov_FM_hz2": "1/2",
        },
        "correlated_result": syn_corr,
        "independent_reference_control": syn_indep,
        "acceptance_negative_controls": {
            "unmatched_endpoint_withheld": syn_unmatched,
            "zero_reference_advance_withheld": syn_zero_r,
            "negative_reference_advance_withheld": syn_neg_r,
            "invalid_covariance_rejected": invalid_cov_caught,
            "calibration_circularity_rejected": circular_cal_caught,
            "single_return_cadence_withheld": cad_single,
            "right_censored_window_withheld": cad_censored,
            "two_return_cadence_distinct_from_wait": cad_double,
        },
    }

    def _withheld_map_entry(
        map_id: str,
        isotope_label: str,
        pred_state: str,
        target_state: str,
        apparatus_and_ref: dict[str, Any],
        measured_hz_s: str | None,
        source_unc_hz_s: str | None,
        cov_note: str,
        basis_s: str,
    ) -> dict[str, Any]:
        return {
            "isotope": isotope_label,
            "s3": True,
            "boundary_scope": "B_ext=Q_ext",
            "native_freeze_verified_before_target_read": True,
            "pred_identity_triple": [pred_state, "native_phase_or_current_advance", "finite_declared_window"],
            "target_identity_triple": [target_state, "unperturbed_ground_state_hyperfine_frequency", apparatus_and_ref["conditions"]],
            "identity_triple_matched": False,
            "apparatus_and_reference": apparatus_and_ref,
            "observation_map": {
                "state": "withheld",
                "map_id": map_id,
                "units": "Hz",
                "signed_residual": None,
                "standard_uncertainty": None,
                "uncertainty_note": cov_note,
                "basis": basis_s,
                "reason": "spin_multiplet_and_apparatus_gain_map_unbound",
            },
            "uncertainty_budget_components": {
                "source_standard_uncertainty_hz": source_unc_hz_s,
                "reference_realization_uncertainty_hz": apparatus_and_ref["reference_realization_uncertainty_hz"],
                "shared_reference_covariance_hz2": apparatus_and_ref["shared_reference_covariance_hz2"],
                "native_simulation_sampling_uncertainty": "0_exact_enumeration_in_conditional_pilot",
                "apparatus_gain_and_endpoint_phase_uncertainty": "unavailable_map_unbound",
                "arithmetic_rounding_error": "0_exact_rational",
            },
            "external_target_value_hz": measured_hz_s,
        }

    isotopes_sidecar = {
        "schema": "aod.manual2.metrology_m3.isotopes_sidecar.v1",
        "s3_permanent": True,
        "temporal_reporting_unit": "s (SI second via Cs-133 9192631770 Hz definition; realization uncertainty distinct)",
        "reference_realizations": {
            "bipm_cs133_si_definition": {
                "transition_id": cs_tr["transition_id"],
                "defining_frequency_hz": "9192631770",
                "definition_uncertainty_hz": "0",
                "realization_uncertainty_hz": None,
                "note": "Exact SI unit definition adds zero definition error, whereas any physical Cs beam/fountain realization carries nonzero realization uncertainty.",
            },
            "nbs_iii_cs_beam_in_hellwig1970": {
                "reference_group": "NBS-III_shared_reference",
                "evaluation_count": 2,
                "covariance_status": "shared_reference_quantitative_covariance_not_transcribed",
                "bib_key": "hellwig1970",
            },
            "nist_f2_cs_fountain_benchmark": {
                "apparatus": "NIST-F2 cryogenic caesium fountain",
                "bib_key": "heavner-nist-f2-2014",
                "role": "modern_primary_realization_benchmark_distinct_from_exact_si_definition",
                "realization_uncertainty_transcribed_in_pinned_qext": None,
            },
        },
        "isotope_observation_maps": [
            _withheld_map_entry(
                "m3.manual2.1H.ground_hfs.hellwig1970",
                "1H",
                "atom:Z001:A001:q0:coord0_1_0_1_spin_unresolved",
                "atom:Z001:A001:q0:ground:F0_mF0_to_F1_mF0",
                {
                    "apparatus": "Hydrogen maser (wall, cavity, spin-exchange, Zeeman, 2nd-order Doppler corrected)",
                    "reference": "NBS-III Cs-133 primary standard (shared across 2 evaluations)",
                    "source_id": "hellwig1970",
                    "conditions": h1_tr["conditions"],
                    "corrections_applied_in_source": h1_tr["corrections"],
                    "reference_realization_uncertainty_hz": None,
                    "shared_reference_covariance_hz2": None,
                },
                "1420405751.768",
                "0.002",
                "Hellwig 1970 printed one-sigma 0.002 Hz visually verified (OCR 0.01 Hz rejected); two NBS-III evaluations share reference covariance not separately transcribed; native spin-multiplet and apparatus gain map unbound.",
                "Withheld under Main eq:m3-conditional-si-anchor because native (1,0,1) lacks bound F=0,1 spin-multiplet endpoint detector and calibrated apparatus gain g_a.",
            ),
            _withheld_map_entry(
                "m3.manual2.2H.ground_hfs.wineland1972",
                "2H",
                "atom:Z001:A002:q0:coord0_1_1_1_spin_unresolved",
                "atom:Z001:A002:q0:ground:F1_2_to_F3_2_mF_unspecified_in_abstract",
                {
                    "apparatus": "Atomic deuterium maser referenced to H-1 maser",
                    "reference": "Adopted H-1 maser 1420405751.768 Hz (not independent of H-1 calibration)",
                    "source_id": "wineland-ramsey1972",
                    "conditions": d2_rec["value_role"],
                    "corrections_applied_in_source": ["hydrogen_maser_frequency_ratio_scaling"],
                    "reference_realization_uncertainty_hz": "0.002_on_hellwig1970_H1_anchor_0_stipulated_in_abstract",
                    "shared_reference_covariance_hz2": None,
                },
                "327384352.5222",
                "0.0017",
                "Wineland & Ramsey 1972 327384352.5222(17) Hz depends on adopted H-1 reference (shared-reference covariance required for joint D/H scoring; m_F endpoints not supplied in abstract); native F=1/2,3/2 map unbound.",
                "Withheld under Main eq:m3-conditional-si-anchor: spin-multiplet F=1/2,3/2 endpoints and apparatus gain g_a unbound; D/H shared H-1 reference dependence preserved.",
            ),
            _withheld_map_entry(
                "m3.manual2.3H.ground_hfs.mathur1967_kramida2010",
                "3H",
                "atom:Z001:A003:q0:coord0_1_2_1_Hmu_1_or_2_spin_unresolved",
                "atom:Z001:A003:q0:ground:hfs_two_tier_provenance",
                {
                    "apparatus": "Tritium-to-hydrogen maser comparison (Mathur 1967 primary; Kramida 2010 rescaled evaluation)",
                    "reference": "Primary Mathur 1967 H-1 anchor untranscribed; Kramida 2010 adopted H-1 1420405751.768(1) Hz",
                    "source_id": "mathur1967;kramida2010-hdt",
                    "conditions": "Two-tier provenance: primary equations untranscribed; secondary compilation rescaled",
                    "corrections_applied_in_source": ["kramida2010_hydrogen_reference_rescaling"],
                    "reference_realization_uncertainty_hz": "0.001_in_kramida2010_not_substituted_for_hellwig1970_0.002",
                    "shared_reference_covariance_hz2": None,
                },
                "1516701470.775",
                "0.007",
                "Two-tier provenance retained: Mathur 1967 primary value null (HOLD_PRIMARY_SOURCE_TRANSCRIPTION); Kramida 2010 rescaled 1516701470.775(7) Hz shares H-1 reference; nuclear T_1/2=12.32 y kept distinct; native spin/gain map unbound.",
                "Withheld under Main eq:m3-conditional-si-anchor: spin-multiplet endpoints, 3-body core hinge witness, and apparatus gain g_a unbound.",
            ),
        ],
        "falsified_common_gain_countermodel": {
            "equation_ref": "eq:manual2-property-bridge-family",
            "disposition": "counterexample",
            "s3": True,
            "assumed_3round_bounded_cadences": {"q_H": "1/3", "q_D": "1/22", "q_T": "1/35"},
            "lambda_invariant_predicted_ratios": {"D_over_H": "3/22", "T_over_H": "3/35"},
            "retrospective_target_ratios_exact": {
                "D_over_H_wineland_over_hellwig": _fmt_q(nu_d2 / nu_h1),
                "T_over_H_kramida_over_hellwig": _fmt_q(nu_t3 / nu_h1),
            },
            "excluded_across_all_nonnegative_lambda": True,
            "native_histories_mutated": False,
        },
    }

    eval_report = {
        "schema": "aod.manual2.metrology_m3.evaluation_report.v1",
        "status": "PASS",
        "s3_quarantine_enforced": True,
        "audit_sequence": audit_sequence,
        "native_freeze": freeze_res,
        "negative_controls": {
            "target_substitution_in_native_input_caught": target_sub_caught,
            "target_substitution_error": target_sub_err,
            "native_hash_tamper_caught": hash_tamper_caught,
            "invalid_covariance_caught": invalid_cov_caught,
            "calibration_circularity_caught": circular_cal_caught,
        },
        "synthetic_fixture_summary": {
            "mapped_frequency_hz": "150",
            "signed_residual_hz": "1",
            "correlated_variance_hz2": "7/4",
            "independent_variance_hz2": "13/4",
        },
        "physical_isotopes_evaluated_residuals": 0,
        "physical_isotopes_withheld_count": 3,
        "withheld_reason": "spin_multiplet_and_apparatus_gain_map_unbound",
        "common_gain_countermodel_ratios_rejected": ["3/22", "3/35"],
    }

    return {
        "manual2/evidence/applications/metrology_m3_synthetic_control.json": _render_json(synthetic_sidecar),
        "manual2/evidence/applications/metrology_m3_isotopes_sidecar.json": _render_json(isotopes_sidecar),
        "manual2/evidence/applications/metrology_m3_evaluation_report.json": _render_json(eval_report),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--write", action="store_true", help="Write deterministic M3 metrology JSON sidecars")
    ap.add_argument("--check", action="store_true", help="Verify committed M3 metrology JSON sidecars byte-for-byte")
    args = ap.parse_args(argv)

    root = args.root.resolve()
    outputs = build_metrology_outputs(root)

    if args.write:
        for rel_path, content in sorted(outputs.items()):
            dst = root / rel_path
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(content, encoding="utf-8")

    if args.check or not args.write:
        for rel_path, expected in sorted(outputs.items()):
            dst = root / rel_path
            _require(dst.is_file(), f"Missing M3 metrology sidecar: {dst}")
            actual = dst.read_text(encoding="utf-8")
            _require(actual == expected, f"Byte-for-byte mismatch in {rel_path}")

    rep = json.loads(outputs["manual2/evidence/applications/metrology_m3_evaluation_report.json"])
    print(json.dumps(rep, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
