#import "../preamble.typ": *

= Tiered Shell Closures and Dual Capacity Architecture <manual2:shell-architecture>

#aod-paragraph[Setup.]
Main establishes concentric even-enclosure seating $sans("C")_(2 k)$ ($k gt.eq 3$: hexon $sans("C")_6$, octon $sans("C")_8$, decon $sans("C")_(10)$, $dots.h$, #mainappendix("main:app:cc-support-enclosure-names")), odd-window transition routing $sans("C")_(2 k) arrow.r.bar L arrow.r.bar sans("C")_(2 k + 2)$ via $op("Yro")_L (K; B)$ (#mainequation("main:eq:odd-support-index"), #maintable("main:tab:main-enclosure-shedding-ladder")), and the cumulative Coord-0 support-enclosure ladder (#mainsection("main:subsec:coord-zero-support-enclosure-grouping")):

$ Gamma_m = sum_(k = 3)^m 2 k = m(m + 1) - 6, wide m in brace.l 3, dots.h, 11 brace.r, $ <eq:manual2-coord0-gamma>

evaluating to $Gamma_3 dots.h Gamma_(11) = 6, 14, 24, 36, 50, 66, 84, 104, 126$. To represent periodic valence handoffs across Periods $1 dots.h 7$ without importing continuous quantum numbers into Main ontology, we pair Main's Coord-0 $Gamma_m$ spine with an explicit downstream harmonic sub-enclosure model.

#aod-choice("M1-Shell", "7-tier harmonic 2n^2 sub-enclosure partition & active Z <= 118 period closure")[
  Each principal harmonic tier $n in brace.l 1, dots.h, 7 brace.r$ (#raw("K, L, M, N, O, P, Q")) decomposes into $n$ concentric odd-step sub-enclosures of capacities $2(2 ell + 1) in brace.l 2, 6, 10, 14, dots.h brace.r$ ($ell = 0, dots.h, n - 1$), built from minimal Dimonon handoff $E_2$ ($2$), hexon $sans("C")_6$ ($6$), decon $sans("C")_(10)$ ($10$), and tetradecon $sans("C")_(14)$ ($14$). Across the 118-element table, lifted $(n + ell)$ step-order return populates active tier capacities $(2, 8, 18, 32, 32^(*), 18^(*), 8^(*))$ and closes Periods $1 dots.h 7$ at cumulative $Z in brace.l 2, 10, 18, 36, 54, 86, 118 brace.r$. Conventional spectroscopic tags (#raw("1s..7p")) are retained solely as external reference descriptors.
]

#aod-paragraph[Derivation.]
Summing the odd-step sub-enclosure capacities over $ell = 0, dots.h, n - 1$ yields the exact discrete harmonic identity for every tier $n gt.eq 1$:

$ C_(upright("native"))(n) = sum_(ell = 0)^(n - 1) 2(2 ell + 1) = 2 sum_(ell = 0)^(n - 1) (2 ell + 1) = 2 n^2, $ <eq:manual2-harmonic-2n2>

while summing the active $(n + ell)$-ordered occupancies across Tiers #raw("K..Q") and across Periods $P = 1 dots.h 7$ closes identically on $Z = 118$:

$ sum_(n = 1)^7 C_(upright("active"))(n) &= 2 + 8 + 18 + 32 + 32 + 18 + 8 = 118, \
  sum_(P = 1)^7 Delta Z_P &= 2 + 8 + 8 + 18 + 18 + 32 + 32 = 118. $ <eq:manual2-active-118-sum>

Simultaneously, on Main's Coord-0 spine #eqref("eq:manual2-coord0-gamma"), every element $Z in brace.l 1, dots.h, 118 brace.r$ maps uniquely to $m(Z) = min brace.l m gt.eq 3 : Gamma_m gt.eq Z brace.r$, outer ring $L_(upright("out")) = 2 m(Z)$, 4-step spiral decomposition $(c_L, r_L) = (floor.l L_(upright("out")) slash 4 floor.r, med L_(upright("out")) mod 4)$, unit Dimon clipped pressure $P^D_(1":"2)(L_(upright("out"))) = 3 min(9, L_(upright("out")))$, and unit Dimon overhang $Q^D_(1":"2)(L_(upright("out"))) = 3 max(0, 9 - L_(upright("out")))$ (dropping from $9$ on $sans("C")_6$ and $3$ on $sans("C")_8$ to exact zero $Q^D_(1":"2)(L) = 0$ on decon $sans("C")_(10)$ and all higher $L gt.eq 10$). Inner filled $1":"2$ gate count $G_(upright("in")) = Gamma_(m(Z)-1)$ and outer seat occupancy $s = Z - G_(upright("in")) in brace.l 1, dots.h, L_(upright("out")) brace.r$ leave $Gamma_(11) - 118 = 126 - 118 = 8$ unfilled $sans("C")_(22)$ reference slots above Oganesson ($Z = 118$, $s = 14 slash 22$).

#aod-paragraph[Specialization.]
#tabref("tab:manual2-shell-tiers") presents the 7-tier #raw("Choice M1-Shell") capacity ledger (#raw("K..Q")), #tabref("tab:manual2-coord0-ladder") presents Main's Coord-0 $Gamma_m$ enclosure ladder ($m = 3 dots.h 11$, including $(c_L, r_L)$, $Q^D_(1":"2)$, and filled shared core `m;m;0:2m`), and #figref("fig:manual2-dual-shell-atlas") plots both exact integer progressions directly from the verified CSV manifests.

#figure(
  kind: table, [
#manual2-csv-table(
  "/manual2/data/m1/shell_tier_architecture.csv",
  columns: (0.62fr, 0.72fr, 0.56fr, 0.62fr, 0.58fr, 1.45fr, 1.55fr, 0.90fr),
  align: (left, center, right, right, right, left, left, left),
  size: 7.2pt,
  headers: (
    [Tier], [Shell], [$2 n^2$], [Active], [$Sigma Z$], [Active sub-enclosure handoff], [Boundary closure form], [Ext. tag ($Qext$)],
  ),
  cells: (
    "tier_label",
    "shell_code",
    "native_2n2",
    (kind: "raw", col: "active_table_cap"),
    "cumulative_active_z",
    (kind: "wrap", col: "active_subring_handoff"),
    (kind: "wrap", col: "boundary_closure_form"),
    (kind: "raw-wrap", col: "ext_subshell_tag"),
  ),
)
  ],
  caption: [Tiered #raw("Choice M1-Shell") harmonic $2 n^2$ capacity and active $Z lt.eq 118$ sub-enclosure handoff architecture alongside quarantined spectroscopic tags (live from #raw("shell_tier_architecture.csv")).],
) <tab:manual2-shell-tiers>

#figure(
  kind: table, [
#manual2-csv-table(
  "/manual2/data/m1/coord0_enclosure_ladder.csv",
  columns: (0.38fr, 0.52fr, 0.38fr, 0.78fr, 0.38fr, 0.38fr, 0.44fr, 0.46fr, 0.52fr, 0.52fr, 0.68fr, 0.74fr, 1.18fr),
  align: (right, center, right, left, right, right, right, right, right, right, center, center, left),
  size: 6.4pt,
  inset: (x: 1.5pt, y: 2.0pt),
  headers: (
    [$m$], [Ring], [$L$], [Name], [$c_L$], [$r_L$], [$P^D_(1":"2)$], [$Q^D_(1":"2)$], [$Gamma_(m-1)$], [$Gamma_m$], [Active $Z$], [Shared core], [1–118 status],
  ),
  cells: (
    "group_m",
    (kind: "raw", col: "enclosure_symbol"),
    "enclosure_L",
    "enclosure_name",
    "four_step_c",
    "four_step_r",
    "dimon_P_D",
    "dimon_Q_D",
    "gamma_prev",
    "gamma_m",
    (kind: "raw", col: "active_z_span"),
    (kind: "raw", col: "filled_shared_core"),
    (kind: "raw-wrap", col: "ceiling_status"),
  ),
)
  ],
  caption: [Main Coord-0 concentric even-enclosure stack $Gamma_m = m(m + 1) - 6$ across $m = 3 dots.h 11$ ($sans("C")_6 dots.h sans("C")_(22)$), showing 4-step $(c_L, r_L) = op("divmod")(L, 4)$, Dimon overhang vanishing $Q^D_(1":"2) = 0$ for $L gt.eq 10$, filled shared core `m;m;0:2m`, and $14 slash 22$ outer seating at $Z = 118$ (live from #raw("coord0_enclosure_ladder.csv")).],
) <tab:manual2-coord0-ladder>

#figure(
  kind: image, [
#include "../figures/fig_02_dual_shell_capacity_atlas.typ"
  ],
  caption: [Dual boundary seating atlas comparing #raw("Choice M1-Shell") native $2 n^2$ versus active $Z lt.eq 118$ tier occupancy and Main's cumulative Coord-0 $Gamma_m$ gate stack.],
) <fig:manual2-dual-shell-atlas>

#aod-paragraph[Falsification.]
Treating external #raw("spdf") orbital labels as native Main axioms, violating $sum_(n=1)^7 C_(upright("active"))(n) = 118$, or breaking Coord-0 continuity with upstream #raw("RC-052") (#raw("Yb") $4 slash 18$, #raw("Pb") $16 slash 18$, #raw("Po") $18 slash 18$ on $sans("C")_(18)$) falsifies this section.

#aod-provenance[#mainsection("main:subsec:coord-zero-support-enclosure-grouping")\; #mainsection("main:subsec:support-enclosure-even-sequence")\; #mainequation("main:eq:odd-support-index")\; #mainappendix("main:app:cc-support-enclosure-names")\; #maintable("main:tab:cc-support-enclosure-names")\; #maintable("main:tab:main-enclosure-shedding-ladder").]
