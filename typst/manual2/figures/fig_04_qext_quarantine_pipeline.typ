// Pure-vector schematic figure: Self-Hosted Pure-`num` `dec` Engine & Q_ext Firewall.
#import "/typst/lib/aod_plots.typ": *

#let fig-w = 15.0
#let fig-h = 8.1

#aod-canvas(fig-w, fig-h)[
  #show raw: set text(size: 6.0pt)
  #aod-box-tl(0.15, 0.15, 14.70, fig-h - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-w,
    [Self-Hosted Pure-#raw("num") #raw("dec") Pipeline: Fixed-Point Bootstrap, #raw("manual2-engine"), & $sans("Q")_(upright("ext"))$ Firewall],
    subtitle: [Zero IEEE-754 floats, zero local #raw("dec/") copy, zero Rust crates, & zero Python in #raw("manual2/engine/") (`stage2 == stage3` ELF64)],
    top-y: 0.24,
    pad-x: 0.35,
    title-size: 8.2pt,
    subtitle-size: 6.3pt,
    gap-cm: 0.11,
    rule: true,
  )

  // Stage 1: Cold-Start Seed & Fixed-Point Bootstrap
  #aod-box-tl(
    0.42, 1.72, 3.10, 4.55,
    [#text(size: 6.3pt)[
      *1. Upstream #raw("aod/dec")* \
      • #raw("$AOD_ROOT/dec/bootstrap.sh") \
      • #raw("BOOTSTRAP_SEED.json") \
      • `stage1 -> stage2 -> stage3` \
      • `SHA256(s2) == SHA256(s3)` \
      • `dec build -I $AOD_ROOT` \
      • #raw("dec_fmt") & #raw("dec_audit")
    ]],
    stroke: 0.9pt + aod-pal.navy,
    fill: aod-pal.tint-blue,
    radius: 4pt,
    align-mode: left + horizon,
    inset: 5pt,
    leading: 0.38em,
  )

  // Stage 2: Pure-num manual2-engine
  #aod-box-tl(
    4.02, 1.72, 3.35, 4.55,
    [#text(size: 6.3pt)[
      *2. Pure-#raw("num") #raw("manual2-engine")* \
      • #raw("roster_1_118.dec") (#raw("pure_math")) \
      • #raw("calculus.dec") (#raw("pure_math")) \
      • #raw("manual2/dec/01..08_*.dec") \
      • #raw("manual2/dec/nc01..nc07_*.dec") \
      • `run1.json == run2.json`
    ]],
    stroke: 0.9pt + aod-pal.teal,
    fill: aod-pal.tint-green,
    radius: 4pt,
    align-mode: left + horizon,
    inset: 5pt,
    leading: 0.38em,
  )

  // Stage 3: Live Typst & Zero-Raster PDF Audit
  #aod-box-tl(
    7.87, 1.72, 3.15, 4.55,
    [#text(size: 6.3pt)[
      *3. Live Typst & PDF Gate* \
      • SHA-256 locked #raw("data/m1/*.csv") & #raw("heavy_metals/*.json") \
      • #raw("main_registry.json") peer lock \
      • #raw("dec_audit_pdf"): `0` raster images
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
  #aod-line(11.30, 1.66, 11.30, 6.36, stroke: (paint: aod-pal.orange, thickness: 1.3pt, dash: "dashed"))

  // Stage 4: Quarantined Q_ext Sink
  #aod-box-tl(
    11.58, 1.72, 3.00, 4.55,
    [#text(size: 6.3pt)[
      *4. $sans("Q")_(upright("ext"))(nu; cal(T))$ Sink* \
      • #raw("qext_quarantine.dec") \
      • AME2020 + 12-nucl. $Sigma$ \
      • NUBASE2020 (118/118) \
      • BIPM #super[133]Cs & H/D/T \
      • Yb / Pb / Po-210 (`null` res.) \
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
  #aod-arrow(3.54, 4.00, 4.00, 4.00, stroke: 1.0pt + aod-pal.navy)
  #aod-arrow(7.39, 4.00, 7.85, 4.00, stroke: 1.0pt + aod-pal.teal)
  #aod-arrow(11.04, 4.00, 11.56, 4.00, stroke: 1.0pt + aod-pal.orange)

  #aod-box-tl(
    0.42, 6.55, 14.16, 1.00,
    [#text(size: 6.5pt, weight: "bold")[Quarantine & terminology invariant: *D.E.C.* names the 9-column manual edge ledger, whereas #raw("dec") is the sole-primitive #raw("num") compiler/engine\; external masses, covariances, half-lives, and optical shifts enter strictly right of the dashed $sans("Q")_(upright("ext"))$ firewall.]],
    stroke: 0.85pt + aod-pal.navy,
    fill: aod-pal.tint-gray,
    radius: 3pt,
    inset: 4pt,
  )
]
