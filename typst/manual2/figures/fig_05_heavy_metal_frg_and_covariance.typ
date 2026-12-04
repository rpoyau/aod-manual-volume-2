// Pure-vector live-JSON figure: 23-configuration heavy FRG 4-regime atlas & 12-nuclide AME2020 covariance gate.
#import "/typst/lib/aod_plots.typ": *

#let frg = json("/manual2/data/m1/heavy_metals/frg_shells.json")
#let mc = json("/manual2/data/m1/heavy_metals/mass_covariance.json")

#let _rat-str-to-float(s) = {
  let parts = str(s).split("/")
  if parts.len() == 2 {
    float(parts.at(0)) / float(parts.at(1))
  } else {
    float(parts.at(0))
  }
}

#let isos = frg.isotopes
#let paired-rows = isos.filter(r => r.regime == "FRG_STABILIZED_PAIRED_CLOCK_SHELL")
#let hyp-rows = isos.filter(r => r.regime == "FRG_STABILIZED_UNPAIRED_34_HYPERFINE")
#let ceil-rows = isos.filter(r => r.regime == "CEILING_SATURATED_EXPOSE_TOP_SHEDDING")
#let over-rows = isos.filter(r => r.regime == "CORE_34_EXCESS_OVERLOAD_OPEN_VALENCE")

#let _regime-color(reg) = {
  if reg == "FRG_STABILIZED_PAIRED_CLOCK_SHELL" { aod-pal.navy }
  else if reg == "FRG_STABILIZED_UNPAIRED_34_HYPERFINE" { aod-pal.teal }
  else if reg == "CEILING_SATURATED_EXPOSE_TOP_SHEDDING" { aod-pal.orange }
  else { aod-pal.crimson }
}

#let iso-xs = range(1, isos.len() + 1).map(float)
#let iso-ys = isos.map(r => float(r.delta_close_FRG))
#let iso-fills = isos.map(r => _regime-color(r.regime))
#let dc-min = calc.min(..iso-ys)
#let dc-max = calc.max(..iso-ys)

#let over-idxs = isos.enumerate().filter(((_, r)) => r.regime == "CORE_34_EXCESS_OVERLOAD_OPEN_VALENCE").map(((i, _)) => float(i + 1))
#let over-ys = over-rows.map(r => float(r.delta_close_FRG))
#let ceil-idxs = isos.enumerate().filter(((_, r)) => r.regime == "CEILING_SATURATED_EXPOSE_TOP_SHEDDING").map(((i, _)) => float(i + 1))
#let ceil-ys = ceil-rows.map(r => float(r.delta_close_FRG))

#let nucs = mc.nuclides
#let nuc-pts = nucs.enumerate().map(((idx, n)) => {
  let qsig = _rat-str-to-float(n.quoted_sigma_nano_u)
  let csig = float(n.covariance_sigma_display_nano_u)
  let half-q = _rat-str-to-float(n.display_quantum_nano_u) / 2.0
  let ratio = calc.abs(csig - qsig) / half-q
  (idx: float(idx + 1), label: n.label, compat: int(n.half_last_digit_compatible), ratio: ratio)
})
#let compat-pts = nuc-pts.filter(p => p.compat == 1)
#let rej-pts = nuc-pts.filter(p => p.compat == 0)
#let adopted-reds = mc.reductions.filter(r => r.covariance_adoption_status == "adopted_published_nano_u_covariance")
#let held-reds = mc.reductions.filter(r => r.covariance_adoption_status != "adopted_published_nano_u_covariance")
#let r-max = calc.max(..nuc-pts.map(p => p.ratio))

#let fig-w = 15.0
#let fig-h = 10.6

#aod-canvas(fig-w, fig-h)[
  #aod-box-tl(0.15, 0.15, 14.70, fig-h - 0.30, [], stroke: 0.85pt + aod-pal.axis, fill: white, radius: 2pt)
  #aod-figure-header(
    fig-w,
    [Heavy-Metal Multi-Gate FRG Regimes & AME2020 Diagonal Covariance Gate],
    subtitle: [Live from #raw("frg_shells.json") (#frg.isotope_count rows, $"Op" = #frg.all_frg_operativity_active$) & #raw("mass_covariance.json") (#mc.nuclide_count nuclides, rank #mc.exact_psd_rank, #adopted-reds.len() adopted / #held-reds.len() held)],
    top-y: 0.24,
    pad-x: 0.35,
    title-size: 8.5pt,
    subtitle-size: 6.6pt,
    gap-cm: 0.11,
    rule: true,
  )

  // Panel A: 23 heavy FRG configurations & 4 distinct regimes (bars + spike markers)
  #aod-box-tl(0.38, 1.44, 7.06, 7.56, [], stroke: 0.85pt + aod-pal.navy, fill: white, radius: 4pt)
  #aod-xy-plot(
    x0: 0.44,
    y0: 1.56,
    w: 6.92,
    h: 7.32,
    pad: (left: 1.08, right: 0.26, top: 0.72, bottom: 1.36),
    title: [(a) Heavy FRG $Delta_(upright("close"))^(upright("FRG"))$ across #frg.isotope_count rows],
    title-size: 6.8pt,
    xlabel: [Configuration index ($1 dots.h #frg.isotope_count$)],
    ylabel: [$Delta_(upright("close"))^(upright("FRG"))$ (trits)],
    xlim: (0.3, float(isos.len()) + 0.7),
    ylim: (dc-min - 64.0, dc-max + 365.0),
    xticks: (
      (1.0, [#isos.at(0).id.replace("_", "-")]),
      (ceil-idxs.at(0), [#ceil-rows.at(0).id.replace("_", "-")]),
      (ceil-idxs.at(1), [#ceil-rows.at(1).id.replace("_", "-")]),
      (over-idxs.at(0), [Pb-231\*]),
    ),
    x-tick-angle: -26deg,
    x-tick-dy: 0.40,
    xlabel-dy: 1.04,
    yticks: (dc-min, dc-min / 2.0, 0.0, dc-max / 2.0, dc-max),
    x-tick-size: 5.9pt,
    y-tick-size: 6.1pt,
    ylabel-dx: 0.84,
    grid-y: true,
    layers: (
      (
        type: "bars",
        xs: iso-xs,
        ys: iso-ys,
        bar-w: 0.66,
        fills: iso-fills,
        stroke: 0.3pt + black,
      ),
      (type: "hline", y: 0.0, stroke: 0.8pt + black),
      (
        type: "line",
        xs: ceil-idxs,
        ys: ceil-ys,
        stroke: none,
        marker: "circle",
        marker-color: aod-pal.orange,
        marker-r: 2.6,
      ),
      (
        type: "line",
        xs: over-idxs,
        ys: over-ys,
        stroke: none,
        marker: "circle",
        marker-color: aod-pal.crimson,
        marker-r: 2.8,
      ),
    ),
    legend: (
      pos: "top-left",
      col-w: 2.66,
      size: 5.7pt,
      items: (
        (kind: "patch", color: aod-pal.navy, label: [Paired stab. (#paired-rows.len())]),
        (kind: "patch", color: aod-pal.teal, label: [Odd-$3":"4$ stab. (#hyp-rows.len())]),
        (kind: "patch", color: aod-pal.orange, label: [Ceiling $op("Expose")$ (#ceil-rows.len())]),
        (kind: "patch", color: aod-pal.crimson, label: [Open overload (#over-rows.len())]),
      ),
    ),
  )

  // Panel B: 12-nuclide AME2020 half-last-digit diagonal compatibility gate (labeled bars)
  #aod-box-tl(7.60, 1.44, 7.02, 7.56, [], stroke: 0.85pt + aod-pal.purple, fill: white, radius: 4pt)
  #aod-xy-plot(
    x0: 7.66,
    y0: 1.56,
    w: 6.88,
    h: 7.32,
    pad: (left: 1.06, right: 0.26, top: 0.72, bottom: 1.42),
    title: [(b) AME2020 diagonal rounding ratio $abs(sigma_(Sigma) - sigma_q) slash (q slash 2)$],
    title-size: 6.5pt,
    xlabel: [AME2020 heavy-block nuclide (#mc.nuclide_count rows)],
    ylabel: [Half-last-digit ratio],
    xlim: (0.3, float(mc.nuclide_count) + 0.7),
    ylim: (0.0, r-max + 0.44),
    xticks: nuc-pts.map(p => (p.idx, [#p.label])),
    x-tick-angle: -45deg,
    x-tick-dy: 0.44,
    xlabel-dy: 1.08,
    yticks: range(0, 5).map(k => float(k) / 2.0),
    x-tick-size: 5.2pt,
    y-tick-size: 6.1pt,
    ylabel-dx: 0.80,
    grid-y: true,
    layers: (
      (
        type: "bars",
        xs: nuc-pts.map(p => p.idx),
        ys: nuc-pts.map(p => p.ratio),
        bar-w: 0.62,
        fills: nuc-pts.map(p => if p.compat == 1 { aod-pal.green } else { aod-pal.crimson }),
        stroke: 0.35pt + black,
      ),
      (type: "hline", y: 1.0, stroke: (paint: aod-pal.crimson, thickness: 0.95pt, dash: "dashed")),
    ),
    legend: (
      pos: "top-right",
      col-w: 3.12,
      size: 5.8pt,
      items: (
        (kind: "patch", color: aod-pal.green, label: [Compatible $lt.eq 1$ (#compat-pts.len())]),
        (kind: "patch", color: aod-pal.crimson, label: [Rejected $> 1$: Yb, Po (#rej-pts.len())]),
        (kind: "line", color: aod-pal.crimson, dash: "dashed", label: [Half-digit gate ($1.0$)]),
      ),
    ),
  )

  #aod-box-tl(
    0.38, 9.16, 14.24, 1.12,
    [#text(size: 6.3pt, weight: "bold")[Live audit summary: #ceil-rows.map(r => r.id.replace("_", "-")).join(" & ") trigger $op("Expose")^(arrow.b)_(upright("top"))$ at $g_(upright("open")) = 0$, whereas #over-rows.at(0).id ($X_(upright("shed")) = #over-rows.at(0).X_shedding$, $g_(upright("open")) = #over-rows.at(0).open_valence_gates$) isolates open-valence core overload without top-rung exposure\; inline passivity replays #frg.passivity_audit.committed_edge_count edges byte-identically\; AME2020 adopts #adopted-reds.map(r => r.id).join(", ") and holds #held-reds.map(r => r.id).join(", ").]],
    stroke: 0.85pt + aod-pal.navy,
    fill: aod-pal.tint-gray,
    radius: 3pt,
    inset: 4pt,
  )
]
