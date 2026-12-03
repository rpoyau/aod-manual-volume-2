// Pure-vector schematic figure: Computational Intelligence Execution Engine & Q_ext Firewall.
#import "/typst/lib/aod_plots.typ": *

#let fig-w = 15.0
#let fig-h = 8.0

#aod-canvas(fig-w, fig-h)[
  #show raw: set text(size: 6.1pt)
  #aod-box-tl(0.15, 0.15, 14.70, fig-h - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-w,
    [Computational Intelligence Pipeline: Dual Exact Oracles, Pure-Wave Dec, & $sans("Q")_(upright("ext"))$ Firewall],
    subtitle: [Zero IEEE-754 floats across Stage 2 Python, Stage 4 Rust (#raw("aod-matter1")), and Pure-Wave v3 #raw(".dec")],
    top-y: 0.24,
    pad-x: 0.35,
    title-size: 8.4pt,
    subtitle-size: 6.7pt,
    gap-cm: 0.11,
    rule: true,
  )

  // Stage 1: Native Topology & Roster
  #aod-box-tl(
    0.42, 1.72, 3.10, 4.50,
    [#text(size: 6.4pt)[
      *1. Native Carrier Spine* \
      • Primitives $(3":"3, 3":"4, 1":"2)$ \
      • $Pi = (30, 68, 4)$ \
      • $R D^((1)) = (61, 137, 9)$ \
      • 118 primary tuples $(Z, N, Z)$ \
      • Coord-0 $sans("C")_(2m)$ + Choice M1-Shell \
      • Zero external constants
    ]],
    stroke: 0.9pt + aod-pal.navy,
    fill: aod-pal.tint-blue,
    radius: 4pt,
    align-mode: left + horizon,
    inset: 5pt,
    leading: 0.38em,
  )

  // Stage 2: Dual Exact Oracles + Dec Compiler
  #aod-box-tl(
    4.02, 1.72, 3.35, 4.50,
    [#text(size: 6.4pt)[
      *2. Exact $bb(Z) slash bb(Q)$ Oracles* \
      • *S2 Python:* #raw("Fraction") + AST/token zero-float gate \
      • *S4 Rust:* #raw("aod-matter1") (#raw("forbid(unsafe_code)")) \
      • *Pure-Wave v3:* #raw("aodc") 6-hook #raw("audit-dec") ($00_8$ live walk) \
      • Reaction & RG8 checks
    ]],
    stroke: 0.9pt + aod-pal.teal,
    fill: aod-pal.tint-green,
    radius: 4pt,
    align-mode: left + horizon,
    inset: 5pt,
    leading: 0.38em,
  )

  // Stage 3: Frozen Live CSV & Typst Compilation
  #aod-box-tl(
    7.87, 1.72, 3.15, 4.50,
    [#text(size: 6.4pt)[
      *3. Live Typst Manifest* \
      • 12 frozen #raw("data/m1/*.csv") tables (SHA-256 locked) \
      • Zero hardcoded numbers in #raw(".typ") tables/plots \
      • Cryptographic #raw("main_registry.json") peer check
    ]],
    stroke: 0.9pt + aod-pal.blue,
    fill: white,
    radius: 4pt,
    align-mode: left + horizon,
    inset: 5pt,
    leading: 0.38em,
  )

  // One-way firewall divider
  #aod-text(11.30, 1.48, [#text(weight: "bold", size: 6.0pt)[ONE-WAY FIREWALL]], size: 6.0pt, box-w: 2.6, box-h: 0.24)
  #aod-line(11.30, 1.66, 11.30, 6.32, stroke: (paint: aod-pal.orange, thickness: 1.3pt, dash: "dashed"))

  // Stage 4: Quarantined Q_ext Sink
  #aod-box-tl(
    11.58, 1.72, 3.00, 4.50,
    [#text(size: 6.4pt)[
      *4. $sans("Q")_(upright("ext"))(nu; cal(T))$ Sink* \
      • #raw("quarantine Q_ext:") \
      • AME2020 (118/118) \
      • NUBASE2020 (118/118) \
      • BIPM #super[133]Cs & Hellwig #super[1]H \
      • 6-tuple precision cards \
      • Explicit #raw("HOLD_*") gates
    ]],
    stroke: 0.9pt + aod-pal.orange,
    fill: aod-pal.tint-orange,
    radius: 4pt,
    align-mode: left + horizon,
    inset: 5pt,
    leading: 0.38em,
  )

  // Forward arrows (strictly one-way across the firewall!)
  #aod-arrow(3.54, 3.97, 4.00, 3.97, stroke: 1.0pt + aod-pal.navy)
  #aod-arrow(7.39, 3.97, 7.85, 3.97, stroke: 1.0pt + aod-pal.teal)
  #aod-arrow(11.04, 3.97, 11.56, 3.97, stroke: 1.0pt + aod-pal.orange)

  #aod-box-tl(
    0.42, 6.50, 14.16, 0.98,
    [#text(size: 6.6pt, weight: "bold")[Quarantine invariant: External masses, half-lives, spectroscopic tags, and clock frequencies enter strictly right of the dashed $sans("Q")_(upright("ext"))$ gate and can never flow backward into carrier admission, shell seating, or FRG residuals.]],
    stroke: 0.85pt + aod-pal.navy,
    fill: aod-pal.tint-gray,
    radius: 3pt,
    inset: 4pt,
  )
]
