#import "../preamble.typ": *

= Computational Intelligence Execution Engine <manual2:ci-engine>

#aod-paragraph[Setup.]
In the automated verification and publication pipeline, the 118-element roster is never maintained as hand-edited prose tables. Every numerical and structural cell in this volume is generated and cross-verified by two independent exact $bb(Z) slash bb(Q)$ oracles plus four executable Pure-Wave v3 #raw(".dec") programs prior to Typst #raw("0.15.1") compilation (#figref("fig:manual2-qext-pipeline")).

#aod-paragraph[Derivation & Three-Gate Verification Architecture.]
Each CI run executes three mandatory computational invariants across all 118 primary rows, 10 companion/target rows, and 8 reaction records:
1. *Deterministic balance & dual-oracle parity:*
   - *Stage 2 Python (#raw("manual2/engine/verify_matter1.py")):* Evaluates all support polynomials, 3-channel parities, Coord-0 $Gamma_m$ and #raw("Choice M1-Shell") capacities, multi-shell FRG / REOS rationals, and reaction balances using exact #raw("int") and #raw("fractions.Fraction"), guarded by a #raw("tokenize") + #raw("ast") zero-float scanner in both standard (#raw("python3")) and optimized (#raw("python3 -O")) interpreter modes.
   - *Stage 4 Rust (#raw("crates/aod-matter1")):* Independently parses the committed CSV manifests and recomputes every row from scratch under #raw("#![forbid(unsafe_code)]"), zero external crates, and an exact #raw("i128") Stein-GCD rational type (#raw("Rat")), asserting debug-versus-release report identity.
2. *Strict channel typing & Pure-Wave v3 #raw(".dec") auditing (#raw("manual2/dec/*.dec")):*
   - Nuclear core carriers ($3":"3$ and $3":"4$) and boundary-link carriers ($1":"2$) occupy distinct typed struct fields in #raw("01_matter1_primitives_and_parity.dec") through #raw("04_matter1_frg_and_qext_quarantine.dec").
   - When #raw("aodc") (#raw("rpoyau/aod-dec")) is present, #raw("scripts/verify_dec_fixtures.py") executes canonical AST formatting (#raw("aodc fmt --check")), static type/firewall checking (#raw("aodc check")), the 6-hook native #raw("00_8") live-walk auditor (#raw("aodc audit-dec")), and golden output replay (#raw("aodc test manual2/dec")).
3. *One-way $Qext (nu ; cal(T))$ quarantine compliance:*
   - External values (#raw("AME2020") binding energies and atomic masses, #raw("NUBASE2020") half-lives, #raw("BIPM") $""^(133) upright("Cs")$, and #raw("Hellwig") $""^1 upright("H")$) live exclusively under #raw("manual2/data/qext/") and enter Pure-Wave Dec solely inside a terminal #raw("quarantine Q_ext:") sink (#raw("Effect::QExt")), which forbids #raw("return") escape or feedback into native calculations (#appref("manual2:app:dec-rust"), #appref("manual2:app:qext")).

#figure(
  kind: image, [
#include "../figures/fig_04_qext_quarantine_pipeline.typ"
  ],
  caption: [Computational Intelligence execution pipeline enforcing dual S2/S4 zero-float verification, 6-hook Pure-Wave v3 #raw(".dec") auditing, live CSV Typst compilation, and the one-way $Qext$ firewall.],
) <fig:manual2-qext-pipeline>

#aod-paragraph[Falsification.]
Any divergence between Stage 2 Python (#raw("normal") or #raw("-O")), Stage 4 Rust (#raw("debug") or #raw("release")), committed CSV SHA-256 digests, or #raw("typst/lib/main_registry.json") Main peer hashes fails the CI build immediately.

#aod-provenance[#mainsection("main:subsec:spine-audit")\; #mainsection("main:subsec:fusion-closure-audit")\; #mainsection("main:subsec:fractal-field-ring-gate-audit")\; #mainsection("main:subsec:external-comparison-quarantine")\; #maintable("main:tab:main-audit-falsification-matrix").]
