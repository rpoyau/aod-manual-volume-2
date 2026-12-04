// Pure-vector live-CSV figure: Matter I primitives (3:3, 3:4, 1:2) & chiral parity split.
#import "/typst/lib/aod_plots.typ": *

#let fig-w = 15.0
#let fig-h = 9.8

#let prim-rows = csv("/manual2/data/m1/primitives_support_table.csv", row-type: dictionary)
#let p-12 = prim-rows.at(0)
#let p-33 = prim-rows.at(3)
#let p-34 = prim-rows.at(4)

#let xs = (1.0, 2.0, 3.0)
#let pi-ys = (
  float(p-12.pi_support),
  float(p-33.pi_support),
  float(p-34.pi_support),
)
#let rd-ys = (
  float(p-12.rd_single_hinge),
  float(p-33.rd_single_hinge),
  float(p-34.rd_single_hinge),
)

#aod-canvas(fig-w, fig-h)[
  #aod-box-tl(0.15, 0.15, 14.70, fig-h - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-w,
    [Discrete Curling-Curl Carrier Spine & Chiral Parity Beat Split],
    subtitle: [Live CSV primitives: $1":"2$ Dimonon ($R D = #p-12.rd_single_hinge$), $3":"3$ Tritrion ($R D = #p-33.rd_single_hinge$), & $3":"4$ Tetratrion ($R D = #p-34.rd_single_hinge$)],
    top-y: 0.24,
    pad-x: 0.35,
    title-size: 8.8pt,
    subtitle-size: 6.9pt,
    gap-cm: 0.12,
    rule: true,
  )

  // Panel A: Exact support Pi and single-hinge RD^(1) = 2 Pi + 1
  #aod-box-tl(0.38, 1.42, 6.96, 7.12, [], stroke: 0.85pt + aod-pal.navy, fill: white, radius: 4pt)
  #aod-xy-plot(
    x0: 0.46,
    y0: 1.54,
    w: 6.80,
    h: 6.88,
    pad: (left: 1.02, right: 0.32, top: 0.72, bottom: 1.24),
    title: [(a) Support $Pi(p":"q) = q^p + q$ & $R D^((1)) = 2 Pi + 1$],
    title-size: 6.9pt,
    xlabel: [Carrier primitive in $cal(B)_(upright("curl")) = (3":"3, 3":"4, 1":"2)$],
    ylabel: [Exact integer count],
    xlim: (0.40, 3.60),
    ylim: (0.0, 155.0),
    xticks: (
      (1.0, [$1":"2$ \ Dimonon]),
      (2.0, [$3":"3$ \ Tritrion]),
      (3.0, [$3":"4$ \ Tetratrion]),
    ),
    x-tick-dy: 0.38,
    xlabel-dy: 0.96,
    yticks: (0.0, 30.0, 61.0, 100.0, 137.0),
    x-tick-size: 6.2pt,
    y-tick-size: 6.5pt,
    ylabel-dx: 0.78,
    grid-y: true,
    layers: (
      (
        type: "grouped-bars",
        xs: xs,
        group-w: 0.68,
        base: 0.0,
        series: (
          (ys: pi-ys, fill: aod-pal.teal, stroke: 0.45pt + aod-pal.axis),
          (ys: rd-ys, fill: aod-pal.navy, stroke: 0.45pt + aod-pal.axis),
        ),
      ),
    ),
    legend: (
      pos: "top-left",
      col-w: 2.85,
      size: 6.3pt,
      items: (
        (kind: "patch", color: aod-pal.teal, label: [Branch support $Pi(p":"q)$]),
        (kind: "patch", color: aod-pal.navy, label: [Reflection duration $R D^((1))$]),
      ),
    ),
  )

  // Panel B: Hinge seating & Odd/Even n_34 Chiral Parity Architecture
  #aod-box-tl(7.52, 1.42, 7.10, 7.12, [], stroke: 0.85pt + aod-pal.purple, fill: aod-pal.tint-blue, radius: 4pt)
  #aod-text(11.07, 1.70, [*(b) Hinge seating & $n_(34) = 2 p_(34) + u_(34)$ beat law*], size: 7.2pt, box-w: 6.80, box-h: 0.34)

  #aod-box-tl(
    7.70, 1.98, 6.74, 2.06,
    [#text(size: 6.3pt)[
      *Typed carrier hinge seats (Main §3.5 & App. B):* \
      • *$3":"3$ Proton carrier:* $Pi = #p-33.pi_support$, $R D = #p-33.rd_single_hinge$, free-seat #box[$H_(mu)^([1]) = 1$] \
      • *$3":"4$ Neutron carrier:* $Pi = #p-34.pi_support$, $R D = #p-34.rd_single_hinge$, seated cycle #box[$H_(mu)^(upright("cyc")) = 1$] \
      • *$1":"2$ Boundary carrier:* $Pi = #p-12.pi_support$, $R D = #p-12.rd_single_hinge$, free-seat #box[$H_(mu)^([2]) = 1$]
    ]],
    stroke: 0.75pt + aod-pal.blue,
    fill: white,
    align-mode: left + horizon,
    inset: 4.5pt,
    leading: 0.36em,
  )

  #aod-box-tl(
    7.70, 4.18, 6.74, 2.08,
    [#text(size: 6.3pt)[
      *Even $n_(34)$ ($u_(34) = 0$, $92 slash 118$ primary anchors):* \
      • Opposite-handed $(+1, -1)$ $3":"4$ pairs cancel propagating chiral current ($J^(upright("prop"))_(34,upright("pair")) = 0$) while retaining standing pressure $P^(D,upright("stand"))_(34) > 0$. \
      • Unpaired $3":"4$ contrast $= 0 slash 1$ (e.g. #box[$""^4$He], #box[$""^(56)$Fe], #box[$""^(174)$Yb], #box[$""^(208)$Pb], #box[$""^(294)$Og]).
    ]],
    stroke: 0.75pt + aod-pal.teal,
    fill: aod-pal.tint-green,
    align-mode: left + horizon,
    inset: 4.5pt,
    leading: 0.36em,
  )

  #aod-box-tl(
    7.70, 6.40, 6.74, 1.96,
    [#text(size: 6.3pt)[
      *Odd $n_(34)$ ($u_(34) = 1$, $26 slash 118$ primary anchors):* \
      • Unpaired $3":"4$ branch exports active beat contrast $sigma_(upright("FRG")) dot (137 slash 128 - 137 slash 146) = sigma_(upright("FRG")) dot 1233 slash 9344$ into shell (#box[$""^9$Be], #box[$""^(98)$Tc], #box[$""^(195)$Pt], #box[$""^(289)$Fl]).
    ]],
    stroke: 0.75pt + aod-pal.orange,
    fill: white,
    align-mode: left + horizon,
    inset: 4.5pt,
    leading: 0.36em,
  )

  #aod-box-tl(
    0.38, 8.72, 14.24, 0.82,
    [#text(size: 6.7pt, weight: "bold")[Spine invariant: Every neutral ground anchor $(Z, N, Z)$ separates core $(3":"3, 3":"4)$ from boundary $(1":"2)$ with full 3-channel parity $(u_(33), u_(34), u_(12)) = (Z, N, Z) mod 2$.]],
    stroke: 0.85pt + aod-pal.navy,
    fill: aod-pal.tint-gray,
    radius: 3pt,
    inset: 4pt,
  )
]
