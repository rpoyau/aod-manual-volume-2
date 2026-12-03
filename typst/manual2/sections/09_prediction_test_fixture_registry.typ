#import "../preamble.typ": *

= Prediction, Fixture, and Hold-Gate Registry <manual2:registry>

#aod-noteblock("Scope")[This registry summarizes all active exact fixtures (#raw("D0")), quarantined external comparisons (#raw("O0 / Q_ext")), and explicit hold gates (#raw("HOLD")) in Manual Volume II, binding each record to its required A$Omega$D calculation and verified repository artifact.]

#figure(
  kind: table, [
#manual2-csv-table(
  "/manual2/data/m1/fixture_registry_live.csv",
  columns: (1.02fr, 0.62fr, 1.48fr, 2.05fr, 1.65fr),
  align: (left, center, left, left, left),
  size: 7.0pt,
  inset: (x: 2.0pt, y: 2.4pt),
  headers: (
    [Record ID], [Class], [Active scope], [Required A$Omega$D calculation / gate], [Verified artifact],
  ),
  cells: (
    (kind: "raw", col: "record_id"),
    (kind: "raw", col: "support_class"),
    (kind: "wrap", col: "active_scope"),
    (kind: "wrap", col: "required_calculation"),
    (kind: "raw-wrap", col: "artifact"),
  ),
)
  ],
  caption: [Manual Volume II fixture, external comparison, and hold-gate registry (live from #raw("fixture_registry_live.csv")).],
) <tab:manual2-fixture-registry>

#aod-provenance[#secref("manual2:scope")\; #secref("manual2:structural-spine")\; #secref("manual2:shell-architecture")\; #secref("manual2:elements-ledger")\; #secref("manual2:frg-reactions")\; #secref("manual2:ci-engine").]
