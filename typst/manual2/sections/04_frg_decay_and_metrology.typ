#import "../preamble.typ": *

= Multi-Shell FRG Screening, Reaction Conservation, and Anchor Benchmarks <manual2:frg-reactions>

== Multi-$1":"2$ Fractal Field Ring Gate & Awareness Across $Z = 6$ to $118$ <manual2:frg-heavy-superheavy>

#aod-paragraph[Setup.]
Extending upstream #raw("RC-052") from $m = 9$ ($sans("C")_(18)$) to $m = 11$ ($sans("C")_(22)$, covering $Z = 1 dots.h 118$), each multi-shell nuclide ($Z gt.eq 7$, $G_(upright("in")) = Gamma_(m(Z)-1) > 0$) seats $s = Z - G_(upright("in"))$ outer $1":"2$ carriers on $sans("C")_(L_(upright("out")))$ ($L_(upright("out")) = 2 m(Z)$, $p_(upright("gate"),12) = 3 min(9, L_(upright("out"))) = 27$, ring factor $kappa_(upright("ring")) = L_(upright("out")) slash (L_(upright("out")) + 9)$) under Main's Fractal Field Ring Gate identity (#mainequation("main:eq:frg-independent-gate-sum"), #mainequation("main:eq:frg-cross-return-contribution"), #mainequation("main:eq:frg-recurrent-ring-value"), #mainequation("main:eq:frg-identity")) and Awareness REOS gate-density response (#mainequation("main:eq:awareness-active"), #mainequation("main:eq:awareness-iterated-carriage"), #mainequation("main:eq:awareness-reos-response")).

#aod-paragraph[Derivation.]
For every $Z gt.eq 7$, independent outward pull $T^0_(upright("val"))$, cooperative cross-return screening $C^(times)_(upright("val"))$, recurrent ring value $T^(times)_(upright("val"))$, screening ratio $sigma_(upright("FRG"))$, REOS shadow price $lambda_(kappa)$, and FRG closure residual $Delta_(upright("close"))^(upright("FRG"))$ evaluate in exact rationals to:

$ T^0_(upright("val")) = Z p_(upright("gate"),12), wide C^(times)_(upright("val")) = - (G_(upright("in")) p_(upright("gate"),12) + kappa_(upright("ring"))(s - 1) p_(upright("gate"),12)), wide T^(times)_(upright("val")) = T^0_(upright("val")) + C^(times)_(upright("val")), $ <eq:manual2-frg-rg8>

$ sigma_(upright("FRG")) = frac(T^(times)_(upright("val")), T^0_(upright("val"))), wide lambda_(kappa) = frac(1 - s slash L_(upright("out")), L_(upright("out")) - L_(upright("prev"))), wide Delta_(upright("close"))^(upright("FRG")) = 6(N - Z) + (1 - op("adm")_(upright("dwell"))) p_(upright("gate"),12) L_(upright("out")) - 6 G_(upright("in")). $ <eq:manual2-frg-closure>

When open outer gates remain ($s < L_(upright("out"))$, $op("adm")_(upright("dwell")) = 1$), cooperative inner-ring closure capacity $6 G_(upright("in"))$ stabilizes the excess-$3":"4$ core load ($Delta_(upright("close"))^(upright("FRG")) lt.eq 0$, $X_(upright("shedding"))^(upright("FRG")) = 0$). When $s = L_(upright("out"))$ ($op("adm")_(upright("dwell")) = 0$ at $Z = Gamma_m in brace.l 14, 24, 36, 50, 66, 84, 104 brace.r$), outer dwell blocks, $lambda_(kappa) = 0 slash 1$, and $X_(upright("shedding"))^(upright("FRG")) > 0$ triggers top-down exposure $op("Expose")^(arrow.b)_(upright("top"))$ (#mainequation("main:eq:expose-inner-lineage")) on the outermost rung alone while preserving all $m - 3$ inner Coord-0 rings intact.

#aod-paragraph[Specialization.]
#tabref("tab:manual2-frg-showcase") displays the live rational evaluation across 14 benchmark nuclides from $""^(12) upright("C")$ to $""^(294) upright("Og")$, reproducing #raw("RC-052") identically on #raw("Yb-174/171"), #raw("Pb-208/207"), and #raw("Po-210") while extending to $""^(133) upright("Cs")$ ($sigma_(upright("FRG")) = 61 slash 1375$, $Delta_(upright("close"))^(upright("FRG")) = -162$), $Gamma_(10) = 104$ ceiling $""^(267) upright("Rf")$ ($X_(upright("shedding"))^(upright("FRG")) = 390$), $""^(289) upright("Fl")$ (unpaired $3":"4$ contrast $2877 slash 687952$), and terminal $""^(294) upright("Og")$ ($sigma_(upright("FRG")) = 74 slash 1829$, $lambda_(kappa) = 2 slash 11$).

#figure(
  kind: table, [
#manual2-csv-table(
  "/manual2/data/m1/frg_heavy_and_superheavy_shells.csv",
  columns: (0.64fr, 0.86fr, 0.44fr, 0.52fr, 0.56fr, 0.86fr, 0.66fr, 0.62fr, 0.88fr, 0.50fr, 0.48fr, 0.48fr),
  align: (left, center, center, right, center, center, right, right, right, right, right, right),
  size: 6.4pt,
  inset: (x: 1.6pt, y: 2.1pt),
  headers: (
    [Nuclide], [$(n_(33),n_(34),n_(12))$], [Ring], [Seat], [$bold(u)$], [$T^0 arrow.r T^(times)$], [$sigma_(upright("FRG"))$], [$S_1 arrow.r S_2$], [$3":"4$ hyp.], [$lambda_(kappa)$], [$Delta_(upright("cl"))$], [$X_(upright("sh"))$],
  ),
  cells: (
    (kind: "raw", col: "record_id"),
    (kind: "raw", col: "inventory_tuple"),
    (kind: "raw", col: "coord0_ring"),
    (kind: "raw", col: "outer_seat_frac"),
    (kind: "raw", col: "parity_3tuple"),
    (kind: "raw-wrap", col: "T_val_0_to_x"),
    (kind: "rat", col: "frg_screening"),
    (kind: "rat", col: "valence_S1_S2"),
    (kind: "rat", col: "hyperfine_34_contrast"),
    (kind: "rat", col: "reos_lambda"),
    (kind: "minus", col: "delta_close_frg"),
    "x_shedding_frg",
  ),
)
  ],
  caption: [Multi-$1":"2$ FRG screening, unpaired $3":"4$ hyperfine contrast, REOS shadow price $lambda_(kappa)$, and ceiling shedding across benchmark anchors from $""^(12) upright("C")$ to $""^(294) upright("Og")$ (live from #raw("frg_heavy_and_superheavy_shells.csv")).],
) <tab:manual2-frg-showcase>


== Deterministic Carrier Conservation Across Nuclear & Sheddic Reactions <manual2:reaction-conservation>

#aod-paragraph[Setup & Derivation.]
Every nuclear fusion, $alpha$-emission, and weak $beta^(-)$ transmutation step across $Z = 1 dots.h 118$ must satisfy componentwise carrier accounting (#mainequation("main:eq:packet-shedding-conservation")):

$ sum_i bold(n)(nu_i^(upright("in"))) + k_(beta^(-))(+1, -1, +1) = sum_j bold(n)(nu_j^(upright("out"))), wide Delta Pi_(E_2^0) = 34 k_(beta^(-)), wide Delta R D_(E_2^0) = 67 k_(beta^(-)), $ <eq:manual2-reaction-balance>

preserving baryon count $B = n_(33) + n_(34)$ and net neutrality $n_(33) - n_(12)$ identically. In particular, $""^(210) upright("Po")$ #box[$alpha$-decay] balances componentwise as $(84, 126, 84) - (82, 124, 82) - (2, 2, 0) = (0, 0, 2)$, confirming that two outer $1":"2$ boundary carriers are shed/re-seated alongside the $alpha^(2+)$ core (#tabref("tab:manual2-reactions")).

#figure(
  kind: table, [
#manual2-csv-table(
  "/manual2/data/m1/nuclear_reaction_balances.csv",
  columns: (1.50fr, 0.86fr, 0.86fr, 0.36fr, 0.38fr, 0.52fr, 0.56fr, 1.30fr, 1.55fr),
  align: (left, center, center, right, right, right, center, left, left),
  size: 6.4pt,
  inset: (x: 1.6pt, y: 2.1pt),
  headers: (
    [Reaction], [LHS tuple], [RHS tuple], [$k_(beta^-)$], [$B$], [$Delta Pi^0$], [Resid.], [Sheddic / re-seating channel], [Structural balance note],
  ),
  cells: (
    (kind: "wrap", col: "reaction_formula"),
    (kind: "raw", col: "lhs_tuple"),
    (kind: "raw", col: "rhs_tuple"),
    "beta_minus_steps",
    "baryon_number",
    "open_duon_pi",
    (kind: "raw", col: "residual_tuple"),
    (kind: "wrap", col: "shed_channel"),
    (kind: "wrap", col: "native_note"),
  ),
)
  ],
  caption: [Deterministic carrier, baryon, neutrality, and open-duon support balances across 8 fusion, #box[$alpha$-decay], and $beta^(-)$ transmutation benchmarks (live from #raw("nuclear_reaction_balances.csv")).],
) <tab:manual2-reactions>

#aod-paragraph[Falsification.]
Any non-zero residual in $(T^(times)_(upright("val")) - T^0_(upright("val"))) - C^(times)_(upright("val"))$ or in #eqref("eq:manual2-reaction-balance") falsifies the execution engine.

#aod-provenance[#mainequation("main:eq:frg-independent-gate-sum")\; #mainequation("main:eq:frg-cross-return-contribution")\; #mainequation("main:eq:frg-recurrent-ring-value")\; #mainequation("main:eq:frg-identity")\; #mainequation("main:eq:packet-shedding-conservation")\; #mainequation("main:eq:awareness-active")\; #mainequation("main:eq:awareness-iterated-carriage")\; #mainequation("main:eq:awareness-reos-response").]
