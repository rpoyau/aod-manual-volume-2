#import "../preamble.typ": *

= Compact `a;b;c:L` Shorthand, Single-Center Contact-Fusion Ladder, and Exoshedding Lift <manual2:contact-fusion-ladder>

== Bijective Count-Compression Shorthand and Ionized / Odd-Window States <manual2:compact-shorthand>

#aod-paragraph[Setup.]
Main establishes semicolon-delimited count-compression shorthand $a ; b ; c : L$ (and odd-window $a ; b ; c : L upright("yro")$) over $cal(B)_(upright("curl")) = (3":"3, 3":"4, 1":"2)$ with deterministic elision onto $a ; b$ and $a$ (#mainappendix("main:app:cc-count-compression"), #mainappendix("main:app:cc-compact-shorthand")). Across Manual Volume II, every neutral primary anchor $nu_Z = ""^(A_Z)_Z upright("X")$ ($Z = 1 dots.h 118$) satisfies $a = c = Z$, $b = N = A_Z - Z$, and $L = L_(upright("def"))(Z) = 2 m(Z)$ ($Gamma_(m-1) < Z lt.eq Gamma_m$), compressing losslessly to `1` at $""^1 upright("H")$ ($1 ; 0 ; 1 : 6$) and `a;b` across $Z = 2 dots.h 118$ (`2;2` through `118;176`), while preserving separate local outer-ring seat projections $chevron.l s : 0 : s :: L chevron.r$ ($s = Z - Gamma_(m-1)$) in #raw("coord0_seat_decl").

#aod-paragraph[Derivation (Non-Elidable Guards).]
Bijective round-trip recovery $op("parse")(op("compact")(x)) = x$ requires retaining all four fields $a ; b ; c : L$ whenever any neutral default-enclosure premise fails:
1. *Zero-Tritrion states ($a = 0$):* Bare Tetratrion support `0;1;0:6` ($n^0$, $a = 0, b = 1, c = 0$) and odd-window Dimon transit `0;0;1:9yro` ($L = 9$ odd, `yro = 1`) forbid elision; bare `"0"` is rejected fail-closed (#raw("nc06_invalid_shorthand_or_endothermic_shed.dec")).
2. *Charged / stripped cores ($c eq.not a$, $Delta q = a - c eq.not 0$):* Bare proton core `1;0;0:6` ($Delta q = +1$), stripped $alpha^(2+)$ core `2;2;0:6` ($Delta q = +2$), filled shared-core templates `m;m;0:2m` (`3;3;0:6` through `11;11;0:22`), and divalent `12;12;10:8` ($Delta q = +2$) retain explicit `;c:L`.
3. *Non-default or odd windows ($L eq.not L_(upright("def"))(a)$ or `yro`):* Any fixed-inventory REOS step $L_2 > L_(upright("def"))(a)$ (#mainequation("main:eq:awareness-reos-response")) or odd transition window $L = 2 m + 1$ retains explicit `:L` or `:Lyro`.


== Single-Center Contact-Fusion Ladder (`F01..F15`) and $Gamma_m$ Exoshedding Lifts <manual2:single-center-fusion>

#aod-paragraph[Setup.]
Main defines binary fusion of closed compressed curling-curl forms $hat(F) = op("Compress")(F)$ and $hat(G) = op("Compress")(G)$ across a single shared hinge $mu$ on boundary scope $B$ (#mainsection("main:subsec:fusion-closure"), #mainequation("main:eq:fusion-closure"), #mainequation("main:eq:fusion-branch-hinge-duration")):

$ op("Fuse")_B (F, G) := op("Close")_B (hat(F) med mu med hat(G)), wide R D_(upright("fuse"))(F, G ; B) = Pi^(-)_(hat(F))(B) + H_(mu, hat(F), hat(G))(B) + Pi^(+)_(hat(G))(B), $ <eq:manual2-contact-fusion>

with rung residual and sheddic surplus (#mainequation("main:eq:fusion-rung-residual"), #mainequation("main:eq:fusion-rung-shedding-surplus")):

$ S_(n + 1) = P^D_(n + 1) - C_(upright("close"), n + 1), wide X_(upright("shedding"), n + 1) = max(0, S_(n + 1)). $ <eq:manual2-fusion-rung-residual>

When cumulative core charge $a_(upright("out")) = a_F + a_G$ crosses a Coord-0 group ceiling $Gamma_m = m(m + 1) - 6$, outward surplus supplies proposed lifted support across enclosures via #mainsection("main:subsec:exoshedding-lift") (#mainequation("main:eq:exoshedding-lift"), #mainequation("main:eq:higher-scope-fusion")):

$ K^(r + 1)_(upright("prop")) = op("Lift")_(B_r arrow.r B_(r + 1))(X_(upright("exo"), r)), wide L_(upright("out")) = L_(upright("def"))(a_(upright("out"))) > max(L_F, L_G). $ <eq:manual2-exoshedding-lift>

#aod-choice("M1-Fusion", "Single-center (n_F = 1) contact-fusion rung fixture F01..F15")[
  Manual Volume II restricts fusion to *single-center* ($n_F = 1$) Coord-0 enclosures where both reactants seat into one shared core under a unit contact hinge $H_(mu) = 1$ with window-compressed branch support $Pi(hat(F)) = a_F min(30, L_F) + b_F min(68, L_F)$. Across the 15-rung reference ladder `F01..F15` (`1` through `28;32`), rung pressure/closure pairs $(P^D_(n+1), C_(upright("close"),n+1))$ are declared as explicit D0 fixture inputs in #raw("roster_1_118.dec") to audit #eqref("eq:manual2-fusion-rung-residual") and #eqref("eq:manual2-exoshedding-lift"), while full 3D internal multi-baryon contact-tree certification remains gated under #raw("HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS") and empirical `AME2020` reaction $Q$-values remain quarantined in $Qext$.
]

#aod-paragraph[Derivation & Structural Landmarks.]
Evaluating `m2_verify_contact_fusion_ladder()` in #raw("manual2/dec/calculus.dec") across `F01..F15` establishes five structural transitions (#tabref("tab:manual2-contact-fusion-ladder"), #figref("fig:manual2-contact-fusion-ladder")):
1. *Shared hexon initiation, TTL hinge rebalance, and closed duad (`F01..F03`):* `1 + 0;1;0:6 -> 1;1` ($R D_(upright("fuse")) = 6 + 1 + 6 = 13$, $S = +6$) initiates shared $sans("C")_6$ pairing\; `1;1 + 0;1;0:6 -> 1;2` ($R D_(upright("fuse")) = 19$, $S = +6$) triggers `TTL` weak hinge rebalance toward `2;1` (#mainequation("main:eq:support-enclosure-retention"))\; symmetric `1;1 + 1;1 -> 2;2` ($R D_(upright("fuse")) = 25$, $S = +24$) locks the closed $alpha$-duad core.
2. *Unpinned `4;4` saddle split versus `4;5` pin-curl bridge (`F04..F06`):* Direct duad–duad contact `2;2 + 2;2 -> 4;4` ($R D_(upright("fuse")) = 49$) incurs open binding deficit $S = 294 - 300 = -6 < 0$ ($X_(upright("shedding")) = 0$), splitting terminally without a bridging hinge, whereas inserting one $3":"4$ Tetratrion (`4;4 + 0;1;0:6 -> 4;5`, $R D_(upright("fuse")) = 55$) restores positive pin-curl closure ($S = +6$, $X_(upright("shedding")) = 6$) and bridges triple-$alpha$ closure onto hexon apex `6;6` ($a = Gamma_3 = 6$, $S = +18$).
3. *Three $Gamma_m$ Exoshedding Lifts and $Q^D_(1":"2)(10) = 0$ overhang clearance (`F07..F11`, `F14`):* Exactly three rungs satisfy $L_(upright("out")) > max(L_F, L_G)$: `F07` (`6;6 + 2;2 -> 8;8`, lifting $sans("C")_6 arrow.r sans("C")_8$ across $Gamma_3 = 6$ onto exact 4-step $(c_L, r_L) = (2, 0)$ closure), `F11` (`14;14 + 2;2 -> 16;16`, lifting $sans("C")_8 arrow.r sans("C")_(10)$ across $Gamma_4 = 14$ where $1":"2$ shell overhang vanishes identically, $Q^D_(1":"2)(10) = 3 max(0, 9 - 10) = 0$), and `F14` (`24;28 + 2;2 -> 26;30`, lifting $sans("C")_(10) arrow.r sans("C")_(12)$ across $Gamma_5 = 24$).
4. *Final $a = b$ symmetry ceiling and mandatory $b > a$ excess (`F12..F13`):* `18;18 + 2;2 -> 20;20` ($4 times 5";"5";"0":"10$, $R D_(upright("fuse")) = 385$) marks the terminal neutral $a = b$ anchor on the ladder\; closing the $Gamma_5 = 24$ decon apex at `24;28` (`F13`, $R D_(upright("fuse")) = 473$) mandates $b > a$ ($N > Z$) Tetratrion stabilization for all $Z > 20$.
5. *$sans("C")_(12)$ turnover at `26;30` versus post-peak endothermic deficit at `28;32` (`F14..F15`):* Lifting into $sans("C")_(12)$ at `26;30` ($""^(56) upright("Fe")$, $R D_(upright("fuse")) = 545$) narrows net rung surplus to its positive minimum $S = +6$ ($X_(upright("shedding")) = 6$), whereas the next $alpha$-step `26;30 + 2;2 -> 28;32` (`F15`, $R D_(upright("fuse")) = 697$) crosses into endothermic deficit $S = 2736 - 2748 = -12 < 0$ ($X_(upright("shedding")) = 0$).

#figure(
  kind: table, [
#manual2-csv-table(
  "/manual2/data/m1/contact_fusion_ladder.csv",
  columns: (0.98fr, 0.40fr, 0.54fr, 0.48fr, 0.68fr, 0.38fr, 0.64fr, 0.46fr, 0.46fr, 0.50fr, 0.50fr, 0.42fr, 0.38fr, 1.32fr),
  align: (left, center, center, center, center, center, center, right, right, right, right, right, right, left),
  size: 5.9pt,
  inset: (x: 1.4pt, y: 1.9pt),
  headers: (
    [Rung], [$F$], [$G$], [Prod.], [Full], [$L_(upright("out"))$], [Lift], [$Pi(hat(F))$], [$R D_(upright("fuse"))$], [$P^D$], [$C_(upright("cl"))$], [$S$], [$X_(upright("sh"))$], [Quarantined note ($Qext$)],
  ),
  cells: (
    (kind: "raw-wrap", col: "rung_id"),
    (kind: "raw", col: "F"),
    (kind: "raw", col: "G"),
    (kind: "raw", col: "product_short"),
    (kind: "raw", col: "product_full"),
    "L_out",
    (kind: "raw", col: "exoshedding_lift"),
    "Pi_F_hat",
    "RD_fuse",
    "P_D_rung",
    "C_close_rung",
    (kind: "minus", col: "S_residual"),
    "X_shedding",
    (kind: "wrap", col: "quarantined_note"),
  ),
)
  ],
  caption: [Single-center ($n_F = 1$) contact-fusion ladder `F01..F15` from `1;1` to post-peak `28;32`, showing compressed support $Pi(hat(F))$, $R D_(upright("fuse"))$, $Gamma_m$ exoshedding lifts, and closure residuals $S_(n+1)$ (live from #raw("contact_fusion_ladder.csv")).],
) <tab:manual2-contact-fusion-ladder>

#figure(
  kind: image, [
#include "../figures/fig_06_contact_fusion_ladder.typ"
  ],
  caption: [Compressed fusion duration $R D_(upright("fuse"))$ and rung closure residual $S_(n+1)$ across `F01..F15`, highlighting the three $Gamma_m$ exoshedding lifts (`8;8`, `16;16`, `26;30`), the `4;4` split versus `4;5` pin-curl, and the `26;30 -> 28;32` endothermic turnover.],
) <fig:manual2-contact-fusion-ladder>

#aod-paragraph[Scope Handoff ($n_F = 1$ Single-Center Matter I vs. $n_F gt.eq 2$ Molecular Link-Closure) & Falsification.]
Single-center fusion ($n_F = 1$) seats all fused carriers inside one Coord-0 core (`10;8` $= 10 ; 8 ; 10 : 8$, a single $Z = 10, A = 18$ nuclide on $sans("C")_8$), whereas adjacent multi-center link-closure $L_(i, i+1) = op("Close")_(B_(i,i+1))(hat(F)_i med mu med hat(F)_(i+1))$ (#mainsection("main:subsec:link-closure-ladder"), #mainequation("main:eq:link-closure-ladder")) preserves $n_F gt.eq 2$ separate Coord-0 cores coupled only through shared valence $1":"2$ duads (such as 3-center `1-8;8-1`, sharing identical aggregate counts $(10, 8, 10)$ with `10;8` while belonging strictly to downstream *Matter II — Molecular*). Emitting $X_(upright("shedding")) > 0$ on deficit rungs (`F04` or `F15`), eliding `;c:L` when $a = 0$ or $c eq.not a$, conflating single-center `10;8` with 3-center `1-8;8-1`, or promoting #raw("Choice M1-Fusion") fixture inputs to a parameter-free 3D nuclear tree proof while #raw("HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS") remains active falsifies this section.

#aod-provenance[#mainappendix("main:app:cc-count-compression")\; #mainappendix("main:app:cc-compact-shorthand")\; #mainsection("main:subsec:fusion-closure")\; #mainequation("main:eq:fusion-closure")\; #mainequation("main:eq:fusion-branch-hinge-duration")\; #mainequation("main:eq:fusion-rung-residual")\; #mainequation("main:eq:fusion-rung-shedding-surplus")\; #mainsection("main:subsec:exoshedding-lift")\; #mainequation("main:eq:exoshedding-lift")\; #mainsection("main:subsec:link-closure-ladder").]
