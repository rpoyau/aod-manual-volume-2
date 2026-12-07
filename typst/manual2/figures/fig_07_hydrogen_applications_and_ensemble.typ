// Pure-vector live-CSV figure: Hydrogen before/contact/after chamber & coupled trace + exact ensemble & wait/censoring panel.
#import "/typst/lib/aod_plots.typ": *

#let tr-rows = csv("/manual2/data/m1/applications/hydrogen_before_contact_after_trace.csv", row-type: dictionary)
#let ens-rows = csv("/manual2/data/m1/applications/hydrogen_ensemble_and_wait_panel.csv", row-type: dictionary)

#let _rat-str-to-float(s) = {
  let parts = str(s).split("/")
  if parts.len() == 2 {
    float(parts.at(0)) / float(parts.at(1))
  } else {
    float(parts.at(0))
  }
}

#let ch-rows = tr-rows.filter(r => r.case_id == "1H-swapped-33-12-chamber-control")
#let pc-rows = tr-rows.filter(r => r.case_id == "1H-coupled-2round-cancellation-control")
#let ch-ticks = ch-rows.map(r => float(r.cut_or_tick))
#let ch-rets = ch-rows.map(r => float(r.returns_seen))
#let ch-stokes = ch-rows.map(r => float(r.signed_j_running))

#let h1-2r-rows = ens-rows.filter(r => r.panel_group == "2round_1H_joint_law")
#let wait-rows = ens-rows.filter(r => r.panel_group == "chamber_wait_vs_cadence")

#let b2r-xs = (1.0, 2.0, 3.0, 4.0)
#let b2r-ko-ys = h1-2r-rows.map(r => float(r.outer_commit_or_tick))
#let b2r-fills = (aod-pal.navy, aod-pal.teal, aod-pal.orange, aod-pal.purple)

#let pc-mem-ko = float(pc-rows.at(2).cut_or_tick)
#let pc-ret-ko = float(pc-rows.at(3).cut_or_tick)

#let fig-w = 15.0
#let fig-h = 10.95

#aod-canvas(fig-w, fig-h)[
  #aod-box-tl(0.15, 0.15, 14.70, fig-h - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-w,
    [Neutral Hydrogen Before/Contact/After Trace, Exact Joint Ensemble, & Censoring Controls],
    subtitle: [Live CSVs: #raw("hydrogen_before_contact_after_trace.csv") (#tr-rows.len() data rows) & #raw("hydrogen_ensemble_and_wait_panel.csv") (#ens-rows.len() data rows)],
    top-y: 0.24,
    pad-x: 0.35,
    title-size: 8.3pt,
    subtitle-size: 6.5pt,
    gap-cm: 0.11,
    rule: true,
  )

  // Panel A: Ordered before / contact / after trajectory on swapped (3:3, 1:2) chamber (TR-CH-01..TR-CH-10)
  #aod-box-tl(0.38, 1.44, 7.04, 7.52, [], stroke: 0.85pt + aod-pal.navy, fill: white, radius: 4pt)
  #aod-xy-plot(
    x0: 0.44,
    y0: 1.56,
    w: 6.86,
    h: 7.28,
    pad: (left: 0.96, right: 0.36, top: 0.72, bottom: 1.24),
    title: [(a) Swapped $(3":"3, 1":"2)$ before/contact/after trace],
    title-size: 6.1pt,
    xlabel: [Chamber tick $t$ (`TR-CH-01..10`)],
    ylabel: [Cumulative count / Stokes net],
    xlim: (0.0, 43.0),
    ylim: (-2.8, 3.8),
    xticks: (
      (2.0, [2\ in]),
      (4.0, [4\ $0_H$]),
      (11.0, [11\ out]),
      (21.0, [21\ $r_1$]),
      (24.0, [24\ cut]),
      (37.0, [37\ $c_1$]),
      (40.0, [40\ $r_2$]),
    ),
    x-tick-dy: 0.38,
    xlabel-dy: 0.96,
    yticks: (-2.0, -1.0, 0.0, 1.0, 2.0, 3.0),
    x-tick-size: 5.7pt,
    y-tick-size: 6.1pt,
    ylabel-dx: 0.74,
    grid-y: true,
    layers: (
      (type: "hline", y: 0.0, stroke: 0.7pt + aod-pal.axis),
      (type: "vline", x: 4.0, stroke: (paint: aod-pal.crimson, thickness: 0.8pt, dash: "dashed")),
      (type: "vline", x: 24.0, stroke: (paint: aod-pal.orange, thickness: 0.8pt, dash: "dashed")),
      (
        type: "line",
        xs: ch-ticks,
        ys: ch-stokes,
        stroke: 1.1pt + aod-pal.navy,
        marker: "circle",
        marker-color: aod-pal.navy,
        marker-r: 2.3,
      ),
      (
        type: "line",
        xs: ch-ticks,
        ys: ch-rets,
        stroke: 1.1pt + aod-pal.teal,
        marker: "circle",
        marker-color: aod-pal.teal,
        marker-r: 2.3,
      ),
    ),
    legend: (
      pos: "top-left",
      col-w: 3.10,
      size: 5.7pt,
      items: (
        (kind: "line", color: aod-pal.navy, label: [$S_(upright("core"))$ Stokes net]),
        (kind: "line", color: aod-pal.teal, label: [Certified $S_(upright("outer"))$ bips]),
        (kind: "line", color: aod-pal.crimson, dash: "dashed", label: [$t = 4$ $0_H$ flip / censored]),
        (kind: "line", color: aod-pal.orange, dash: "dashed", label: [$t = 24$ 1-return cut]),
      ),
    ),
  )

  // Panel B: Same-setup exact 2-round (J, k_o) joint bins & Round-3 paired-cancellation shift
  #aod-box-tl(7.58, 1.44, 7.04, 7.52, [], stroke: 0.85pt + aod-pal.purple, fill: white, radius: 4pt)
  #aod-xy-plot(
    x0: 7.64,
    y0: 1.56,
    w: 6.86,
    h: 7.28,
    pad: (left: 1.10, right: 0.36, top: 0.72, bottom: 1.24),
    title: [(b) `1H` 2-round $(J, k_o)$ bins & Round-3 shift],
    title-size: 6.1pt,
    xlabel: [Joint bin (`ENS-1H2R`, `TR-PC-03..04`)],
    ylabel: [Scheduled outer cut $k_o$],
    xlim: (0.4, 6.6),
    ylim: (9400.0, 15450.0),
    xticks: (
      (1.0, stack(dir: ttb, spacing: 2.6pt, [$-18$], [$1 slash 4$])),
      (2.0, stack(dir: ttb, spacing: 2.6pt, [$0_(-)$], [$1 slash 4$])),
      (3.0, stack(dir: ttb, spacing: 2.6pt, [$0_(+)$], [$1 slash 4$])),
      (4.0, stack(dir: ttb, spacing: 2.6pt, [$+18$], [$1 slash 4$])),
      (5.0, stack(dir: ttb, spacing: 2.6pt, [R3], [$J=0$])),
      (6.0, stack(dir: ttb, spacing: 2.6pt, [R3], [ret])),
    ),
    x-tick-dy: 0.42,
    xlabel-dy: 1.00,
    yticks: (10022.0, 10571.0, 14355.0, 14904.0),
    x-tick-size: 5.6pt,
    y-tick-size: 5.9pt,
    ylabel-dx: 0.86,
    grid-y: true,
    layers: (
      (
        type: "bars",
        xs: (1.0, 2.0, 3.0, 4.0, 5.0, 6.0),
        ys: (b2r-ko-ys.at(0), b2r-ko-ys.at(1), b2r-ko-ys.at(2), b2r-ko-ys.at(3), pc-mem-ko, pc-ret-ko),
        base: 9400.0,
        bar-w: 0.58,
        fills: (aod-pal.navy, aod-pal.teal, aod-pal.orange, aod-pal.purple, aod-pal.slate, aod-pal.crimson),
        stroke: 0.35pt + black,
      ),
      (type: "hline", y: 10296.5, stroke: (paint: aod-pal.navy, thickness: 0.8pt, dash: "dashed")),
    ),
    legend: (
      pos: "top-left",
      col-w: 3.18,
      size: 5.7pt,
      items: (
        (kind: "patch", color: aod-pal.teal, label: [2r $k_o = 10022$ ($J in brace.l -18, 0 brace.r$)]),
        (kind: "patch", color: aod-pal.orange, label: [2r $k_o = 10571$ ($J in brace.l 0, +18 brace.r$)]),
        (kind: "patch", color: aod-pal.slate, label: [R3 $J=0$ ctrl ($14355$, $1 slash 2$)]),
        (kind: "patch", color: aod-pal.crimson, label: [R3 retained ($14904$, $10 slash 11$)]),
      ),
    ),
  )

  #aod-box-tl(
    0.38, 9.12, 14.24, 1.46,
    [#text(size: 5.8pt, weight: "bold")[Backing rows: `TR-CH-01..10` & `WAIT-CH-01..05` (`DeclaredSandboxNotS3Authenticated`: trace on/off byte-identical; $c_2$ wait $21 eq.not$ beat $19$ at $t=40$; $t=4, 24$ right-censored / single-return undefined cadence)\; `ENS-1H1R-01..02` ($J = plus.minus 9$ at $1 slash 2$), `ENS-2H1R-01..04` ($1 slash 4$), `ENS-3H1R-01..08` ($1 slash 8$), `ENS-1H2R-01..04` ($op("Cov")(J, k_o) = 4941 slash 2$), & `TR-PC-01..04` ($14355 arrow.r 14904$, $+549$)\; SI Hz residuals withheld (`spin_multiplet_map_unbound`, S3).]],
    stroke: 0.85pt + aod-pal.navy,
    fill: aod-pal.tint-gray,
    radius: 3pt,
    inset: 5pt,
  )
]
