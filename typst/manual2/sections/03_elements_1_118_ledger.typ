#import "../preamble.typ": *

= The 118-Element Ledger: Primary Isotopic Anchors ($Z = 1$ to $118$) <manual2:elements-ledger>

#aod-paragraph[Setup.]
Every element $Z in brace.l 1, dots.h, 118 brace.r$ is anchored to its primary reference nuclide $nu_Z = ""^(A_Z)_Z upright("X")$ with neutral ground carrier inventory $(n_(33), n_(34), n_(12)) = (Z, A_Z - Z, Z)$ — compressing losslessly under Main's count-compression shorthand $a ; b ; c : L$ (#mainappendix("main:app:cc-compact-shorthand"), #secref("manual2:contact-fusion-ladder")) to `1` at $""^1 upright("H")$ and `a;b` $= Z ; N$ across $Z = 2 dots.h 118$ (#appref("manual2:app:manifest-118")) — together with neutron-hinge parity $u_(34) = n_(34) mod 2$, full 3-channel parity $bold(u) = (Z, N, Z) mod 2$, Coord-0 outer ring occupancy $s slash L_(upright("out"))$, multi-shell FRG closure residual $Delta_(upright("close"))^(upright("FRG"))$, and sheddic surplus $X_(upright("shedding"))^(upright("FRG"))$. At $Z = 84$, Polonium is anchored at $""^(210) upright("Po") = (84, 126, 84)$ (`84;126`) to preserve exact continuity with upstream #raw("RC-052") ($Gamma_9 = 84$ ceiling saturation on $sans("C")_(18)$) and direct $alpha$-emission balance into $""^(206) upright("Pb")$, while longest-lived $""^(209) upright("Po") = (84, 125, 84)$ (`84;125`) is retained in the companion isotope ledger (#tabref("tab:manual2-companion-isotopes")). At $Z = 114$, Flerovium is anchored at observed $""^(289) upright("Fl") = (114, 175, 114)$ (`114;175`), while predicted spherical-closure $""^(298) upright("Fl") = (114, 184, 114)$ (`114;184`) is recorded separately as an unmeasured target.

#aod-paragraph[Derivation & Period Partition.]
Evaluating the self-hosted pure-#raw("num") #raw("manual2-engine") (#raw("manual2/dec/cli.dec")) across all 118 primary anchors partitions the roster into $92$ even-$n_(34)$ paired-Tetratrion cores ($u_(34) = 0$) and $26$ odd-$n_(34)$ active-beat cores ($u_(34) = 1$), with positive Coord-0 FRG ceiling shedding ($X_(upright("shedding"))^(upright("FRG")) > 0$) occurring at the $7$ filled ring boundaries $Z in brace.l 14, 24, 36, 50, 66, 84, 104 brace.r$ (#figref("fig:manual2-elements-118-map")).

#figure(
  kind: image, [
#include "../figures/fig_03_elements_1_118_sadar_map.typ"
  ],
  caption: [Complete 118-element $(n_(33), n_(34))$ chiral parity distribution and multi-shell FRG closure residual $Delta_(upright("close"))^(upright("FRG"))$ across $Z = 1 dots.h 118$.],
) <fig:manual2-elements-118-map>

== Periods 1–3: $E_2$ and $sans("C")_6$ Light-Element Closures ($Z = 1$ to $18$) <manual2:ledger-p1-p3>

#aod-paragraph[Specialization (Periods 1–3).]
Period 1 ($Z = 1 dots.h 2$) establishes the minimal $1":"2$ baseline at $""^1 upright("H")$ $(1, 0, 1)$ ($hat(P)^D_(S_1) = -1$, Lyman $2 arrow.r 1$ $Delta hat(P)^D = 3 slash 4$) and closes the $alpha$-core $""^4 upright("He")$ $(2, 2, 2)$ with zero chiral propagation. Periods 2 and 3 ($Z = 3 dots.h 18$) traverse the L-tier and M-tier $E_2 + sans("C")_6$ closures through exact multi-$alpha$ spine anchors $""^(12) upright("C") = 3 times (2, 2, 2)$ ($Gamma_3 = 6$ $sans("C")_6$ spine), $""^(16) upright("O") = 4 times (2, 2, 2)$, $""^(24) upright("Mg") = 6 times (2, 2, 2)$, $""^(28) upright("Si") = 7 times (2, 2, 2)$ ($Gamma_4 = 14$ $sans("C")_8$ ceiling), and $""^(32) upright("S") = 8 times (2, 2, 2)$, contrasting odd-$n_(34)$ active-beat $""^9 upright("Be")$ $(4, 5, 4)$ and odd–odd $""^(14) upright("N")$ $(7, 7, 7)$ against noble gates $""^(20) upright("Ne")$ and $""^(40) upright("Ar")$ (#tabref("tab:manual2-elements-p1-p3")).

#figure(
  kind: table, [
#manual2-csv-table(
  "/manual2/data/m1/elements_period_p1_p3.csv",
  columns: (0.34fr, 0.56fr, 0.80fr, 0.78fr, 0.68fr, 0.56fr, 0.46fr, 0.52fr, 0.48fr, 1.85fr, 0.92fr),
  align: (right, left, left, center, left, center, center, right, right, left, left),
  size: 6.6pt,
  inset: (x: 1.8pt, y: 2.2pt),
  headers: (
    [$Z$], [Nucl.], [Element], [$(n_(33),n_(34),n_(12))$], [$n_(34)$ par.], [$bold(u)$], [Ring], [Seat], [$Delta_(upright("cl"))$], [Native #box[A$Omega$D] core–shell topology], [Ext. tag ($Qext$)],
  ),
  cells: (
    "z",
    (kind: "raw", col: "nuclide_label"),
    "element_name",
    (kind: "raw", col: "inventory_tuple"),
    "n34_parity",
    (kind: "raw", col: "parity_3tuple"),
    (kind: "raw", col: "coord0_ring"),
    (kind: "raw", col: "outer_seat_frac"),
    (kind: "minus", col: "delta_close_frg"),
    (kind: "wrap", col: "native_coupling_note"),
    (kind: "raw-wrap", col: "ext_spectroscopic_tag"),
  ),
)
  ],
  caption: [Periods 1–3 primary anchor ledger ($Z = 1 dots.h 18$, live from #raw("elements_period_p1_p3.csv")).],
) <tab:manual2-elements-p1-p3>


== Periods 4–5: $sans("C")_(10)$ Decon Insertion and Peak Binding Spine ($Z = 19$ to $54$) <manual2:ledger-p4-p5>

#aod-paragraph[Specialization (Periods 4–5).]
Periods 4 and 5 ($Z = 19 dots.h 54$) insert the 10-seat $sans("C")_(10)$ decon inner-reflection tiers. Key structural anchors include deca-$alpha$ $""^(40) upright("Ca")$ $(20, 20, 20)$, half-decon bypass $""^(52) upright("Cr")$ ($Gamma_5 = 24$ $sans("C")_(10)$ ceiling), nuclear contact-equilibrium reference $""^(56) upright("Fe")$ $(26, 30, 26)$ ($X_(upright("shedding"))^(upright("FRG")) = 0$, $Delta_(upright("close"))^(upright("FRG")) = -120$), Coord-0 $sans("C")_(12)$ ceiling $""^(84) upright("Kr")$ ($Gamma_6 = 36$), odd–odd unresolvable hinge mismatch $""^(98) upright("Tc")$ $(43, 55, 43)$ ($bold(u) = (1, 1, 1)$), drawn-in $sans("C")_(10)$ closure $""^(106) upright("Pd")$ $(46, 60, 46)$, and Coord-0 $sans("C")_(14)$ ceiling $""^(120) upright("Sn")$ ($Gamma_7 = 50$, #tabref("tab:manual2-elements-p4-p5")).

#figure(
  kind: table, [
#manual2-csv-table(
  "/manual2/data/m1/elements_period_p4_p5.csv",
  columns: (0.34fr, 0.58fr, 0.82fr, 0.82fr, 0.68fr, 0.56fr, 0.48fr, 0.54fr, 0.50fr, 1.80fr, 0.94fr),
  align: (right, left, left, center, left, center, center, right, right, left, left),
  size: 6.4pt,
  inset: (x: 1.7pt, y: 2.0pt),
  headers: (
    [$Z$], [Nucl.], [Element], [$(n_(33),n_(34),n_(12))$], [$n_(34)$ par.], [$bold(u)$], [Ring], [Seat], [$Delta_(upright("cl"))$], [Native #box[A$Omega$D] core–shell topology], [Ext. tag ($Qext$)],
  ),
  cells: (
    "z",
    (kind: "raw", col: "nuclide_label"),
    "element_name",
    (kind: "raw", col: "inventory_tuple"),
    "n34_parity",
    (kind: "raw", col: "parity_3tuple"),
    (kind: "raw", col: "coord0_ring"),
    (kind: "raw", col: "outer_seat_frac"),
    (kind: "minus", col: "delta_close_frg"),
    (kind: "wrap", col: "native_coupling_note"),
    (kind: "raw-wrap", col: "ext_spectroscopic_tag"),
  ),
)
  ],
  caption: [Periods 4–5 primary anchor ledger ($Z = 19 dots.h 54$, live from #raw("elements_period_p4_p5.csv")).],
) <tab:manual2-elements-p4-p5>


== Period 6: $sans("C")_(14)$ Inner Fold, Metrological Anchors, and $Gamma_9 = 84$ Ceiling ($Z = 55$ to $86$) <manual2:ledger-p6>

#aod-paragraph[Specialization (Period 6).]
Period 6 ($Z = 55 dots.h 86$) opens at SI frequency normalizer $""^(133) upright("Cs")$ $(55, 78, 55)$ ($bold(u) = (1, 0, 1)$), inserts the 14-seat $sans("C")_(14)$ lanthanide inner fold across $N = 82$ cores ($""^(138) upright("Ba") dots.h ""^(142) upright("Nd")$), flags unstable fold $""^(145) upright("Pm")$, crosses Coord-0 $Gamma_8 = 66$ at $""^(164) upright("Dy")$, and traverses the upstream #raw("RC-052") heavy-metal benchmark triad: paired clock reference $""^(174) upright("Yb")$ $(70, 104, 70)$ ($s = 4 slash 18$), catalytic odd-$n_(34)$ $""^(195) upright("Pt")$ $(78, 117, 78)$, terminal decay sink $""^(208) upright("Pb")$ $(82, 126, 82)$ ($s = 16 slash 18$, $Delta_(upright("close"))^(upright("FRG")) = -132$), and $Gamma_9 = 84$ ceiling-saturated $""^(210) upright("Po")$ $(84, 126, 84)$ ($s = 18 slash 18$, $X_(upright("shedding"))^(upright("FRG")) = 342$, #tabref("tab:manual2-elements-p6")).

#figure(
  kind: table, [
#manual2-csv-table(
  "/manual2/data/m1/elements_period_p6.csv",
  columns: (0.34fr, 0.58fr, 0.84fr, 0.88fr, 0.72fr, 0.56fr, 0.48fr, 0.54fr, 0.50fr, 1.76fr, 0.94fr),
  align: (right, left, left, center, left, center, center, right, right, left, left),
  size: 6.4pt,
  inset: (x: 1.7pt, y: 2.0pt),
  headers: (
    [$Z$], [Nucl.], [Element], [$(n_(33),n_(34),n_(12))$], [$n_(34)$ par.], [$bold(u)$], [Ring], [Seat], [$Delta_(upright("cl"))$], [Native #box[A$Omega$D] core–shell topology], [Ext. tag ($Qext$)],
  ),
  cells: (
    "z",
    (kind: "raw", col: "nuclide_label"),
    "element_name",
    (kind: "raw", col: "inventory_tuple"),
    "n34_parity",
    (kind: "raw", col: "parity_3tuple"),
    (kind: "raw", col: "coord0_ring"),
    (kind: "raw", col: "outer_seat_frac"),
    (kind: "minus", col: "delta_close_frg"),
    (kind: "wrap", col: "native_coupling_note"),
    (kind: "raw-wrap", col: "ext_spectroscopic_tag"),
  ),
)
  ],
  caption: [Period 6 primary anchor ledger ($Z = 55 dots.h 86$, live from #raw("elements_period_p6.csv")).],
) <tab:manual2-elements-p6>


== Period 7 & Companion Ledger: Actinides, Transactinides, and Terminal Closure ($Z = 87$ to $118$) <manual2:ledger-p7>

#aod-paragraph[Specialization (Period 7 & Companion Nuclides).]
Period 7 ($Z = 87 dots.h 118$) spans primordial actinides $""^(232) upright("Th")$ and $""^(238) upright("U")$, odd-$n_(34)$ transuranics ($""^(247) upright("Cm")$ through $""^(270) upright("Bh")$), Coord-0 $Gamma_(10) = 104$ $sans("C")_(20)$ ceiling saturation at $""^(267) upright("Rf")$ ($s = 20 slash 20$, $X_(upright("shedding"))^(upright("FRG")) = 390$), Island-of-Stability anchor $""^(289) upright("Fl")$ $(114, 175, 114)$, and terminal table closure $""^(294) upright("Og")$ $(118, 176, 118)$ ($s = 14 slash 22$ on $sans("C")_(22)$, paired $bold(u) = (0, 0, 0)$, #tabref("tab:manual2-elements-p7")). #tabref("tab:manual2-companion-isotopes") records the 10 companion and predicted target nuclides (#raw("H-2"), #raw("H-3"), #raw("Ni-62"), #raw("Yb-171"), #raw("Yb-176"), #raw("Pb-206"), #raw("Pb-207"), #raw("Po-209"), #raw("U-235"), and predicted #raw("Fl-298")).

#figure(
  kind: table, [
#manual2-csv-table(
  "/manual2/data/m1/elements_period_p7.csv",
  columns: (0.34fr, 0.60fr, 0.86fr, 0.90fr, 0.72fr, 0.56fr, 0.48fr, 0.54fr, 0.50fr, 1.72fr, 0.94fr),
  align: (right, left, left, center, left, center, center, right, right, left, left),
  size: 6.4pt,
  inset: (x: 1.7pt, y: 2.0pt),
  headers: (
    [$Z$], [Nucl.], [Element], [$(n_(33),n_(34),n_(12))$], [$n_(34)$ par.], [$bold(u)$], [Ring], [Seat], [$Delta_(upright("cl"))$], [Native #box[A$Omega$D] core–shell topology], [Ext. tag ($Qext$)],
  ),
  cells: (
    "z",
    (kind: "raw", col: "nuclide_label"),
    "element_name",
    (kind: "raw", col: "inventory_tuple"),
    "n34_parity",
    (kind: "raw", col: "parity_3tuple"),
    (kind: "raw", col: "coord0_ring"),
    (kind: "raw", col: "outer_seat_frac"),
    (kind: "minus", col: "delta_close_frg"),
    (kind: "wrap", col: "native_coupling_note"),
    (kind: "raw-wrap", col: "ext_spectroscopic_tag"),
  ),
)
  ],
  caption: [Period 7 primary anchor ledger ($Z = 87 dots.h 118$, live from #raw("elements_period_p7.csv")).],
) <tab:manual2-elements-p7>

#figure(
  kind: table, [
#manual2-csv-table(
  "/manual2/data/m1/companion_and_target_isotopes.csv",
  columns: (0.62fr, 0.34fr, 0.88fr, 0.72fr, 0.58fr, 0.52fr, 0.88fr, 0.52fr, 1.85fr, 1.15fr),
  align: (left, right, center, left, center, center, right, right, left, left),
  size: 6.6pt,
  inset: (x: 1.8pt, y: 2.2pt),
  headers: (
    [Isotope], [$Z$], [$(n_(33),n_(34),n_(12))$], [$n_(34)$ par.], [$bold(u)$], [Seat], [$3":"4$ hyp.], [$Delta_(upright("cl"))$], [Native companion / target role], [$Qext$ gate],
  ),
  cells: (
    (kind: "raw", col: "isotope_id"),
    "z",
    (kind: "raw", col: "inventory_tuple"),
    "n34_parity",
    (kind: "raw", col: "parity_3tuple"),
    (kind: "raw", col: "outer_seat_frac"),
    (kind: "rat", col: "hyperfine_34_contrast"),
    (kind: "minus", col: "delta_close_frg"),
    (kind: "wrap", col: "native_note"),
    (kind: "raw-wrap", col: "qext_gate"),
  ),
)
  ],
  caption: [Typed companion benchmark and predicted target nuclide ledger, separating executed D0 companions from predicted unobserved #raw("Fl-298") (live from #raw("companion_and_target_isotopes.csv")).],
) <tab:manual2-companion-isotopes>

#aod-paragraph[Falsification.]
Any row with $n_(33) + n_(34) eq.not A$, neutral $n_(12) eq.not Z$, inconsistent parity $bold(u) eq.not (n_(33), n_(34), n_(12)) mod 2$, or promotion of unobserved #raw("Fl-298") to an evaluated #raw("AME2020")/#raw("NUBASE2020") measurement falsifies this ledger.

#aod-provenance[#mainsection("main:subsec:curling-curl-support-forms")\; #mainappendix("main:app:cc-compact-shorthand")\; #mainsection("main:subsec:cluster-sadar-scale-invariant")\; #mainsection("main:subsec:coord-zero-support-enclosure-grouping")\; #mainequation("main:eq:cluster-chiral-parity-split")\; #mainequation("main:eq:frg-identity")\; #mainsection("main:subsec:naming-audit").]
