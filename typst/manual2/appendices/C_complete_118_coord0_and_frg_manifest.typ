#import "../preamble.typ": *

= Complete 118-Element Native Coord-0 & FRG Manifest <manual2:app:manifest-118>

#aod-paragraph[Setup.]
#tabref("tab:manual2-full-118-manifest") compiles the unbroken native calculation spine across all 118 primary anchors ($Z = 1 dots.h 118$) directly from #raw("elements_1_118_primary_ledger.csv"), recording exact compact count-compression shorthand `a;b` (#mainappendix("main:app:cc-compact-shorthand")), unfolded support $Pi_(upright("tot"))$, single-hinge sum $R D^((0))_(upright("sum"))$, Coord-0 outer-seat declaration #raw("0|-::Z:A:0:L<s:0:s::L>"), independent-to-screened pull $T^0_(upright("val")) arrow.r T^(times)_(upright("val"))$, FRG screening ratio $sigma_(upright("FRG"))$, REOS compressibility $lambda_(kappa)$, closure residual $Delta_(upright("close"))^(upright("FRG"))$, and exoshedding surplus $X_(upright("shedding"))^(upright("FRG"))$ with zero external inputs.

#figure(
  kind: table, [
#manual2-csv-table(
  "/manual2/data/m1/elements_1_118_primary_ledger.csv",
  columns: (0.30fr, 0.48fr, 0.62fr, 0.80fr, 0.54fr, 0.60fr, 1.42fr, 0.84fr, 0.62fr, 0.48fr, 0.46fr, 0.44fr),
  align: (right, left, center, center, right, right, left, center, right, right, right, right),
  size: 5.7pt,
  inset: (x: 2.0pt, y: 1.70pt),
  headers: (
    [$Z$], [Nucl.], [`a;b`], [$(n_(33),n_(34),n_(12))$], [$Pi_(upright("tot"))$], [$R D^((0))_(upright("sum"))$], [Coord-0 seat declaration], [$T^0 arrow.r T^(times)$], [$sigma_(upright("FRG"))$], [$lambda_(kappa)$], [$Delta_(upright("cl"))$], [$X_(upright("sh"))$],
  ),
  cells: (
    "z",
    (kind: "raw", col: "nuclide_label"),
    (kind: "raw", col: "shorthand_compact"),
    (kind: "raw", col: "inventory_tuple"),
    "pi_total",
    "rd_unfolded_sum",
    (kind: "raw-wrap", col: "coord0_seat_decl"),
    (kind: "raw-wrap", col: "T_val_0_to_x"),
    (kind: "rat", col: "frg_screening"),
    (kind: "rat", col: "reos_lambda"),
    (kind: "minus", col: "delta_close_frg"),
    "x_shedding_frg",
  ),
)
  ],
  caption: [Complete 118-rung native compact shorthand, carrier support, Coord-0 declaration, FRG screening, REOS compressibility, and shedding manifest ($Z = 1 dots.h 118$, live from #raw("elements_1_118_primary_ledger.csv")).],
) <tab:manual2-full-118-manifest>

#aod-provenance[#mainappendix("main:app:cc-compact-shorthand")\; #mainsection("main:subsec:coord-zero-support-enclosure-grouping")\; #mainequation("main:eq:frg-identity")\; #mainequation("main:eq:awareness-reos-response")\; #secref("manual2:elements-ledger")\; #secref("manual2:frg-reactions")\; #secref("manual2:contact-fusion-ladder").]
