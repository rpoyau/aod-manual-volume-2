// Pure-vector live-CSV figure: Coord-0 C_{2m} (Gamma_m) vs Choice M1-Shell K..Q (2n^2 & active 118).
#import "/typst/lib/aod_plots.typ": *

#let fig-w = 15.0
#let fig-h = 10.2

#let tier-rows = csv("/manual2/data/m1/shell_tier_architecture.csv", row-type: dictionary)
#let coord-rows = csv("/manual2/data/m1/coord0_enclosure_ladder.csv", row-type: dictionary)

#let tier-xs = tier-rows.map(r => float(r.tier_index))
#let native-2n2-ys = tier-rows.map(r => float(r.native_2n2))
#let active-cap-ys = tier-rows.map(r => float(r.active_cap_int))

#let coord-xs = coord-rows.map(r => float(r.group_m))
#let coord-gamma-ys = coord-rows.map(r => float(r.gamma_m))

#aod-canvas(fig-w, fig-h)[
  #aod-box-tl(0.15, 0.15, 14.70, fig-h - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-w,
    [Dual Boundary Capacity Architecture: Main Coord-0 $Gamma_m$ Spine & Choice M1-Shell Tiers],
    subtitle: [Live CSV verification: $scripts(sum)_(k=3)^m 2k = m(m+1)-6$ ($6 dots.h 126$) alongside odd-step $2n^2 = E_2 + sans("C")_6 + sans("C")_(10) + sans("C")_(14)$ & active sum $118$],
    top-y: 0.24,
    pad-x: 0.35,
    title-size: 8.7pt,
    subtitle-size: 6.4pt,
    gap-cm: 0.24,
    rule: true,
  )

  // Panel A: Choice M1-Shell K..Q native 2n^2 vs active Z<=118 occupancy
  #aod-box-tl(0.38, 1.62, 7.10, 7.22, [], stroke: 0.85pt + aod-pal.navy, fill: white, radius: 4pt)
  #aod-xy-plot(
    x0: 0.44,
    y0: 1.74,
    w: 6.96,
    h: 6.98,
    pad: (left: 0.98, right: 0.30, top: 0.72, bottom: 1.18),
    title: [(a) Choice M1-Shell: $2n^2$ vs active $Z lt.eq 118$ seating],
    title-size: 6.8pt,
    xlabel: [Harmonic shell tier $K (n=1) dots.h Q (n=7)$],
    ylabel: [Seat capacity],
    xlim: (0.4, 7.6),
    ylim: (0.0, 108.0),
    xticks: (
      (1.0, [K]),
      (2.0, [L]),
      (3.0, [M]),
      (4.0, [N]),
      (5.0, [O\*]),
      (6.0, [P\*]),
      (7.0, [Q\*]),
    ),
    x-tick-dy: 0.32,
    xlabel-dy: 0.88,
    yticks: (0.0, 18.0, 32.0, 50.0, 72.0, 98.0),
    x-tick-size: 6.3pt,
    y-tick-size: 6.4pt,
    ylabel-dx: 0.74,
    grid-y: true,
    layers: (
      (
        type: "grouped-bars",
        xs: tier-xs,
        group-w: 0.72,
        base: 0.0,
        series: (
          (ys: native-2n2-ys, fill: aod-pal.sky, stroke: 0.45pt + aod-pal.axis),
          (ys: active-cap-ys, fill: aod-pal.navy, stroke: 0.45pt + aod-pal.axis),
        ),
      ),
    ),
    legend: (
      pos: "top-left",
      col-w: 3.15,
      size: 6.1pt,
      items: (
        (kind: "patch", color: aod-pal.sky, label: [Native $2n^2$ capacity]),
        (kind: "patch", color: aod-pal.navy, label: [Active table cap ($Sigma = 118$)]),
      ),
    ),
  )

  // Panel B: Main Coord-0 cumulative Gamma_m = m(m+1) - 6 ladder (m = 3..11)
  #aod-box-tl(7.64, 1.62, 6.98, 7.22, [], stroke: 0.85pt + aod-pal.teal, fill: white, radius: 4pt)
  #aod-xy-plot(
    x0: 7.70,
    y0: 1.74,
    w: 6.84,
    h: 6.98,
    pad: (left: 1.00, right: 0.32, top: 0.72, bottom: 1.18),
    title: [(b) Main Coord-0 spine: $Gamma_m = m(m+1) - 6$ ($sans("C")_6 dots.h sans("C")_(22)$)],
    title-size: 6.8pt,
    xlabel: [Coord-0 order $m$ ($L = 2m$)],
    ylabel: [Cumulative $1":"2$ gates $Gamma_m$],
    xlim: (2.6, 11.4),
    ylim: (0.0, 136.0),
    xticks: (
      (3.0, [3]),
      (5.0, [5]),
      (7.0, [7]),
      (9.0, [9]),
      (10.0, [10]),
      (11.0, [11]),
    ),
    x-tick-dy: 0.32,
    xlabel-dy: 0.88,
    yticks: (0.0, 24.0, 50.0, 84.0, 104.0, 118.0, 126.0),
    x-tick-size: 6.3pt,
    y-tick-size: 6.4pt,
    ylabel-dx: 0.76,
    grid-y: true,
    layers: (
      (type: "hline", y: 118.0, stroke: (paint: aod-pal.orange, thickness: 0.75pt, dash: "dashed")),
      (
        type: "line",
        xs: coord-xs,
        ys: coord-gamma-ys,
        stroke: 1.1pt + aod-pal.teal,
        marker: "circle",
        marker-r: 2.3,
        marker-color: aod-pal.navy,
      ),
    ),
    legend: (
      pos: "top-left",
      col-w: 3.15,
      size: 6.1pt,
      items: (
        (kind: "line", color: aod-pal.teal, marker: "circle", label: [Coord-0 stack $Gamma_m$]),
        (kind: "line", color: aod-pal.orange, dash: "dashed", label: [$Z = 118$ ($14 slash 22$ on $sans("C")_(22)$)]),
      ),
    ),
  )

  #aod-box-tl(
    0.38, 9.02, 14.24, 0.88,
    [#text(size: 6.6pt, weight: "bold")[AF firewall: Coord-0 $sans("C")_(2m)$ owns native FRG ring screening (saturating at $Z = 14, 24, 36, 50, 66, 84, 104$), while Choice M1-Shell partitions harmonic sub-enclosures $E_2, sans("C")_6, sans("C")_(10), sans("C")_(14)$ across Periods 1–7 ($Z = 2, 10, 18, 36, 54, 86, 118$).]],
    stroke: 0.85pt + aod-pal.navy,
    fill: aod-pal.tint-gray,
    radius: 3pt,
    inset: 4pt,
  )
]
