// Pure-vector live-CSV figure: Single-center contact-fusion ladder (F01..F15) & Gamma_m exoshedding lifts.
#import "/typst/lib/aod_plots.typ": *

#let rows = csv("/manual2/data/m1/contact_fusion_ladder.csv", row-type: dictionary)

#let xs = range(1, rows.len() + 1).map(float)
#let rd-ys = rows.map(r => float(r.RD_fuse))
#let s-ys = rows.map(r => float(r.S_residual))

#let lift-pts = rows.enumerate().filter(((_, r)) => r.exoshedding_lift != "none")
#let lift-xs = lift-pts.map(((i, _)) => float(i + 1))
#let lift-rds = lift-pts.map(((_, r)) => float(r.RD_fuse))
#let lift-labels = lift-pts.map(((_, r)) => r.product_short + " (" + r.exoshedding_lift + ")")

#let def-pts = rows.enumerate().filter(((_, r)) => int(r.S_residual) < 0)
#let surp-pts = rows.enumerate().filter(((_, r)) => int(r.S_residual) > 0)

#let s-fills = rows.map(r => {
  if int(r.S_residual) < 0 { aod-pal.crimson }
  else if r.exoshedding_lift != "none" { aod-pal.orange }
  else { aod-pal.teal }
})

#let rd-max = calc.max(..rd-ys)
#let s-min = calc.min(..s-ys)
#let s-max = calc.max(..s-ys)

#let x-ticks = (
  (1.0, [1;1]),
  (3.0, [2;2]),
  (4.0, [4;4]),
  (5.0, [4;5]),
  (7.0, [8;8]),
  (11.0, [16;16]),
  (12.0, [20;20]),
  (14.0, [26;30]),
  (15.0, [28;32]),
)

#let fig-w = 15.0
#let fig-h = 10.5

#aod-canvas(fig-w, fig-h)[
  #show raw: set text(size: 5.8pt)
  #aod-box-tl(0.15, 0.15, 14.70, fig-h - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-w,
    [Single-Center Contact-Fusion Ladder (`F01..F15`) & Coord-0 $Gamma_m$ Exoshedding Lifts],
    subtitle: [Live from #raw("contact_fusion_ladder.csv"): #rows.len() rungs ($n_F = 1$), #lift-pts.len() $op("Lift")_(B_r arrow.r B_(r+1))$ steps, #surp-pts.len() surplus / #def-pts.len() deficit rungs],
    top-y: 0.24,
    pad-x: 0.35,
    title-size: 8.5pt,
    subtitle-size: 6.5pt,
    gap-cm: 0.12,
    rule: true,
  )

  // Panel A: Compressed fusion duration RD_fuse = Pi(F_hat) + 1 + Pi(G_hat) & exoshedding lifts
  #aod-box-tl(0.38, 1.44, 7.06, 7.50, [], stroke: 0.85pt + aod-pal.navy, fill: white, radius: 4pt)
  #aod-xy-plot(
    x0: 0.44,
    y0: 1.56,
    w: 6.92,
    h: 7.26,
    pad: (left: 1.04, right: 0.26, top: 0.72, bottom: 1.38),
    title: [(a) Binary duration $R D_(upright("fuse")) = Pi(hat(F)) + 1 + Pi(hat(G))$],
    title-size: 6.6pt,
    xlabel: [Product shorthand `a;b` across rungs `F01..F15`],
    ylabel: [$R D_(upright("fuse"))$ (ticks)],
    xlim: (0.3, float(rows.len()) + 0.7),
    ylim: (0.0, rd-max + 95.0),
    xticks: x-ticks,
    x-tick-angle: -38deg,
    x-tick-dy: 0.40,
    xlabel-dy: 1.04,
    yticks: (0.0, 150.0, 300.0, 450.0, 600.0, 750.0),
    x-tick-size: 5.5pt,
    y-tick-size: 6.1pt,
    ylabel-dx: 0.80,
    grid-y: true,
    layers: (
      (
        type: "line",
        xs: xs,
        ys: rd-ys,
        stroke: 1.1pt + aod-pal.navy,
        marker: "circle",
        marker-color: aod-pal.navy,
        marker-r: 2.1,
      ),
      (
        type: "line",
        xs: lift-xs,
        ys: lift-rds,
        stroke: none,
        marker: "circle",
        marker-color: aod-pal.orange,
        marker-r: 3.1,
      ),
    ),
    legend: (
      pos: "top-left",
      col-w: 3.15,
      size: 5.8pt,
      items: (
        (kind: "line", color: aod-pal.navy, label: [$R D_(upright("fuse"))$ trajectory (#rows.len() rungs)]),
        (kind: "patch", color: aod-pal.orange, label: [$Gamma_m$ exoshedding lift (#lift-pts.len())]),
      ),
    ),
  )

  // Panel B: Rung closure residual S_{n+1} = P^D_{n+1} - C_{close,n+1}
  #aod-box-tl(7.60, 1.44, 7.02, 7.50, [], stroke: 0.85pt + aod-pal.teal, fill: white, radius: 4pt)
  #aod-xy-plot(
    x0: 7.66,
    y0: 1.56,
    w: 6.88,
    h: 7.26,
    pad: (left: 1.00, right: 0.26, top: 0.72, bottom: 1.38),
    title: [(b) Rung closure residual $S_(n+1) = P^D_(n+1) - C_(upright("close"),n+1)$],
    title-size: 6.6pt,
    xlabel: [Product shorthand `a;b` across rungs `F01..F15`],
    ylabel: [Closure residual $S_(n+1)$],
    xlim: (0.3, float(rows.len()) + 0.7),
    ylim: (s-min - 6.0, s-max + 9.0),
    xticks: x-ticks,
    x-tick-angle: -38deg,
    x-tick-dy: 0.40,
    xlabel-dy: 1.04,
    yticks: (-12.0, -6.0, 0.0, 6.0, 12.0, 18.0, 24.0),
    x-tick-size: 5.5pt,
    y-tick-size: 6.1pt,
    ylabel-dx: 0.76,
    grid-y: true,
    layers: (
      (
        type: "bars",
        xs: xs,
        ys: s-ys,
        bar-w: 0.62,
        fills: s-fills,
        stroke: 0.35pt + black,
      ),
      (type: "hline", y: 0.0, stroke: 0.85pt + black),
    ),
    legend: (
      pos: "top-right",
      col-w: 3.15,
      size: 5.6pt,
      items: (
        (kind: "patch", color: aod-pal.teal, label: [Retained surplus $S > 0$]),
        (kind: "patch", color: aod-pal.orange, label: [Exoshedding lift $L_(upright("out")) > L_(upright("in"))$]),
        (kind: "patch", color: aod-pal.crimson, label: [Deficit $S < 0$: 4;4, 28;32]),
      ),
    ),
  )

  #aod-box-tl(
    0.38, 9.10, 14.24, 1.08,
    [#text(size: 6.2pt, weight: "bold")[Live ladder check: Exoshedding lifts at #lift-labels.join(", ")\; `4;4` ($S = #rows.at(3).S_residual$, $X = 0$) splits unpinned whereas `4;5` ($S = +#rows.at(4).S_residual$) pin-curls\; `16;16` clears $1":"2$ overhang ($Q^D_(1":"2)(10) = 0$)\; `20;20` closes $a = b$ before `26;30` ($S = +#rows.at(13).S_residual$) turns endothermic at `28;32` ($S = #rows.at(14).S_residual$, $X = 0$).]],
    stroke: 0.85pt + aod-pal.navy,
    fill: aod-pal.tint-gray,
    radius: 3pt,
    inset: 4pt,
  )
]
