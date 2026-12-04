// Pure-vector live-CSV figure: 118-element (Z, N) chiral parity & FRG closure residual atlas.
#import "/typst/lib/aod_plots.typ": *

#let fig-w = 15.0
#let fig-h = 10.2

#let elem-rows = csv("/manual2/data/m1/elements_1_118_primary_ledger.csv", row-type: dictionary)

#let even-rows = elem-rows.filter(r => calc.rem(int(r.n_34), 2) == 0)
#let odd-rows = elem-rows.filter(r => calc.rem(int(r.n_34), 2) == 1)
#let shed-rows = elem-rows.filter(r => int(r.x_shedding_frg) > 0)

#let even-xs = even-rows.map(r => float(r.z))
#let even-ns = even-rows.map(r => float(r.n_34))
#let odd-xs = odd-rows.map(r => float(r.z))
#let odd-ns = odd-rows.map(r => float(r.n_34))

#let all-zs = elem-rows.map(r => float(r.z))
#let dclose-ys = elem-rows.map(r => float(r.delta_close_frg))
#let shed-xs = shed-rows.map(r => float(r.z))
#let shed-ys = shed-rows.map(r => float(r.delta_close_frg))

#aod-canvas(fig-w, fig-h)[
  #aod-box-tl(0.15, 0.15, 14.70, fig-h - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-w,
    [118-Element Primary Anchor Map: $3":"4$ Parity Valley & Multi-Shell FRG Closure Margin],
    subtitle: [Live #raw("elements_1_118_primary_ledger.csv"): $92$ even-$n_(34)$ vs $26$ odd-$n_(34)$ anchors and $7$ Coord-0 ceiling spikes],
    top-y: 0.24,
    pad-x: 0.35,
    title-size: 8.7pt,
    subtitle-size: 6.1pt,
    gap-cm: 0.14,
    rule: true,
  )

  // Panel A: Neutron carrier count n_34 vs Proton carrier count n_33 = Z across Z = 1..118
  #aod-box-tl(0.38, 1.46, 7.06, 7.34, [], stroke: 0.85pt + aod-pal.navy, fill: white, radius: 4pt)
  #aod-xy-plot(
    x0: 0.44,
    y0: 1.58,
    w: 6.92,
    h: 7.10,
    pad: (left: 1.02, right: 0.30, top: 0.72, bottom: 1.18),
    title: [(a) Inventory $(n_(33), n_(34))$ & $n_(34)$ parity],
    title-size: 6.8pt,
    xlabel: [Proton carrier count $Z = n_(33)$ ($1 dots.h 118$)],
    ylabel: [Neutron carrier count $N = n_(34)$],
    xlim: (0.0, 122.0),
    ylim: (0.0, 188.0),
    xticks: (1.0, 26.0, 50.0, 70.0, 82.0, 104.0, 118.0),
    x-tick-dy: 0.30,
    xlabel-dy: 0.86,
    yticks: (0.0, 30.0, 70.0, 104.0, 126.0, 176.0),
    x-tick-size: 6.2pt,
    y-tick-size: 6.4pt,
    ylabel-dx: 0.78,
    grid-y: true,
    layers: (
      (type: "line", xs: (0.0, 120.0), ys: (0.0, 120.0), stroke: (paint: aod-pal.slate, thickness: 0.65pt, dash: "dashed")),
      (type: "line", xs: even-xs, ys: even-ns, stroke: none, marker: "circle", marker-color: aod-pal.navy, marker-r: 2.0),
      (type: "line", xs: odd-xs, ys: odd-ns, stroke: none, marker: "circle", marker-color: aod-pal.orange, marker-r: 2.2),
    ),
    legend: (
      pos: "top-left",
      col-w: 2.95,
      size: 6.1pt,
      items: (
        (kind: "patch", color: aod-pal.navy, label: [Even $n_(34)$ ($92$ paired)]),
        (kind: "patch", color: aod-pal.orange, label: [Odd $n_(34)$ ($26$ active)]),
        (kind: "line", color: aod-pal.slate, dash: "dashed", label: [$N = Z$ symmetric line]),
      ),
    ),
  )

  // Panel B: Multi-shell FRG closure residual Delta_close^FRG across Z = 1..118
  #aod-box-tl(7.60, 1.46, 7.02, 7.34, [], stroke: 0.85pt + aod-pal.purple, fill: white, radius: 4pt)
  #aod-xy-plot(
    x0: 7.66,
    y0: 1.58,
    w: 6.88,
    h: 7.10,
    pad: (left: 1.06, right: 0.30, top: 0.72, bottom: 1.18),
    title: [(b) FRG closure residual $Delta_(upright("close"))^(upright("FRG"))$ ($Z = 1..118$)],
    title-size: 6.8pt,
    xlabel: [Atomic number $Z$ ($Gamma_m$ ceilings marked)],
    ylabel: [$Delta_(upright("close"))^(upright("FRG"))$ (trits)],
    xlim: (0.0, 122.0),
    ylim: (-340.0, 440.0),
    xticks: (14.0, 36.0, 50.0, 66.0, 84.0, 104.0, 118.0),
    x-tick-dy: 0.30,
    xlabel-dy: 0.86,
    yticks: (-300.0, -150.0, 0.0, 150.0, 342.0),
    x-tick-size: 6.2pt,
    y-tick-size: 6.3pt,
    ylabel-dx: 0.82,
    grid-y: true,
    layers: (
      (type: "hline", y: 0.0, stroke: 0.75pt + black),
      (type: "line", xs: all-zs, ys: dclose-ys, stroke: 0.75pt + aod-pal.teal),
      (type: "line", xs: shed-xs, ys: shed-ys, stroke: none, marker: "circle", marker-color: aod-pal.orange, marker-r: 2.4),
    ),
    legend: (
      pos: "bottom-left",
      col-w: 2.95,
      size: 6.0pt,
      items: (
        (kind: "line", color: aod-pal.teal, label: [$Delta_(upright("close"))^(upright("FRG")) lt.eq 0$: retained]),
        (kind: "patch", color: aod-pal.orange, label: [$X_(upright("shed")) > 0$: $Gamma_m$ ceiling]),
      ),
    ),
  )

  #aod-box-tl(
    0.38, 8.98, 14.24, 0.92,
    [#text(size: 6.6pt, weight: "bold")[Closure audit: Negative $Delta_(upright("close"))^(upright("FRG")) < 0$ is retained strictly as open cooperative binding margin ($X_(upright("shedding")) = 0$)\; positive surplus occurs at filled Coord-0 ring ceilings ($Z = 14, 24, 36, 50, 66, 84, 104$, e.g. Po-210 $+342$, Rf-267 $+390$).]],
    stroke: 0.85pt + aod-pal.navy,
    fill: aod-pal.tint-gray,
    radius: 3pt,
    inset: 4pt,
  )
]
