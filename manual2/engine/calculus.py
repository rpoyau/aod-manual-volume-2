"""Exact integer & rational calculus for AOD Manual Volume II (Matter I: Elements 1-118).

Zero IEEE-754 floating-point types, literals, or calls appear anywhere in this module.
All rational arithmetic uses fractions.Fraction over exact arbitrary-precision int.
"""
from __future__ import annotations

from fractions import Fraction
from typing import Any

from .roster_1_118 import (
    COMPANION_ISOTOPES,
    ELEMENTS_1_118,
    REACTION_SPECS,
    CompanionIsotopeSpec,
    ElementSpec,
)

# Canonical support primitives: (clause_id, p, q, carrier_role, hinge_symbol, hinge_val)
PRIMITIVE_CLAUSES: tuple[tuple[str, int, int, str, str, int], ...] = (
    ("1:2", 1, 2, "Dimonon (lepton / boundary-link carrier)", "H_mu^[2]", 1),
    ("3:1", 3, 1, "Reference unit-base clause", "H_mu^[1]", 1),
    ("3:2", 3, 2, "Ditrion intermediate clause", "H_mu^[1]", 1),
    ("3:3", 3, 3, "Tritrion (proton core carrier)", "H_mu^[1]", 1),
    ("3:4", 3, 4, "Tetratrion (neutron core carrier)", "H_mu^cyc", 1),
)

# Choice M1-Shell: 7-tier harmonic K..Q architecture
# (tier_idx, shell_code, n_qn, native_2n2, active_table_cap, sub_enclosures_native, active_sub_enclosures, closure_form, ext_subshell_seq)
SHELL_TIERS_M1: tuple[tuple[int, str, int, int, int, str, str, str, str], ...] = (
    (1, "K", 1, 2, 2, "E2 (2)", "E2 (2)", "Minimal Dimonon pair handoff", "1s"),
    (2, "L", 2, 8, 8, "E2 + C6 (2+6)", "E2 + C6 (2+6)", "E2 Duad + C6 Hexon closure", "2s, 2p"),
    (3, "M", 3, 18, 18, "E2 + C6 + C10 (2+6+10)", "E2 + C6 + C10 (2+6+10)", "E2 + C6 Hexon + C10 Decon", "3s, 3p, 3d"),
    (4, "N", 4, 32, 32, "E2 + C6 + C10 + C14 (2+6+10+14)", "E2 + C6 + C10 + C14 (2+6+10+14)", "Concentric 4-subring gate closure", "4s, 4p, 4d, 4f"),
    (5, "O", 5, 50, 32, "E2 + C6 + C10 + C14 + C18", "E2 + C6 + C10 + C14 (2+6+10+14)*", "Lifted multi-hinge active 32-seat return", "5s, 5p, 5d, 5f"),
    (6, "P", 6, 72, 18, "E2..C22", "E2 + C6 + C10 (2+6+10)*", "Actinide / transactinide active 18-seat boundary", "6s, 6p, 6d"),
    (7, "Q", 7, 98, 8, "E2..C26", "E2 + C6 (2+6)*", "Terminal Z=118 active 8-seat boundary", "7s, 7p"),
)

PERIOD_BOUNDS: tuple[tuple[int, int, int, str], ...] = (
    (1, 1, 2, "E2 (K)"),
    (2, 3, 10, "E2 + C6 (L)"),
    (3, 11, 18, "E2 + C6 (M)"),
    (4, 19, 36, "E2 + C10 + C6 (N/M)"),
    (5, 37, 54, "E2 + C10 + C6 (O/N)"),
    (6, 55, 86, "E2 + C14 + C10 + C6 (P/N/O)"),
    (7, 87, 118, "E2 + C14 + C10 + C6 (Q/O/P)"),
)

COORD0_NAMES: dict[int, str] = {
    6: "hexon",
    8: "octon",
    10: "decon",
    12: "dodecon",
    14: "tetradecon",
    16: "hexadecon",
    18: "octadecon",
    20: "icosigon",
    22: "docosigon",
}

C3_FIBRE: int = 3
PI_12: int = 2**1 + 2          # 4
RD_12: int = 2 * PI_12 + 1     # 9
PI_33: int = 3**3 + 3          # 30
RD_33: int = 2 * PI_33 + 1     # 61
PI_34: int = 4**3 + 4          # 68
RD_34: int = 2 * PI_34 + 1     # 137

# Base 3:4 <-> 1:2 chiral beat contrast (matches RC-049 and RC-052): 137/128 - 137/146 = 1233/9344
BASE_34_12_COUNTER: Fraction = Fraction(RD_34, RD_34 - RD_12)
BASE_34_12_CO: Fraction = Fraction(RD_34, RD_34 + RD_12)
BASE_34_12_CONTRAST: Fraction = BASE_34_12_COUNTER - BASE_34_12_CO

# Base 3:3 <-> 1:2 chiral beat contrast: 61/52 - 61/70 = 549/1820
BASE_33_12_COUNTER: Fraction = Fraction(RD_33, RD_33 - RD_12)
BASE_33_12_CO: Fraction = Fraction(RD_33, RD_33 + RD_12)
BASE_33_12_CONTRAST: Fraction = BASE_33_12_COUNTER - BASE_33_12_CO

# C_6 Tetratrion-over-Tritrion pressure drop: 7*min(137,6) - 6*min(61,6) = 42 - 36 = 6 (RC-050 / RC-052)
C6_TETRATRION_DROP: int = 7 * min(RD_34, 6) - 6 * min(RD_33, 6)
THREE_QUARTERS: Fraction = Fraction(3, 4)


def format_rat(val: Fraction | int) -> str:
    q = Fraction(val)
    return f"{q.numerator}/{q.denominator}"


def support_pi(p: int, q: int) -> int:
    if p < 1 or q < 1:
        raise ValueError(f"support_pi requires p,q >= 1, got ({p}, {q})")
    return (q**p) + q


def single_hinge_rd(pi_val: int) -> int:
    return 2 * pi_val + 1


def coord0_gamma_m(m: int) -> int:
    if m == 2:
        return 0
    if m < 3:
        raise ValueError(f"coord0_gamma_m requires m >= 2, got {m}")
    return m * (m + 1) - 6


def coord0_group_for_z(z: int) -> tuple[int, int, int, int, int]:
    """Return (group_m, outer_L, inner_filled, outer_s, open_gates) on Main's Coord-0 ladder."""
    if z < 1:
        raise ValueError(f"Z must be >= 1, got {z}")
    m = 3
    while coord0_gamma_m(m) < z:
        m += 1
    inner_filled = coord0_gamma_m(m - 1)
    outer_l = 2 * m
    outer_s = z - inner_filled
    open_gates = outer_l - outer_s
    return m, outer_l, inner_filled, outer_s, open_gates


def period_seat_for_z(z: int) -> tuple[int, int, int, str]:
    """Return (period, seat_in_period, period_capacity, active_subring_label) under Choice M1-Shell."""
    for p_idx, z_lo, z_hi, label in PERIOD_BOUNDS:
        if z_lo <= z <= z_hi:
            cap = z_hi - z_lo + 1
            seat = z - z_lo + 1
            return p_idx, seat, cap, label
    raise ValueError(f"Z={z} outside Periods 1..7 (1..118)")


def compute_primitives_table() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for clause, p, q, role, hinge_sym, h_val in PRIMITIVE_CLAUSES:
        qp = q**p
        pi_v = support_pi(p, q)
        rd_v = single_hinge_rd(pi_v)
        c6_clip = min(rd_v, 6)
        p_c6 = (p + q) * c6_clip
        q_c6 = (p + q) * max(0, rd_v - 6)
        rows.append(
            {
                "clause": clause,
                "p_order": p,
                "q_base": q,
                "q_pow_p": qp,
                "pi_support": pi_v,
                "hinge_symbol": hinge_sym,
                "hinge_value": h_val,
                "rd_single_hinge": rd_v,
                "c6_clipped_rho": c6_clip,
                "c6_pressure_sup": p_c6,
                "c6_overhang_sup": q_c6,
                "sector_role": role,
            }
        )
    return rows


def compute_shell_tier_table() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    running_active = 0
    for tier_idx, code, n_qn, native_2n2, active_cap, nat_sub, act_sub, form, ext_seq in SHELL_TIERS_M1:
        # Verify exact algebraic identity sum_{l=0}^{n-1} 2*(2*l + 1) == 2 * n^2
        odd_sum = sum(2 * (2 * ell + 1) for ell in range(n_qn))
        if odd_sum != native_2n2 or native_2n2 != 2 * (n_qn * n_qn):
            raise ValueError(f"Tier {code} failed 2n^2 harmonic sum check")
        running_active += active_cap
        rows.append(
            {
                "tier_index": tier_idx,
                "tier_label": f"Tier {tier_idx}",
                "shell_code": f"{code} (n={n_qn})",
                "n_index": n_qn,
                "native_2n2": native_2n2,
                "active_table_cap": f"{active_cap}*" if active_cap != native_2n2 else str(active_cap),
                "active_cap_int": active_cap,
                "cumulative_active_z": running_active,
                "native_subring_partition": nat_sub,
                "active_subring_handoff": act_sub,
                "boundary_closure_form": form,
                "ext_subshell_tag": ext_seq,
            }
        )
    if running_active != 118:
        raise ValueError(f"Active K..Q capacities must sum to 118, got {running_active}")
    return rows


def compute_coord0_ladder(max_m: int = 11) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    running = 0
    for m in range(3, max_m + 1):
        l_ring = 2 * m
        z_start = running + 1
        running += l_ring
        gamma_m = coord0_gamma_m(m)
        if running != gamma_m:
            raise ValueError(f"Coord-0 Gamma_{m} mismatch: {running} != {gamma_m}")
        z_end_active = min(gamma_m, 118)
        rows.append(
            {
                "group_m": m,
                "enclosure_symbol": f"C_{l_ring}",
                "enclosure_L": l_ring,
                "enclosure_name": COORD0_NAMES[l_ring],
                "ring_capacity": l_ring,
                "gamma_prev": gamma_m - l_ring,
                "gamma_m": gamma_m,
                "active_z_span": f"{z_start}..{z_end_active}",
                "ceiling_status": "filled_in_1_118" if gamma_m <= 118 else f"8_unfilled_slots_119..{gamma_m}",
            }
        )
    return rows


def compute_nuclide_metrics(
    z: int,
    symbol: str,
    name: str,
    mass_a: int,
    n_12: int,
    period: int,
    role: str,
    native_note: str,
    ext_tag: str,
) -> dict[str, Any]:
    n_33 = z
    n_34 = mass_a - z
    if n_33 < 1 or n_34 < 0 or n_12 < 0:
        raise ValueError(f"Invalid carrier counts for {symbol}-{mass_a}: ({n_33},{n_34},{n_12})")

    # Carrier supports & unfolded single-hinge sums
    pi_core = n_33 * PI_33 + n_34 * PI_34
    pi_bound = n_12 * PI_12
    pi_total = pi_core + pi_bound
    rd_unfolded_sum = n_33 * RD_33 + n_34 * RD_34 + n_12 * RD_12

    # Conditional core reflection duration bounds (Choice M1-Chain / RC-049)
    baryons = n_33 + n_34
    if baryons == 1:
        rd_core_min = 2 * pi_core + 1
        rd_core_tree = rd_core_min
    else:
        rd_core_min = pi_core + 1
        rd_core_tree = pi_core + (baryons - 1)

    # 3-channel chiral parity (eq:cluster-chiral-parity-split)
    u_33 = n_33 % 2
    u_34 = n_34 % 2
    u_12 = n_12 % 2
    p_34_pairs = n_34 // 2
    n34_parity_label = f"Even ({n_34})" if u_34 == 0 else f"Odd ({n_34})"
    parity_tuple_str = f"({u_33},{u_34},{u_12})"

    # Coord-0 C_{2m} seating & multi-shell FRG / Awareness (RC-052 exact generalization)
    group_m, outer_l, inner_filled, outer_s, open_gates = coord0_group_for_z(z)
    coord0_decl = f"0|-::{z}:{mass_a}:0:{outer_l}<{outer_s}:0:{outer_s}::{outer_l}>"
    rho_gate = Fraction(outer_s, outer_l)
    adm_outer_dwell = 1 if open_gates >= 1 else 0

    rho_outer_12 = min(RD_12, outer_l)
    p_gate_12 = C3_FIBRE * rho_outer_12
    kappa_ring = Fraction(outer_l, outer_l + RD_12)

    if inner_filled == 0:
        # Base m=3 (C_6 hexon, Z=1..6): no inner filled Coord-0 ring below C_6
        t_val_0 = Fraction(n_12 * p_gate_12, 1)
        c_val_cross = -kappa_ring * Fraction(max(0, outer_s - 1) * p_gate_12, 1)
        t_val_x = t_val_0 + c_val_cross
        rg8_resid = (t_val_x - t_val_0) - c_val_cross
        frg_screening = t_val_x / t_val_0
        frg_co_beat = t_val_x / (t_val_x + Fraction(p_gate_12, 1))
        reos_lambda = Fraction(open_gates, outer_l)
        # Base C_6 shell closure capacity C_close(C_6) = 18
        p_load = C6_TETRATRION_DROP * max(0, n_34 - n_33) + (1 - adm_outer_dwell) * 18
        c_close_ref = 18
        delta_close = p_load - c_close_ref
        x_shed = max(0, delta_close)
        frg_op = 1 if outer_s > 1 else 0
    else:
        # Multi-shell m >= 4 (Z >= 7): exact RC-052 FRG + REOS equations!
        t_val_0 = Fraction(n_33 * p_gate_12, 1)
        c_val_cross = -(
            Fraction(inner_filled * p_gate_12, 1)
            + kappa_ring * Fraction((outer_s - 1) * p_gate_12, 1)
        )
        t_val_x = t_val_0 + c_val_cross
        rg8_resid = (t_val_x - t_val_0) - c_val_cross
        frg_screening = t_val_x / t_val_0
        frg_co_beat = t_val_x / (t_val_x + Fraction(p_gate_12, 1))
        inner_prev_l = 2 * (group_m - 1)
        reos_lambda = (Fraction(1, 1) - rho_gate) / Fraction(outer_l - inner_prev_l, 1)
        excess_34 = n_34 - n_33
        p_excess_34 = C6_TETRATRION_DROP * excess_34
        p_outer_sat = (1 - adm_outer_dwell) * (p_gate_12 * outer_l)
        p_load = p_excess_34 + p_outer_sat
        c_close_ref = C6_TETRATRION_DROP * inner_filled
        delta_close = p_load - c_close_ref
        x_shed = max(0, delta_close)
        frg_op = 1 if t_val_x != t_val_0 else 0

    if rg8_resid != 0 or t_val_x <= 0:
        raise ValueError(f"FRG RG8 identity failed on {symbol}-{mass_a}")

    valence_s1_s2 = THREE_QUARTERS * frg_co_beat
    hyperfine_34_contrast = (
        frg_screening * BASE_34_12_CONTRAST if u_34 == 1 else Fraction(0, 1)
    )
    paired_34_standing_c6 = (2 * p_34_pairs) * (C3_FIBRE * min(RD_34, outer_l))

    if x_shed > 0:
        sheddic_route = f"C_{outer_l}->Expose_top" if adm_outer_dwell == 0 else f"C_{outer_l}_excess_34"
        closure_regime = (
            "CEILING_SATURATED_EXPOSE_TOP_SHEDDING"
            if adm_outer_dwell == 0 and inner_filled > 0
            else "EXCESS_BURDEN_SHEDDING_ACTIVE"
        )
    else:
        sheddic_route = "retained (X=0)"
        if inner_filled == 0:
            closure_regime = "BASE_C6_UNPAIRED_34" if u_34 == 1 else "BASE_C6_PAIRED_CORE"
        else:
            closure_regime = (
                "FRG_STABILIZED_UNPAIRED_34_HYPERFINE"
                if u_34 == 1
                else "FRG_STABILIZED_PAIRED_CLOCK_SHELL"
            )

    p_idx, p_seat, p_cap, p_subring = period_seat_for_z(z)
    if p_idx != period:
        raise ValueError(f"Period mismatch on Z={z}: spec={period} vs computed={p_idx}")

    t0_str = str(t_val_0.numerator) if t_val_0.denominator == 1 else format_rat(t_val_0)
    tx_str = str(t_val_x.numerator) if t_val_x.denominator == 1 else format_rat(t_val_x)

    return {
        "z": z,
        "symbol": symbol,
        "element_name": name,
        "nuclide_label": f"{mass_a}{symbol}",
        "mass_a": mass_a,
        "period": period,
        "period_seat": f"{p_seat}/{p_cap}",
        "m1_shell_band": p_subring,
        "n_33": n_33,
        "n_34": n_34,
        "n_12": n_12,
        "inventory_tuple": f"({n_33},{n_34},{n_12})",
        "excess_34": n_34 - n_33,
        "n34_parity": n34_parity_label,
        "parity_3tuple": parity_tuple_str,
        "paired_34_pairs": p_34_pairs,
        "paired_34_standing": paired_34_standing_c6,
        "pi_core": pi_core,
        "pi_bound": pi_bound,
        "pi_total": pi_total,
        "rd_unfolded_sum": rd_unfolded_sum,
        "rd_core_min": rd_core_min,
        "rd_core_tree": rd_core_tree,
        "coord0_m": group_m,
        "coord0_ring": f"C_{outer_l}",
        "coord0_L": outer_l,
        "inner_filled_12": inner_filled,
        "outer_seat_frac": f"{outer_s}/{outer_l}",
        "open_gates": open_gates,
        "coord0_seat_decl": coord0_decl,
        "T_val_0_to_x": f"{t0_str}->{tx_str}",
        "frg_screening": format_rat(frg_screening),
        "frg_co_beat": format_rat(frg_co_beat),
        "valence_S1_S2": format_rat(valence_s1_s2),
        "hyperfine_34_contrast": format_rat(hyperfine_34_contrast),
        "gate_density": format_rat(rho_gate),
        "reos_lambda": format_rat(reos_lambda),
        "p_load_frg": p_load,
        "c_close_frg": c_close_ref,
        "delta_close_frg": delta_close,
        "x_shedding_frg": x_shed,
        "sheddic_route": sheddic_route,
        "frg_Op": frg_op,
        "closure_regime": closure_regime,
        "anchor_role": role,
        "native_coupling_note": native_note,
        "ext_spectroscopic_tag": ext_tag,
    }


def compute_element_row(spec: ElementSpec) -> dict[str, Any]:
    return compute_nuclide_metrics(
        z=spec.z,
        symbol=spec.symbol,
        name=spec.name,
        mass_a=spec.anchor_a,
        n_12=spec.z,
        period=spec.period,
        role=spec.anchor_role,
        native_note=spec.native_coupling_note,
        ext_tag=spec.ext_spectroscopic_tag,
    )


def compute_elements_1_118() -> list[dict[str, Any]]:
    if len(ELEMENTS_1_118) != 118:
        raise ValueError(f"Expected 118 elements, got {len(ELEMENTS_1_118)}")
    rows: list[dict[str, Any]] = []
    for idx, spec in enumerate(ELEMENTS_1_118, start=1):
        if spec.z != idx:
            raise ValueError(f"Out-of-order element Z={spec.z} at index {idx}")
        rows.append(compute_element_row(spec))
    return rows


def compute_companion_ledger() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    period_by_z = {s.z: s.period for s in ELEMENTS_1_118}
    for comp in COMPANION_ISOTOPES:
        base = compute_nuclide_metrics(
            z=comp.z,
            symbol=comp.symbol,
            name=comp.name,
            mass_a=comp.mass_a,
            n_12=comp.n_12,
            period=period_by_z[comp.z],
            role=comp.record_role,
            native_note=comp.native_note,
            ext_tag=comp.qext_gate,
        )
        rows.append(
            {
                "isotope_id": comp.isotope_id,
                "z": comp.z,
                "symbol": comp.symbol,
                "mass_a": comp.mass_a,
                "inventory_tuple": base["inventory_tuple"],
                "n34_parity": base["n34_parity"],
                "parity_3tuple": base["parity_3tuple"],
                "coord0_ring": base["coord0_ring"],
                "outer_seat_frac": base["outer_seat_frac"],
                "hyperfine_34_contrast": base["hyperfine_34_contrast"],
                "delta_close_frg": base["delta_close_frg"],
                "x_shedding_frg": base["x_shedding_frg"],
                "record_role": comp.record_role,
                "qext_gate": comp.qext_gate,
                "native_note": comp.native_note,
            }
        )
    return rows


def compute_reaction_balances() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for rxn in REACTION_SPECS:
        lhs_33 = sum(c * t33 for c, _, t33, _, _ in rxn.lhs_terms)
        lhs_34 = sum(c * t34 for c, _, _, t34, _ in rxn.lhs_terms)
        lhs_12 = sum(c * t12 for c, _, _, _, t12 in rxn.lhs_terms)

        rhs_33 = sum(c * t33 for c, _, t33, _, _ in rxn.rhs_terms)
        rhs_34 = sum(c * t34 for c, _, _, t34, _ in rxn.rhs_terms)
        rhs_12 = sum(c * t12 for c, _, _, _, t12 in rxn.rhs_terms)

        k_beta = rxn.weak_beta_minus_count
        # Weak beta- step transforms (0, 1, 0) -> (1, 0, 1) + E2^0(dPi=34, dRD=67)
        adj_lhs_33 = lhs_33 + k_beta
        adj_lhs_34 = lhs_34 - k_beta
        adj_lhs_12 = lhs_12 + k_beta

        res_33 = adj_lhs_33 - rhs_33
        res_34 = adj_lhs_34 - rhs_34
        res_12 = adj_lhs_12 - rhs_12
        baryon_lhs = lhs_33 + lhs_34
        baryon_rhs = rhs_33 + rhs_34
        charge_lhs = lhs_33 - lhs_12
        charge_rhs = rhs_33 - rhs_12

        if (res_33, res_34, res_12) != (0, 0, 0) or baryon_lhs != baryon_rhs or charge_lhs != charge_rhs:
            raise ValueError(
                f"Reaction {rxn.reaction_id} failed deterministic carrier conservation: "
                f"resid=({res_33},{res_34},{res_12})"
            )

        pi_lhs = lhs_33 * PI_33 + lhs_34 * PI_34 + lhs_12 * PI_12
        pi_rhs = rhs_33 * PI_33 + rhs_34 * PI_34 + rhs_12 * PI_12
        open_duon_pi = k_beta * (PI_34 - PI_33 - PI_12)
        if pi_lhs - pi_rhs != open_duon_pi:
            raise ValueError(f"Reaction {rxn.reaction_id} support delta mismatch")

        rows.append(
            {
                "reaction_id": rxn.reaction_id,
                "reaction_formula": rxn.label,
                "lhs_tuple": f"({lhs_33},{lhs_34},{lhs_12})",
                "rhs_tuple": f"({rhs_33},{rhs_34},{rhs_12})",
                "beta_minus_steps": k_beta,
                "baryon_number": baryon_lhs,
                "net_charge": charge_lhs,
                "open_duon_pi": open_duon_pi,
                "residual_tuple": f"({res_33},{res_34},{res_12})",
                "shed_channel": rxn.shed_channel,
                "native_note": rxn.native_note,
            }
        )
    return rows


def compute_frg_showcase_rows() -> list[dict[str, Any]]:
    """Return representative multi-shell FRG & Awareness benchmark rows across Z=6..118,
    including exact RC-052 anchors (Yb-174/171, Pb-208/207, Po-210) plus Cs-133, Rf-267, Fl-289, Og-294.
    """
    primary_by_z = {r["z"]: r for r in compute_elements_1_118()}
    period_by_z = {s.z: s.period for s in ELEMENTS_1_118}
    comp_map: dict[str, CompanionIsotopeSpec] = {c.isotope_id: c for c in COMPANION_ISOTOPES}

    picks: list[tuple[str, dict[str, Any]]] = [
        ("C-12", primary_by_z[6]),
        ("Ca-40", primary_by_z[20]),
        ("Fe-56", primary_by_z[26]),
        ("Sn-120", primary_by_z[50]),
        ("Cs-133", primary_by_z[55]),
        ("Yb-174", primary_by_z[70]),
        (
            "Yb-171",
            compute_nuclide_metrics(
                70, "Yb", "Ytterbium-171", 171, 70, period_by_z[70],
                comp_map["Yb-171"].record_role, comp_map["Yb-171"].native_note, comp_map["Yb-171"].qext_gate,
            ),
        ),
        ("Pb-208", primary_by_z[82]),
        (
            "Pb-207",
            compute_nuclide_metrics(
                82, "Pb", "Lead-207", 207, 82, period_by_z[82],
                comp_map["Pb-207"].record_role, comp_map["Pb-207"].native_note, comp_map["Pb-207"].qext_gate,
            ),
        ),
        ("Po-210", primary_by_z[84]),
        ("U-238", primary_by_z[92]),
        ("Rf-267", primary_by_z[104]),
        ("Fl-289", primary_by_z[114]),
        ("Og-294", primary_by_z[118]),
    ]

    # Exact cross-check against upstream AOD RC-052 pinned values!
    yb174 = dict(picks[5][1])
    yb171 = dict(picks[6][1])
    pb208 = dict(picks[7][1])
    pb207 = dict(picks[8][1])
    po210 = dict(picks[9][1])
    if (
        yb174["T_val_0_to_x"] != "1890->54"
        or yb174["frg_screening"] != "1/35"
        or yb174["delta_close_frg"] != -192
        or yb171["hyperfine_34_contrast"] != "1233/327040"
        or pb208["T_val_0_to_x"] != "2214->162"
        or pb208["delta_close_frg"] != -132
        or pb207["hyperfine_34_contrast"] != "3699/383104"
        or po210["delta_close_frg"] != 342
        or po210["x_shedding_frg"] != 342
    ):
        raise ValueError("RC-052 exact cross-check failed against upstream AOD dev@793df4a!")

    out: list[dict[str, Any]] = []
    for rec_id, r in picks:
        out.append(
            {
                "record_id": rec_id,
                "inventory_tuple": r["inventory_tuple"],
                "coord0_ring": r["coord0_ring"],
                "outer_seat_frac": r["outer_seat_frac"],
                "parity_3tuple": r["parity_3tuple"],
                "T_val_0_to_x": r["T_val_0_to_x"],
                "frg_screening": r["frg_screening"],
                "valence_S1_S2": r["valence_S1_S2"],
                "hyperfine_34_contrast": r["hyperfine_34_contrast"],
                "reos_lambda": r["reos_lambda"],
                "delta_close_frg": r["delta_close_frg"],
                "x_shedding_frg": r["x_shedding_frg"],
                "closure_regime": r["closure_regime"],
            }
        )
    return out
