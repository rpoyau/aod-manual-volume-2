#import "../preamble.typ": *

= Quarantined External Comparison ($Qext$) <manual2:app:qext>

== Target Precision Policy and Benchmark Comparison Cards <manual2:app:qext-policy>

#aod-paragraph[Setup & Numeric Policy.]
External atomic masses, nuclear binding energies, half-lives, and hyperfine frequencies enter strictly inside the one-way reporting sink (#mainsection("main:subsec:external-comparison-quarantine")):

$ Qext (nu_(Z, AO) ; cal(T)_Z), wide (x_(upright("disp")), u_x, op("unit")(x), op("src")(x), op("round")(x), op("scope")(x)), $ <eq:manual2-qext-six-tuple>

after all native carrier, parity, Coord-0, and FRG manifests freeze. Printed source strings are retained verbatim without IEEE-754 float round-tripping; #raw("#") marks #raw("AME2020")/#raw("NUBASE2020") systematics estimates, #raw("stbl") marks observational stability, primary optical-shift transcriptions with unbound output projection $lambda_(cal(Y))$ (#mainequation("main:eq:frg-value-map")) remain quarantined without empirical residuals, and unmeasured spherical targets remain explicitly held (#tabref("tab:manual2-qext-precision"), #tabref("tab:manual2-qext-companions")).

#[
#show figure.where(kind: table): set block(breakable: false)

#figure(
  kind: table, [
#manual2-csv-table(
  "/manual2/data/qext/qext_precision_records.csv",
  columns: (0.95fr, 0.92fr, 1.15fr, 0.78fr, 0.36fr, 1.38fr, 0.92fr, 1.05fr),
  align: (left, left, right, right, center, left, left, left),
  size: 6.3pt,
  inset: (x: 2.6pt, y: 2.1pt),
  headers: (
    [Record ID], [Quantity], [$x_(upright("disp"))$], [$u_x$], [Unit], [Source locator], [Rounding], [Scope],
  ),
  cells: (
    (kind: "raw-wrap", col: "record_id"),
    (kind: "wrap", col: "nuclide_or_pair"),
    (kind: "raw-wrap", col: "x_disp"),
    (kind: "raw-wrap", col: "u_x"),
    (kind: "raw", col: "unit"),
    (kind: "wrap", col: "src_locator"),
    (kind: "wrap", col: "round_rule"),
    (kind: "raw-wrap", col: "scope"),
  ),
)
  ],
  caption: [Quarantined 6-tuple precision benchmark records across BIPM $""^(133) upright("Cs")$, Hellwig $""^1 upright("H")$, Wineland–Ramsey $""^2 upright("H")$, #raw("AME2020") $""^(56) upright("Fe")$/$""^(62) upright("Ni")$/$""^(208) upright("Pb")$, #raw("NUBASE2020") $""^(210,209) upright("Po")$/$""^(294) upright("Og")$, Banerjee $""^(176) upright("Yb") - ""^(174) upright("Yb")$ ($398.8 thin upright("nm")$ shift, $lambda_(cal(Y))$ unbound), and predicted unmeasured $""^(298) upright("Fl")$ (live from #raw("qext_precision_records.csv")).],
) <tab:manual2-qext-precision>

#figure(
  kind: table, [
#manual2-csv-table(
  "/manual2/data/qext/qext_companion_targets.csv",
  columns: (0.64fr, 0.88fr, 0.96fr, 0.92fr, 0.86fr, 0.68fr, 1.25fr, 1.35fr),
  align: (left, center, right, right, right, center, left, left),
  size: 6.4pt,
  inset: (x: 2.6pt, y: 2.1pt),
  headers: (
    [Isotope], [Tuple], [Mass exc. (keV)], [$B slash A$ (keV)], [$T_(1 slash 2)$], [$J^(pi)$], [Source lines], [$Qext$ gate],
  ),
  cells: (
    (kind: "raw", col: "isotope_id"),
    (kind: "raw", col: "inventory_tuple"),
    (kind: "raw", col: "ame_mass_excess_kev"),
    (kind: "raw", col: "ame_binding_per_a_kev"),
    (kind: "raw", col: "nubase_half_life"),
    (kind: "raw", col: "nubase_jpi"),
    (kind: "raw-wrap", col: "source_locator"),
    (kind: "raw-wrap", col: "qext_gate"),
  ),
)
  ],
  caption: [Quarantined #raw("AME2020") and #raw("NUBASE2020") lookup summary for the 10 companion and target nuclides, confirming #raw("Fl-298") is absent from $A lt.eq 295$ evaluations (live from #raw("qext_companion_targets.csv")).],
) <tab:manual2-qext-companions>
]


== Complete 118-Element Quarantined #raw("AME2020") & #raw("NUBASE2020") Join <manual2:app:qext-118>

#figure(
  kind: table, [
#manual2-csv-table(
  "/manual2/data/qext/qext_isotope_anchors_1_118.csv",
  columns: (0.34fr, 0.56fr, 0.86fr, 0.88fr, 0.68fr, 1.16fr, 0.82fr, 0.62fr, 0.82fr, 0.82fr),
  align: (right, left, center, right, right, right, right, center, left, left),
  size: 6.0pt,
  inset: (x: 1.5pt, y: 1.8pt),
  headers: (
    [$Z$], [Nucl.], [Tuple], [$B slash A$ (keV)], [$u(B slash A)$], [Atomic mass ($mu$u)], [$T_(1 slash 2)$], [$J^(pi)$], [AME line], [NUBASE line],
  ),
  cells: (
    "z",
    (kind: "raw", col: "nuclide"),
    (kind: "raw", col: "inventory_tuple"),
    (kind: "raw", col: "ame_binding_per_a_kev"),
    (kind: "raw", col: "ame_binding_unc_kev"),
    (kind: "raw", col: "ame_atomic_mass_micro_u"),
    (kind: "raw", col: "nubase_half_life"),
    (kind: "raw", col: "nubase_jpi"),
    (kind: "raw", col: "ame_locator"),
    (kind: "raw", col: "nubase_locator"),
  ),
)
  ],
  caption: [Post-freeze #raw("AME2020") and #raw("NUBASE2020") external join across all 118 primary nuclide anchors ($118 slash 118$ matched with exact line locators; #raw("#") denotes source systematics; live from #raw("qext_isotope_anchors_1_118.csv")).],
) <tab:manual2-qext-118>

#aod-provenance[#mainsection("main:subsec:external-comparison-quarantine")\; #mainequation("main:eq:frg-value-map")\; #secref("manual2:scope")\; #secref("manual2:ci-engine")\; #secref("manual2:heavy-covariance-and-qext").]

#aod-literature-note[SI $""^(133) upright("Cs")$ defining constant: BIPM #aod-cite("bipm-second")\; NIST-F2 fountain budget: Heavner et al. #aod-cite("heavner-nist-f2-2014"). Hydrogen, deuterium, and tritium hyperfine measurements and compilations: Hellwig et al. #aod-cite("hellwig1970")\; Wineland and Ramsey #aod-cite("wineland1972")\; Mathur et al. #aod-cite("mathur1967")\; Kramida #aod-cite("kramida2010"). Ytterbium $398.8 thin upright("nm")$ isotope shifts: Banerjee et al. #aod-cite("banerjee2003yb"). Atomic masses, nuclear binding energies, and ground-state half-lives: Huang et al. #aod-cite("iupac-ame-i")\; Wang et al. #aod-cite("isotopes-ame2020")\; Kondev et al. #aod-cite("isotopes-nubase2020")\; NNDC ENSDF #aod-cite("isotopes-ensdf"). Atomic spectral configurations: Kramida et al. #aod-cite("nist-asd"). Superheavy synthesis: Gates et al. #aod-cite("gates-lv-2024").]
