#import "../preamble.typ": *

#let _frg-json = manual2-heavy-json("/manual2/data/m1/heavy_metals/frg_shells.json")
#let _coup-json = manual2-heavy-json("/manual2/data/m1/heavy_metals/coupled_heavy.json")
#let _mcov-json = manual2-heavy-json("/manual2/data/m1/heavy_metals/mass_covariance.json")
#let _qext-json = manual2-heavy-json("/manual2/data/m1/heavy_metals/qext_observations.json")

#let _reos-by-iso = (:)
#for a in _frg-json.single_control_reos_audits {
  let k = a.audit_id.replace("_fixed_inventory_enclosure_step", "")
  _reos-by-iso.insert(k, manual2-fmt-rat-pair(a.reos_lambda_a))
}

#let _short-regime(reg) = {
  if reg == "FRG_STABILIZED_PAIRED_CLOCK_SHELL" { "Paired stab." }
  else if reg == "FRG_STABILIZED_UNPAIRED_34_HYPERFINE" { "Odd-3:4 stab." }
  else if reg == "CEILING_SATURATED_EXPOSE_TOP_SHEDDING" { "Ceiling Expose" }
  else { "Overload open" }
}

= Heavy-Metal Multi-Gate FRG, AME2020 Covariance, and Quarantined $Qext$ Diagnostics <manual2:heavy-metal-frg>

== Multi-$1":"2$ FRG Regimes, Single-Edge Operativity, and REOS Distinctions <manual2:heavy-frg-derivation>

#aod-paragraph[Setup.]
Consider a heavy, actinide, or superheavy neutral inventory $(n_(33), n_(34), n_(12)) = (Z, A - Z, Z)$ on Coord-0 enclosures $sans("C")_(16)$ through $sans("C")_(22)$ ($m in brace.l 8, 9, 10, 11 brace.r$, $L = 2 m gt.eq 16 > R D(1":"2) = 9$, inner filled gates $Gamma_(m-1)$, occupied outer seats $s = Z - Gamma_(m-1) in brace.l 1, dots.h, L brace.r$, and open valence gates $g_(upright("open")) = L - s$, #mainsection("main:subsec:coord-zero-support-enclosure-grouping")). Every configuration is checked for strict $(Z, A)$ uniqueness and exact agreement with its Coord-0 seat declaration `0|-::Z:A:0:L<s:0:s::L>` prior to any ledger or $Qext$ join. Assigning $Z$ direct gate-to-bin terms $+p_(12)$ ($p_(12) = 3 min(9, L) = 27$), $Gamma_(m-1)$ inner-shielding returns $-p_(12)$, and $s - 1$ outer-peer returns $-kappa_L p_(12)$ ($kappa_L = L slash (L + 9)$) specializes #mainequation("main:eq:frg-gate-contribution"), #mainequation("main:eq:frg-independent-gate-sum"), #mainequation("main:eq:frg-cross-return-contribution"), #mainequation("main:eq:frg-recurrent-ring-value"), and #mainequation("main:eq:frg-identity").

#aod-paragraph[Derivation.]
Summing the declared edge contributions yields positive screened valence pull $T^(times)_(upright("val")) = T^0_(upright("val")) + C^(times)_(upright("val")) = p_(12)(1 + 9(s - 1) slash (L + 9)) > 0$ with exact identity $(T^(times)_(upright("val")) - T^0_(upright("val"))) - C^(times)_(upright("val")) = 0$, screening ratio $sigma_(upright("FRG")) = T^(times)_(upright("val")) slash T^0_(upright("val"))$, valence co-beat $B_(upright("val")) = T^(times)_(upright("val")) slash (T^(times)_(upright("val")) + p_(12))$, and duad ratio $D_(S_1 arrow.r S_2) = (3 slash 4) B_(upright("val"))$. Under #mainequation("main:eq:awareness-state-factorization"), #mainequation("main:eq:awareness-active"), and #mainequation("main:eq:operative-source-removal"), structural removal of a single return edge $e^*$ ($w(e^*) = -kappa_L p_(12)$ for $s gt.eq 2$, or $-p_(12)$ for $s = 1$) yields $T^(times, -e^*)_(upright("val")) = T^(times)_(upright("val")) - w(e^*) > T^(times)_(upright("val"))$, strictly altering $D_(S_1 arrow.r S_2)$ while restoration returns $0 slash 1$ residual; hence single-edge operativity satisfies $op("Op")_(e^*) = 1$ across all #_frg-json.isotope_count configurations.

On the core inventory $(Z, N)$, conditional single-hinge Coord-0 core duration $R D^0_(upright("core")) = 30 Z + 68 N + 1$ joins the primary reference ledger of #secref("manual2:elements-ledger") via the exact mass-shift identity

$ U(Z, A, s) = R D^0_(upright("core"))(Z, A) + 4 s = U(Z, A_(upright("ref")), s) + 68(A - A_(upright("ref"))), $ <eq:manual2-heavy-support-join>

defines the core-dressed co-beat $B^+_(upright("core")) = R D^0_(upright("core")) slash (R D^0_(upright("core")) + 9)$, and pairs with odd-$N$ contrast $Delta^(upright("hyp"))_(34) = (N mod 2) sigma_(upright("FRG")) (1233 slash 9344)$. With outer dwell indicator $a_(upright("dwell")) = bold(1)_(g_(upright("open")) gt.eq 1)$, multi-shell load $P_(upright("load")) = 6(N - Z) + (1 - a_(upright("dwell"))) p_(12) L$ and closure capacity $C_(upright("close,FRG")) = 6 Gamma_(m-1)$ partition #mainequation("main:eq:shedding-excess") ($X_(upright("shedding")) = max(0, P_(upright("load")) - C_(upright("close,FRG")))$) into four non-overlapping regimes:
1. `FRG_STABILIZED_PAIRED_CLOCK_SHELL`: $X_(upright("shedding")) = 0$ and $N mod 2 = 0$ ($15$ rows);
2. `FRG_STABILIZED_UNPAIRED_34_HYPERFINE`: $X_(upright("shedding")) = 0$ and $N mod 2 = 1$ ($5$ rows);
3. `CEILING_SATURATED_EXPOSE_TOP_SHEDDING`: $X_(upright("shedding")) > 0$ at $g_(upright("open")) = 0$, triggering top-rung exposure $op("Expose")^(arrow.b)_(upright("top"))$ (#mainequation("main:eq:expose-inner-lineage")) at rung $m - 2$ ($2$ rows: $""^(210) upright("Po")$ rung $7$, $""^(267) upright("Rf")$ rung $8$);
4. `CORE_34_EXCESS_OVERLOAD_OPEN_VALENCE`: $X_(upright("shedding")) > 0$ with $g_(upright("open")) gt.eq 1$, producing positive core-$3":"4$ overload surplus with *zero* top-rung exposure ($1$ control row: `Pb_231_overload_control`).

Three distinct radial/enclosure expressions remain strictly separated: (i) the intra-preparation radial occupancy slope $lambda_(kappa) = (1 - s slash L_(upright("out"))) slash (L_(upright("out")) - L_(upright("prev")))$ of #secref("manual2:frg-reactions"), #eqref("eq:manual2-frg-closure")\; (ii) the fixed-inventory single-control REOS response (#mainequation("main:eq:awareness-reos-response")) holding $(Z, N, Z)$ and $s$ fixed while stepping $L mapsto L + 2$,

$ lambda_(rho)(L arrow.r L + 2) &= - frac(s slash (L + 2) - s slash L, 2) = frac(s, L(L + 2)), \
  lambda_X (L arrow.r L + 2) &= - frac(X_(upright("shedding"))(L + 2) - X_(upright("shedding"))(L), 2), $ <eq:manual2-heavy-reos>

evaluating to $lambda_(rho) = 1 slash 72$ (`Xe-132`), $1 slash 90$ (`Yb-174`), $2 slash 45$ (`Pb-208`), $1 slash 20$ (`Po-210`, $lambda_X = 171$), $1 slash 44$ (`Pu-239`), $1 slash 22$ (`Rf-267`, $lambda_X = 195$), and $7 slash 264$ (`Og-294`); and (iii) descriptive cross-species finite differences across unequal $(Z, N, Z)$ tuples (`Xe-132 -> Yb-174`, `Yb-174 -> Ra-226`, `Yb-174 -> Pb-208`, `Pb-208 -> Po-210`).

#aod-paragraph[Specialization.]
#tabref("tab:manual2-heavy-frg-ledger") and #figref("fig:manual2-heavy-frg-covariance");(a) report all #_frg-json.isotope_count configurations live from `frg_shells.json`. Because $""^(210) upright("Po")$ is the $Z = 84$ primary reference anchor in #secref("manual2:elements-ledger"), its mass offset in #eqref("eq:manual2-heavy-support-join") is $Delta A = 0$ ($U = 11 thin 161$). Even–even $""^(174) upright("Yb")$ and $""^(176) upright("Yb")$ share $Delta^(upright("hyp"))_(34) = 0$ while $B^+_(upright("core"))$ shifts by $9309 slash 9318 - 9173 slash 9182 = 102 slash 7 thin 129 thin 823$ ($""^(208) upright("Pb") - ""^(206) upright("Pb")$: $102 slash 10 thin 028 thin 023$). Crucially, $""^(238) upright("U")$ ($sans("C")_(20), s = 8, Delta A = 0$) and $""^(239) upright("Pu")$ ($sans("C")_(20), s = 10, A_(upright("ref")) = 244, Delta A = -5$) collide on identical static support $U = 12 thin 721$, whereas FRG screening separates $T^(times)_(upright("val")) = 2484 slash 29$ from $2970 slash 29$. Replaying the $Qfour times mu$ carrier walk across all #_frg-json.isotope_count configurations (`trace_on` vs `trace_off`, #_frg-json.passivity_audit.committed_edge_count committed edges and #_frg-json.passivity_audit.traced_sensor_bips sensor bips in `frg_shells.json`) produces byte-identical SHA-256 edge streams.

#figure(
  kind: table, [
#manual2-booktabs-table(
  columns: (1.08fr, 0.38fr, 0.30fr, 0.32fr, 0.88fr, 0.60fr, 0.54fr, 0.84fr, 0.50fr, 0.36fr, 0.38fr, 0.44fr, 0.84fr),
  align: (left, center, right, right, center, right, right, right, right, right, right, right, left),
  size: 5.85pt,
  inset: (x: 1.35pt, y: 1.75pt),
  headers: (
    [ID], [Ring], [$s$], [$g_(upright("op"))$], [$T^0 arrow.r T^(times)$], [$sigma_(upright("FRG"))$], [$D_(S_1 arrow.r S_2)$], [$Delta^(upright("hyp"))_(34)$], [$U$], [$Delta A$], [$X_(upright("sh"))$], [$lambda_(rho)$], [Regime],
  ),
  rows: _frg-json.isotopes.map(r => {
    let t0 = manual2-fmt-rat-pair(r.T_val_independent)
    let tx = manual2-fmt-rat-pair(r.T_val_recurrent)
    let sig = manual2-fmt-rat-pair(r.frg_screening_ratio)
    let duad = manual2-fmt-rat-pair(r.valence_S1_S2_duad)
    let hyp = if str(r.unpaired_34_hyperfine_contrast.at(0)) == "0" { "0" } else { manual2-fmt-rat-pair(r.unpaired_34_hyperfine_contrast) }
    let da = str(r.matter1_ledger_join.delta_a_from_ledger_reference).replace("-", "\u{2212}")
    let s-int = int(r.outer_seats_s)
    let den-int = int(r.outer_enclosure_L) * (int(r.outer_enclosure_L) + 2)
    let g-int = calc.gcd(s-int, den-int)
    let lrho = _reos-by-iso.at(r.id, default: str(calc.quo(s-int, g-int)) + "/" + str(calc.quo(den-int, g-int)))
    (
      [#raw(_aod-wrap-text(r.id))],
      [$sans("C")_(#r.outer_enclosure_L)$],
      [#r.outer_seats_s],
      [#r.open_valence_gates],
      [#raw(t0 + "->" + tx)],
      [#raw(sig)],
      [#raw(duad)],
      [#raw(hyp)],
      [#r.support_sum_U],
      [#da],
      [#r.X_shedding],
      [#raw(lrho)],
      [#_short-regime(r.regime)],
    )
  }),
)
  ],
  caption: [Complete 23-configuration heavy, actinide, superheavy, and open-valence overload FRG ledger (live from #raw("frg_shells.json"); every row satisfies $(T^(times)_(upright("val")) - T^0_(upright("val"))) - C^(times)_(upright("val")) = 0$ and $op("Op")_(e^*) = 1$).],
) <tab:manual2-heavy-frg-ledger>

#figure(
  kind: image, [
#include "../figures/fig_05_heavy_metal_frg_and_covariance.typ"
  ],
  caption: [Pure-vector live summary of the 23 heavy FRG configurations across 4 regimes and the 12-nuclide `AME2020` $(10^(-9) thin upright("u"))^2$ diagonal rounding compatibility gate (live from #raw("frg_shells.json") and #raw("mass_covariance.json")).],
) <fig:manual2-heavy-frg-covariance>


== Stoichiometric $alpha$-Decay Chains and Coupled Heavy-Metal Trajectories <manual2:heavy-coupled-and-stoichiometry>

#aod-paragraph[Setup & Derivation.]
Neutral-atom #box[$alpha$-decay] accounting across `Po-210 -> Pb-206`, `Ra-226 -> Rn-222`, `Pu-239 -> U-235`, `Og-294 -> Lv-290`, and `Lv-290 -> Fl-286` decomposes into three explicit carrier channels (#mainequation("main:eq:packet-shedding-conservation")):

$ (Z, N, Z) arrow.r.long (Z - 2, N - 2, Z - 2) + (2, 2, 0) + (0, 0, 2), $ <eq:manual2-heavy-alpha-stoichiometry>

pairing the neutral daughter $(Z - 2, N - 2, Z - 2)$ and bare $alpha$ core $(2, 2, 0)$ with two shed boundary $1":"2$ carriers $(0, 0, 2)$ so nuclear residual $(0, 0)$ and neutral-atom residual $(0, 0, 0)$ hold identically across all #_frg-json.alpha_stoichiometry_audits.len() chains.

Applying the coupled finite recurrence law of #secref("manual2:coupled-preparation-pilots") to the five retained seed-`20261111` heavy orientation sequences (`Xe132-bare`, `Xe132-neutral`, `Pb206-neutral`, `Po210-bare`, `Po210-neutral`, replayed natively in #raw("manual2/dec/calculus.dec:m2_verify_coupled_pilots_and_countermodel") against #raw("coupled_heavy.json"), #tabref("tab:manual2-coupled-heavy")) preserves $sum_v op("div")(v) = 0$ on every ring. Adding $54$ boundary $1":"2$ carriers to bare $""^(132) upright("Xe")$ shifts $B$ by $+216$, $k_o$ by $+2 thin 376$, and $(J, C)$ from $(76, 198)$ to $(128, 268)$. Most importantly, `Po210-neutral` ($294$ constituents) and `Pb206-neutral` ($288$ constituents) collide on the identical 1-round scalar pair $(J, C) = (250, 268)$ and local cadence $1 slash 16$, while their outward supports ($B = 11 thin 424$ vs $11 thin 220$), outer commit cuts ($k_o = 154 thin 101$ vs $152 thin 037$), and archived seed-`20261111` trajectory SHA-256 digests (`producer_commit` #raw("dc1a434c...")) remain distinct—proving scalar $(J, C)$ summaries cannot substitute for retained preparation traces. In the two-round `Xe132-neutral` causal control, disabling feedback after the shared round-1 prefix shifts the round-2 outer commit cut from #_coup-json.xe132_two_round_causal_controls.baseline_outer_commit to #_coup-json.xe132_two_round_causal_controls.feedback_off_outer_commit, whereas removing the passive observer leaves the replayed trajectory and archived RNG digest unchanged.

#figure(
  kind: table, [
#manual2-booktabs-table(
  columns: (1.05fr, 0.56fr, 0.56fr, 0.62fr, 0.66fr, 0.44fr, 0.44fr, 0.46fr, 0.54fr, 1.15fr),
  align: (left, right, right, right, right, right, right, right, center, left),
  size: 6.4pt,
  inset: (x: 1.8pt, y: 2.1pt),
  headers: (
    [Preparation], [Const.], [$B$], [$R D_(upright("out"))$], [$k_o$], [$J$], [$C$], [$Sigma op("div")$], [Cadence], [Archived traj. SHA-256],
  ),
  rows: _coup-json.cases.map(c => (
    [#raw(c.label)],
    [#c.constituent_count],
    [#c.outward_occurrences_B],
    [#c.structural_RD],
    [#c.outer_commit],
    [#c.signed_current_J],
    [#c.accumulated_burden_C],
    [#c.node_divergence_sum],
    [#raw(c.cadence_ratio)],
    [#raw(c.trajectory_sha256.slice(0, 16) + "...")],
  )),
)
  ],
  caption: [Five coupled heavy-metal 1-round preparations (live from #raw("coupled_heavy.json")): $(B, R D_(upright("out")), k_o, J, C, Sigma op("div"), upright("Cadence"))$ replayed natively from stored orientations by #raw("manual2/dec/calculus.dec"), paired with historical seed-`20261111` trajectory digests (`producer_commit` #raw("dc1a434c...")), witnessing the $(J, C) = (250, 268)$ scalar collision between `Po210-neutral` and `Pb206-neutral`.],
) <tab:manual2-coupled-heavy>


== 12-Nuclide `AME2020` Covariance Gate and Quarantined $Qext$ Observations <manual2:heavy-covariance-and-qext>

#aod-paragraph[Setup, Derivation & Specialization.]
On the frozen 12-nuclide heavy block $brace.l n, ""^4 upright("He"), ""^(132) upright("Xe"), ""^(171, 174, 176) upright("Yb"), ""^(206, 207, 208) upright("Pb"), ""^(210) upright("Po"), ""^(235) upright("U"), ""^(239) upright("Pu") brace.r$, the published `AME2020` covariance matrix in $(10^(-9) thin upright("u"))^2$ is symmetric positive definite with exact rank #_mcov-json.exact_psd_rank (#mainsection("main:prop:m3-finite-law"), #mainequation("main:eq:m3-linear-covariance")). Enforcing nearest half-last-digit diagonal compatibility (#figref("fig:manual2-heavy-frg-covariance");(b)) admits $8$ nuclides ($n, ""^4 upright("He"), ""^(132) upright("Xe"), ""^(206, 207, 208) upright("Pb"), ""^(235) upright("U"), ""^(239) upright("Pu")$) and rejects $4$ ($""^(171, 174, 176) upright("Yb")$ and $""^(210) upright("Po")$, where $""^(210) upright("Po")$ diagonal variance $3 thin 028 thin 643 slash 2 thin (10^(-9) thin upright("u"))^2$ has square root $1 thin 230.5777 dots.h > 1 thin 230.5$). Consequently, #tabref("tab:manual2-heavy-covariance") adopts $3$ mass-number-balanced ($sum_i c_i A_i = 0$) reductions (`Sn_Pb208`, `Delta2n_Pb208_Pb206`, `Qalpha_Pu239_to_U235`—compressing $sigma(S_n(""^(208) upright("Pb")))$ to $55.78151697 times 10^(-9) thin upright("u")$ despite marginal Pb uncertainties near $1 thin 231 times 10^(-9) thin upright("u")$) and holds $2$ reductions (`Qalpha_Po210_to_Pb206`, `Delta2n_Yb176_Yb174`) with conditional keV standard-deviation ranges retained.

#figure(
  kind: table, [
#manual2-booktabs-table(
  columns: (1.12fr, 1.30fr, 0.78fr, 0.96fr, 1.15fr, 0.88fr),
  align: (left, left, right, center, left, right),
  size: 6.3pt,
  inset: (x: 1.7pt, y: 2.1pt),
  headers: (
    [Reduction ID], [Mass balance], [$Delta upright("ME")$ (keV)], [Cond. SD range (keV)], [Covariance gate], [$sigma_(Sigma)$ ($10^(-9) upright("u")$)],
  ),
  rows: _mcov-json.reductions.map(r => {
    let me = str(r.mass_excess_value_keV).replace("-", "\u{2212}")
    let rng = "[" + str(r.mass_excess_conditional_sd_range_keV.lower) + ", " + str(r.mass_excess_conditional_sd_range_keV.upper) + "]"
    let st = if r.covariance_adoption_status == "adopted_published_nano_u_covariance" {
      "Adopted"
    } else {
      "Held (" + r.failed_diagonal_nuclides.join(", ") + ")"
    }
    let sig = if r.sigma_display_nano_u == none { "—" } else { str(r.sigma_display_nano_u) }
    (
      [#raw(r.id)],
      [#r.description],
      [#raw(me)],
      [#raw(rng)],
      [#st],
      [#raw(sig)],
    )
  }),
)
  ],
  caption: [Mass-number-balanced heavy-nuclide reductions and $(10^(-9) thin upright("u"))^2$ covariance gate (live from #raw("mass_covariance.json")).],
) <tab:manual2-heavy-covariance>

Post-freeze, #tabref("tab:manual2-heavy-qext") binds the #_qext-json.qext_heavy_isotope_observations.len() quarantined $Qext$ optical and #box[$alpha$-decay] target records (#appref("manual2:app:qext")). On the inverted $""^(171) upright("Yb")$ $398.8 thin upright("nm")$ ($6 s^2 thin ""^1 S_0 arrow.r 6 s 6 p thin ""^1 P_1$) doublet, the $(2 F' + 1)$-weighted average of $F' = 3 slash 2$ ($+833.24 thin upright("MHz")$, weight $4$) and $F' = 1 slash 2$ ($+1152.86 thin upright("MHz")$, weight $2$) reproduces $(4 dot 20831 slash 25 + 2 dot 57643 slash 50) slash 6 = 46 thin 989 slash 50 = +939.78 thin upright("MHz")$ identically. Output projection $lambda_(cal(Y))$ (#mainequation("main:eq:frg-value-package"), #mainequation("main:eq:frg-value-map")) remains unbound, so `signed_residual` is `null` across all #_qext-json.qext_heavy_isotope_observations.len() rows. Cross-checking all #_qext-json.nubase2020_ground_crosschecks.len() ground-state nuclides against `NUBASE2020` exposes a sharp missing-premise contrast on $""^(209) upright("Bi")$ ($g_(upright("open")) = 1$): its static FRG surplus is $X_(upright("shedding")) = 0$, whereas `NUBASE2020` records slow #box[$alpha$-decay] with $T_(1 slash 2) = 20.1(8) thin upright("Ey")$—confirming that zero static ring-closure surplus on an open valence ring does not imply infinite nuclear lifetime without a nuclear barrier/loss law and realized time map.

#figure(
  kind: table, [
#manual2-booktabs-table(
  columns: (1.08fr, 1.25fr, 0.86fr, 0.56fr, 1.32fr, 0.92fr),
  align: (left, left, right, center, left, left),
  size: 6.1pt,
  inset: (x: 1.5pt, y: 1.95pt),
  headers: (
    [Comparison], [Line / observable], [$x_(upright("disp")) plus.minus u_x$], [Unit], [Native `D0` candidate], [Map / residual],
  ),
  rows: _qext-json.qext_heavy_isotope_observations.map(o => {
    let xd = str(o.precision_6tuple.x_disp).replace("-", "\u{2212}")
    let ux = str(o.precision_6tuple.u_x)
    let res = if o.signed_residual == none { "Unbound / null" } else { str(o.signed_residual) }
    (
      [#o.isotope_comparison],
      [#o.apparatus_observable],
      [#raw(xd + " ± " + ux)],
      [#raw(o.precision_6tuple.unit)],
      [#raw(_aod-wrap-text(o.native_d0_candidate))],
      [#res],
    )
  }),
)
  ],
  caption: [Quarantined $Qext$ heavy-isotope optical and #box[$alpha$-decay] target records with verified $(Z, A)$ endpoints, unbound $lambda_(cal(Y))$, and `null` residuals (live from #raw("qext_observations.json")).],
) <tab:manual2-heavy-qext>

#aod-paragraph[Calibration & Falsification.]
Substituting $""^(212) upright("Po")$ for $""^(210) upright("Po")$, $""^(208) upright("Pb")$ for $""^(206) upright("Pb")$, swapping $""^(171) upright("Yb")$ $F' = 3 slash 2$ and $F' = 1 slash 2$ components, omitting $(0, 0, 2)$ in #eqref("eq:manual2-heavy-alpha-stoichiometry"), claiming top-rung exposure on `Pb_231_overload_control`, conflating cross-species differences with #eqref("eq:manual2-heavy-reos"), forcing covariance adoption on $""^(210) upright("Po")$ or $""^(174, 176) upright("Yb")$, or emitting a non-null empirical residual while $lambda_(cal(Y))$ is unbound falsifies this section.

#aod-provenance[#mainequation("main:eq:curling-support-model")\; #mainequation("main:eq:expose-inner-lineage")\; #mainequation("main:eq:shedding-excess")\; #mainequation("main:eq:packet-shedding-conservation")\; #mainequation("main:eq:frg-gate-contribution")\; #mainequation("main:eq:frg-independent-gate-sum")\; #mainequation("main:eq:frg-cross-return-contribution")\; #mainequation("main:eq:frg-recurrent-ring-value")\; #mainequation("main:eq:frg-identity")\; #mainequation("main:eq:frg-value-package")\; #mainequation("main:eq:frg-value-map")\; #mainequation("main:eq:awareness-state-factorization")\; #mainequation("main:eq:awareness-active")\; #mainequation("main:eq:operative-source-removal")\; #mainequation("main:eq:awareness-reos-response")\; #mainsection("main:prop:m3-finite-law")\; #mainequation("main:eq:m3-linear-covariance").]

#aod-literature-note[Ytterbium $398.8 thin upright("nm")$ isotope shifts and inverted $""^(171) upright("Yb")$ hyperfine components: Banerjee et al. #aod-cite("banerjee2003yb"). Lead $283.3 thin upright("nm")$ isotope shifts and hyperfine components: Moscatelli et al. #aod-cite("moscatelli1982pb"). Evaluated $""^(210) upright("Po")$ #box[$alpha$-decay] dataset ($A = 206$): Kondev #aod-cite("kondev2025nds206"). Atomic masses, $(10^(-9) thin upright("u"))^2$ covariances, and ground-state half-life cross-checks: Huang et al. #aod-cite("iupac-ame-i")\; Wang et al. #aod-cite("isotopes-ame2020")\; Kondev et al. #aod-cite("isotopes-nubase2020").]
