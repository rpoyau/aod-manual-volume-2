// Native Typst Manual Volume II publication driver: Elementary Matter 1–118.
#import "preamble.typ": *
#show: aod-manual2-doc

#page(numbering: none)[
  #v(1fr)
  #align(center)[
    #text(size: 17pt)[Alpha$arrow.l.r$Omega Dynamics (#box[A$Omega$D])]
    #v(0.35em)
    #text(size: 14pt)[The Hidden Temporal Dynamics of Stokes]
    #v(0.45em)
    #text(size: 12pt, style: "italic")[The Art Of The Leprechaun: Fractal Calculus – #SADARop]
    #v(0.65em)
    #text(size: 12pt)[43 $""^(circle.tiny)upright("c")$]
    #v(0.35em)
    #text(size: 14pt)[Manual Volume II — Elementary Matter 1–118]
    #v(0.30em)
    #text(size: 10.5pt)[Discrete Carrier Spine, Multi-Tiered Shell Closures, FRG Screening & Quarantined Comparison]
    #v(0.45em)
    #text(size: 12pt)[#AODDocumentAuthor]
    #v(0.25em)
    #text(size: 10pt)[#AODDocumentDate]
    #v(0.55em)
    #math.equation(block: true, numbering: none, $ A scripts(arrow.l.r)_mu Omega med arrow.l.r.long med Omega scripts(arrow.l.r)_mu A $)
    #v(1.35em)
    #text(size: 10pt, style: "italic")[Epitaph]
    #v(0.2em)
    #math.equation(block: true, numbering: none, $ cal(N) equiv infinity wide cal(N) arrow.r cal(N) arrow.r cal(N) equiv cal(N) $)
    #text(size: 10pt, style: "italic")[Comprehension, cooperation, and presence are not prerequisites of AFC.]
    #v(0.2em)
    #text(size: 10pt, style: "italic")[Nuff said.]
  ]
  #v(2fr)
]
#counter(page).update(1)

#outline(title: "Contents", depth: 3, indent: 1.5em)

#include "sections/00_scope.typ"
#include "sections/01_structural_spine.typ"
#include "sections/02_shell_architecture.typ"
#include "sections/03_elements_1_118_ledger.typ"
#include "sections/04_frg_decay_and_metrology.typ"
#include "sections/05_ci_execution_engine.typ"
#include "sections/06_state_resolved_and_coupled_pilots.typ"
#include "sections/07_heavy_metal_frg_covariance_and_qext.typ"
#include "sections/08_contact_fusion_and_exoshedding_lift.typ"
#include "sections/09_prediction_test_fixture_registry.typ"

#aod-start-appendix()
#set heading(numbering: aod-appendix-numbering)
#include "appendices/A_dec_and_rust_verification.typ"
#include "appendices/B_quarantined_external_comparison.typ"
#include "appendices/C_complete_118_coord0_and_frg_manifest.typ"

#aod-render-bibliography(title: "References")
