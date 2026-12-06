#import "../preamble.typ": *

= Prediction, Fixture, and Hold-Gate Registry <manual2:registry>

#aod-noteblock("Scope")[This registry summarizes all active exact fixtures (#raw("D0")), coupled recurrence & covariance gates, quarantined external comparisons (#raw("O0 / Q_ext")), and explicit hold / unbound-map gates (#raw("HOLD")) in Manual Volume II, binding each record to its required #box[A$Omega$D] calculation and #raw("manual2-engine")-verified repository artifact.]

#figure(
  kind: table, [
#manual2-csv-table(
  "/manual2/data/m1/fixture_registry_live.csv",
  columns: (1.02fr, 0.62fr, 1.48fr, 2.05fr, 1.65fr),
  align: (left, center, left, left, left),
  size: 6.8pt,
  inset: (x: 2.0pt, y: 2.3pt),
  headers: (
    [Record ID], [Class], [Active scope], [Required #box[A$Omega$D] calculation / gate], [Verified artifact],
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
  caption: [Manual Volume II fixture, external comparison, and hold-gate registry verified by the self-hosted pure-#raw("num") #raw("manual2-engine") (live from #raw("fixture_registry_live.csv")).],
) <tab:manual2-fixture-registry>

== Reconciled $Z = 1 dots.h 118$ and Multi-Cohort Non-Additive Coverage Summary <manual2:cohort-reconciliation>

#aod-paragraph[Setup & Coverage Accounting.]
Each declared case across Manual Volume II is keyed by $(Z, A, E, upright("state"), upright("preparation"), upright("observable"), upright("window"), upright("version"))$ with subordinate replicates held strictly beneath the case key (`manual2/data/m1/applications/declared_cases_register.csv` and `elements_1_118_coverage_register.csv`). Cross-referencing the two shared `H-1` 1-round bare/neutral keys between `reference_bare_neutral_236` and `light_coupled_pilots` yields $407 - 2 = 405$ unique case keys across $118 slash 118$ elements and $133$ distinct $(Z, A)$ nuclide configurations (#tabref("tab:manual2-cohort-reconciliation")), preserving `stbl` source tokens ($77$ primary, $6$ companion), `Fl-298` `ABSENT` denominator retention, and exact stoichiometric reaction balances ($8$ carrier reactions, $5$ heavy $alpha$-chains) distinct from witnessed native nuclear transitions ($0$).

#figure(
  kind: table, [
#manual2-csv-table(
  "/manual2/data/m1/applications/cohort_summary.csv",
  columns: (1.20fr, 1.34fr, 0.38fr, 0.56fr, 0.58fr, 0.58fr, 0.52fr, 0.52fr, 0.58fr, 1.56fr),
  align: (left, left, right, right, right, right, right, right, right, left),
  size: 6.0pt,
  inset: (x: 1.5pt, y: 1.9pt),
  headers: (
    [Cohort ID], [Declared universe], [$Z$], [Prep.], [Exec.], [Repr.], [Adm.], [Match], [Rev.], [Overlap & missingness note],
  ),
  cells: (
    (kind: "raw-wrap", col: "cohort_id"),
    (kind: "wrap", col: "scope_description"),
    "distinct_z",
    (kind: "raw", col: "prepared"),
    (kind: "raw", col: "executed"),
    (kind: "raw", col: "reproducible"),
    (kind: "raw", col: "physically_admitted"),
    (kind: "raw", col: "state_matched_comparison"),
    (kind: "raw", col: "reviewed"),
    (kind: "wrap", col: "overlap_and_missingness_note"),
  ),
)
  ],
  caption: [Non-additive stage numerators and declared denominators across all seven Manual Volume II cohorts and their deduplicated 405-key union (live from #raw("cohort_summary.csv"); verified by #raw("scripts/reconcile_elements_1_118.py") and #raw("manual2-engine")).],
) <tab:manual2-cohort-reconciliation>

#aod-provenance[#secref("manual2:scope")\; #secref("manual2:structural-spine")\; #secref("manual2:shell-architecture")\; #secref("manual2:elements-ledger")\; #secref("manual2:frg-reactions")\; #secref("manual2:ci-engine")\; #secref("manual2:state-coupled-pilots")\; #secref("manual2:hydrogen-applications")\; #secref("manual2:heavy-metal-frg")\; #secref("manual2:contact-fusion-ladder").]
