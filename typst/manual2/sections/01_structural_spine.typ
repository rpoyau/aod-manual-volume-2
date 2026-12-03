#import "../preamble.typ": *

= Structural Spine of Elementary Matter 1–118 <manual2:structural-spine>

== Discrete Curling-Curl Carrier Primitives ($3":"3$, $3":"4$, $1":"2$) <manual2:primitives>

#aod-paragraph[Setup.]
Main defines a curling-curl support expression $Sigma = (s_1, dots.h, s_k ; L)$ with primitive clauses $s_i = p_i ":" q_i$ ($p_i, q_i in bb(Z)_(gt.eq 1)$, #mainequation("main:eq:support-expression")) and finite branch-support polynomial

$ Pi(p":"q) = q^p + q, wide R D_(gamma)(B) = Pi^(-)_(gamma)(B) + H_(mu, gamma)(B) + Pi^(+)_(gamma)(B), $ <eq:manual2-support-and-rd>

provenanced to #mainequation("main:eq:curling-support-model"), #mainequation("main:eq:branch-hinge-rd"), and #mainequation("main:app:rd:eq:path-support"). Under symmetric branch support $Pi^(-) = Pi^(+) = Pi(p":"q)$ and unit hinge dwell $H_(mu, gamma) = 1$ (#mainequation("main:eq:branch-hinge-rd-symmetric"), #mainequation("main:eq:single-hinge-symmetric-fixture"), #mainequation("main:app:rd:eq:single-hinge-return")), the single-hinge reflection duration evaluates to

$ R D^((1))(p":"q) = 2 Pi(p":"q) + 1. $ <eq:manual2-single-hinge-rd>

Main's strict motif typing remains enforced: $"Dimonon" = 2 thin "Monon" eq.not "Dion"$, $"Duon" eq.not "Duad"$, and $"Tritrion"$ ($3":"3$), $"Tetratrion"$ ($3":"4$), and $"Dimonon"$ ($1":"2$) name structural support forms (#mainappendix("main:app:cc-tetrion-tetron-tetratrion")), whereas *proton*, *neutron*, and *lepton / electron* belong strictly to this Manual application (#mainsection("main:subsec:naming-audit")).

#aod-paragraph[Derivation.]
Instantiating #eqref("eq:manual2-support-and-rd")–#eqref("eq:manual2-single-hinge-rd") on the ordered curling-curl count basis $cal(B)_(upright("curl")) = (3":"3, 3":"4, 1":"2)$ (#mainappendix("main:app:cc-count-basis")) yields the three carrier primitives of Elementary Matter $1 dots.h 118$:
- *$3":"3$ Tritrion support (Proton core carrier):* $Pi(3":"3) = 3^3 + 3 = 30$, $R D^((1))(3":"3) = 2(30) + 1 = 61$, with free-seat hinge indicator $H_(mu)^([1]) = 1$ (#mainequation("main:eq:free-seat-hinge-provenance")).
- *$3":"4$ Tetratrion support (Neutron core carrier):* $Pi(3":"4) = 4^3 + 4 = 68$, $R D^((1))(3":"4) = 2(68) + 1 = 137$, with fully seated single-hinge cycle $H_(mu)^(upright("cyc")) = 1$.
- *$1":"2$ Dimonon support (Lepton / boundary-link carrier):* $Pi(1":"2) = 2^1 + 2 = 4$, $R D^((1))(1":"2) = 2(4) + 1 = 9$, with boundary free-seat indicator $H_(mu)^([2]) = 1$.

#aod-paragraph[Specialization.]
#tabref("tab:manual2-primitives") and #figref("fig:manual2-primitives-parity") report the exact integer polynomial evaluations alongside clipped $sans("C")_6$ ($L = 6$) support pressures $P^D_(upright("sup"))(p":"q ; 6) = (p + q) min(R D^((1)), 6)$ and overhang burdens $Q^D_(upright("sup"))(p":"q ; 6) = (p + q) max(0, R D^((1)) - 6)$ (#mainequation("main:eq:window-clipped-rho")). Notably, replacing one $3":"3$ Tritrion by one $3":"4$ Tetratrion on $sans("C")_6$ increases clipped support pressure by exactly $Delta P^D_(34 - 33)(6) = 7 dot 6 - 6 dot 6 = 42 - 36 = 6$ trits.

#figure(
  kind: table, [
#manual2-csv-table(
  "/manual2/data/m1/primitives_support_table.csv",
  columns: (0.68fr, 0.45fr, 0.45fr, 0.55fr, 0.62fr, 0.72fr, 0.68fr, 0.68fr, 0.72fr, 1.95fr),
  align: (center, right, right, right, right, center, right, right, right, left),
  size: 7.4pt,
  headers: (
    [Clause], [$p$], [$q$], [$q^p$], [$Pi$], [Hinge], [$R D^((1))$], [$P^D_6$], [$Q^D_6$], [Manual II carrier role],
  ),
  cells: (
    (kind: "raw", col: "clause"),
    "p_order",
    "q_base",
    "q_pow_p",
    "pi_support",
    (kind: "raw", col: "hinge_symbol"),
    "rd_single_hinge",
    "c6_pressure_sup",
    "c6_overhang_sup",
    (kind: "wrap", col: "sector_role"),
  ),
)
  ],
  caption: [Exact support polynomial $Pi(p":"q) = q^p + q$, single-hinge reflection duration $R D^((1)) = 2 Pi + 1$, and $sans("C")_6$-clipped support pressure/overhang across the five reference clauses (live from #raw("primitives_support_table.csv")).],
) <tab:manual2-primitives>

#aod-paragraph[Falsification.]
Applying $R D^((1)) = 2 Pi + 1$ to asymmetric branches $Pi^(-) eq.not Pi^(+)$ or non-unit hinge dwell $H_(mu) eq.not 1$, or equating a support evaluation to a traced admission certificate $K_(upright("prop")) arrow.r^(H T(K; B)) K_(upright("adm"))(B)$ (#mainequation("main:eq:key-proposed-admitted-trace")), violates #mainsection("main:subsec:curling-curl-support-forms").

#aod-provenance[#mainsection("main:subsec:curling-curl-support-forms")\; #mainequation("main:eq:branch-hinge-rd")\; #mainequation("main:eq:branch-hinge-rd-symmetric")\; #mainequation("main:eq:curling-support-model")\; #mainequation("main:eq:single-hinge-symmetric-fixture")\; #mainequation("main:eq:free-seat-hinge-provenance")\; #mainappendix("main:app:cc-count-basis")\; #mainequation("main:app:rd:eq:single-hinge-return").]


== Nuclear Core Inventory, Chiral Beat Parity, and Exoshedding <manual2:inventory-parity-shedding>

#aod-paragraph[Setup.]
Every neutral atomic reference nuclide $nu = ""^A_Z upright("X")$ is indexed on $cal(B)_(upright("curl")) = (3":"3, 3":"4, 1":"2)$ by its integer carrier inventory

$ bold(n)(nu) = (n_(33), n_(34), n_(12)) = (Z, N, Z_e), wide A = Z + N = n_(33) + n_(34), wide Z_e = Z, $ <eq:manual2-nuclear-inventory>

where $Z = n_(33)$ counts nuclear $3":"3$ proton carriers, $N = n_(34) = A - Z$ counts nuclear $3":"4$ neutron carriers, and $Z_e = n_(12)$ counts bound $1":"2$ boundary-link carriers (with $Z_e eq.not Z$ reserved strictly for ionized state records).

#aod-choice("M1-Chain", "Conditional nuclear core contact-hinge bounds")[
  For a nuclear core of $A = n_(33) + n_(34)$ baryon carriers, the unfolded branch support is $Pi_(upright("core"))(Z, N) = 30 n_(33) + 68 n_(34)$ and total nuclide support is $Pi_(upright("tot"))(Z, N, Z_e) = 30 n_(33) + 68 n_(34) + 4 n_(12)$. For $A = 1$ ($""^1 upright("H")$), $R D_(upright("core")) = 2 Pi_(upright("core")) + 1 = 61$. For composite cores $A gt.eq 2$ with $1 lt.eq h_(upright("core")) lt.eq A - 1$ internal fusion hinges (#mainequation("main:eq:fusion-branch-hinge-duration")), conditional core duration lies within the exact integer bracket $Pi_(upright("core")) + 1 lt.eq R D_(upright("core")) lt.eq Pi_(upright("core")) + (A - 1)$, while full 3D multi-baryon contact-tree certification remains explicitly gated behind #raw("HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS").
]

#aod-paragraph[Derivation.]
Decompose each carrier count into opposite-handed chiral pairs plus an unpaired residue modulo $2$ (#mainequation("main:eq:cluster-chiral-parity-split")):

$ n_c = 2 p_c + u_c, wide p_c = floor.l n_c slash 2 floor.r, quad u_c = n_c mod 2 in brace.l 0, 1 brace.r, quad c in brace.l 33, 34, 12 brace.r, $ <eq:manual2-parity-split>

defining both the neutron-hinge parity $u_(34) = n_(34) mod 2$ and the full 3-channel parity vector $bold(u)(nu) = (u_(33), u_(34), u_(12))$. Bare single-carrier cadence differences and core–shell beat contrasts (#mainequation("main:eq:cluster-core-shell-chiral-beat")) evaluate in exact rationals to:

$ Delta R D_(34, 33) = 137 - 61 = 76, wide Delta R D_(34, 12) = 137 - 9 = 128, wide Delta R D_(33, 12) = 61 - 9 = 52, $ <eq:manual2-bare-beat-diff>

$ Delta beta_(34, 12) = frac(137, 137 - 9) - frac(137, 137 + 9) = frac(1233, 9344), wide Delta beta_(33, 12) = frac(61, 61 - 9) - frac(61, 61 + 9) = frac(549, 1820). $ <eq:manual2-bare-beat-contrast>

Consequently, core–shell chiral coupling splits cleanly by $u_(34)$ parity (#mainequation("main:eq:packet-standing-propagating-split")):
- *Even $n_(34)$ ($u_(34) = 0$):* All $n_(34) = 2 p_(34)$ Tetratrion carriers lock into opposite-handed chiral pairs $(chi = +1, chi = -1)$ whose propagating chiral current cancels identically while preserving standing pressure:

$ J^(upright("prop"))_(34, upright("pair")) = 0, wide P^(D, upright("stand"))_(34, upright("pair"))(L) = 2 p_(34) dot C_3 min(R D_(34), L) > 0 quad (p_(34) gt.eq 1), wide Delta beta^(upright("FRG"))_(34) = 0 slash 1. $ <eq:manual2-even-n34-cancellation>

  When $u_(33) = u_(12) = 1$ alongside $u_(34) = 0$—as in $""^1 upright("H")$ $(1, 0, 1)$, $""^(133) upright("Cs")$ $(1, 0, 1)$, and $""^(197) upright("Au")$ $(1, 0, 1)$—the unpaired $3":"3 arrow.l.r 1":"2$ channel still sustains ground-state nuclear–lepton hyperfine coupling despite zero unpaired $3":"4$ contrast.
- *Odd $n_(34)$ ($u_(34) = 1$):* While $p_(34)$ pairs cancel in propagation, the single unpaired $3":"4$ hinge exports active co-chiral versus counter-chiral beat contrast $Delta beta^(upright("FRG"))_(34)(nu) = sigma_(upright("FRG"))(nu) dot (1233 slash 9344)$ into the surrounding boundary shell (and when $bold(u) = (1, 1, 1)$, as in $""^(14) upright("N")$, $""^(98) upright("Tc")$, $""^(210) upright("At")$, and $""^(258) upright("Md")$, odd–odd core hinges compete simultaneously).

Across any boundary closure scope $B$, the fusion closure residual and exoshedding surplus (#mainequation("main:eq:closure-residual"), #mainequation("main:eq:shedding-excess"), #mainequation("main:eq:sheddic-path"), #mainequation("main:eq:exoshedding-lift")) obey:

$ Delta^(upright("close"))(B) = P_W^(SADARop)(B) - C_W^(upright("close"))(B), wide X_(upright("shedding"))(B) = max(0, Delta^(upright("close"))(B)). $ <eq:manual2-closure-shedding>

Whenever $X_(upright("shedding"))(B) > 0$, excess burden routes strictly through a declared even sheddic enclosure:

$ op("SheddicPath")(B) in brace.l E_2^(plus.minus), E_2^0, sans("C")_6, sans("C")_8, sans("C")_(10), dots.h, sans("C")_(2 m) brace.r, $ <eq:manual2-sheddic-paths>

whereas negative $Delta^(upright("close"))(B) < 0$ is retained strictly as an open cooperative binding margin ($X_(upright("shedding")) = 0$), never misread as sheddic surplus.

#figure(
  kind: image, [
#include "../figures/fig_01_primitives_and_parity.typ"
  ],
  caption: [Discrete curling-curl primitives $(1":"2, 3":"3, 3":"4)$, exact $Pi$ and $R D^((1))$ values, and odd/even $n_(34)$ chiral parity split across the 118 primary anchors.],
) <fig:manual2-primitives-parity>

#aod-paragraph[Falsification.]
Erasing standing pair burden $P^(D, upright("stand"))_(34, upright("pair"))$ when $J^(upright("prop"))_(34, upright("pair")) = 0$, conflating even-$n_(34)$ $(1, 0, 1)$ hyperfine coupling with odd-$n_(34)$ $(0, 1, 0)$ Tetratrion contrast, or emitting $X_(upright("shedding")) > 0$ without a declared #eqref("eq:manual2-sheddic-paths") route fails #maintable("main:tab:main-audit-falsification-matrix").

#aod-provenance[#mainsection("main:subsec:cluster-sadar-scale-invariant")\; #mainequation("main:eq:cluster-sadar-balance")\; #mainequation("main:eq:cluster-chiral-parity-split")\; #mainequation("main:eq:cluster-core-shell-chiral-beat")\; #mainequation("main:eq:packet-standing-propagating-split")\; #mainequation("main:eq:closure-residual")\; #mainequation("main:eq:shedding-excess")\; #mainequation("main:eq:sheddic-path")\; #mainequation("main:eq:exoshedding-lift").]
