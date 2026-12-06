#import "../preamble.typ": *

= Self-Hosted Pure-`num` `dec` Execution Engine <manual2:ci-engine>

#aod-paragraph[Setup.]
Manual Volume II maintains a strict distinction between *D.E.C.*—the 9-column *Declared Edge Computation* manual ledger container of the paired treatise—and #raw("dec")—the executable, sole-primitive #raw("num") self-hosted compiler and verification engine (#raw("dec/src/dec.dec") in upstream #raw("rpoyau/aod")) that compiles directly to static libc-free `x86_64-linux` ELF64 machine code with *zero* duplicate local #raw("dec/") copy, *zero* Rust crates (#raw("crates/") absent), and *zero* Python scientific engines (#raw("manual2/engine/") absent). Every numerical and structural cell in this volume is cross-verified by #raw("manual2-engine") prior to Typst #raw("0.15.1") compilation (#figref("fig:manual2-qext-pipeline")).

#aod-paragraph[Derivation & Four-Gate Verification Architecture.]
Each CI and clean-room verification run enforces four deterministic gates across all 118 primary anchors, 10 companion/target nuclides, 8 reaction balances, 23 heavy FRG configurations, 5 coupled heavy trajectories, 12 `AME2020` covariance nuclides, and 8 heavy $Qext$ records:
1. *Cold-start fixed-point bootstrap (#raw("$AOD_ROOT/dec/bootstrap.sh")):*
   - Verifies the external Stage-0 ELF64 seed against upstream #raw("$AOD_ROOT/dec/BOOTSTRAP_SEED.json") (#raw("rpoyau/aod-dec@f8a01dd9e990ddb3d8339914828467b16ff2b46f")), compiles #raw("$AOD_ROOT/dec/src/dec.dec") through `stage1 -> stage2 -> stage3`, and asserts static libc-free linkage plus exact cryptographic fixed point `SHA256(stage2) == SHA256(stage3)` before emitting #raw("_build/bin/dec").
2. *Canonical formatting & 6-hook surface firewall (#raw("dec_fmt.dec"), #raw("dec_audit.dec")):*
   - Compiled directly via #raw("_build/bin/dec build -I $AOD_ROOT"), #raw("dec_fmt check") enforces idempotent canonical source formatting, #raw("dec_audit strict_num") rejects IEEE-754 floating-point tokens and non-#raw("num") primitive aliases across all 19 #raw("manual2/dec/*.dec") modules, and #raw("dec_audit pure_math") certifies that #raw("manual2/dec/roster_1_118.dec") and #raw("manual2/dec/calculus.dec") import zero #raw("aod::sys") syscalls, zero #raw("dec::stdlib::text") I/O helpers, and zero #raw("qext_quarantine") bindings.
3. *Deterministic pure-#raw("num") #raw("manual2-engine") (#raw("manual2/dec/cli.dec")):*
   - Compiled via #raw("_build/bin/dec build -I $AOD_ROOT manual2/dec/cli.dec -o _build/bin/manual2-engine"), the native ELF64 binary recomputes all support polynomials, 3-channel parities, Coord-0 $Gamma_m$ and #raw("Choice M1-Shell") capacities, lossless `a;b;c:L` shorthand and the 15-rung contact-fusion ladder (`F01..F15`), multi-shell FRG / REOS rationals, single-edge operativity ($op("Op")_(e^*) = 1$), coupled light (`H / D / T`, `He-4`, `Li-7`), swapped $(3":"3, 1":"2)$ chamber controls, reconciled 405-key cohort counts, M3 synthetic covariance, and heavy collisions, $Qfour$ square-path finite survival prefixes, `AME2020` covariance gates, standalone fixture programs (#raw("01_*.dec") through #raw("08_*.dec")), and hostile negative controls (#raw("manual2/dec/nc01..nc07_*.dec")), asserting byte-identical double-run JSON reports (#raw("aod.manual2.dec.engine.report.v2")).
4. *One-way $Qext (nu ; cal(T))$ quarantine & zero-raster PDF audit (#raw("dec_audit_pdf.dec")):*
   - External masses, covariances, half-lives, and optical/hyperfine shifts reside strictly under #raw("manual2/data/qext/"), #raw("qext_observations.json"), and post-freeze #raw("manual2/evidence/applications/"), isolated inside #raw("manual2/dec/qext_quarantine.dec") (#appref("manual2:app:dec-rust"), #appref("manual2:app:qext")). Paired `main.pdf` and `manual2.pdf` builds are verified for double-build byte equality and zero `/Subtype /Image` raster objects on `manual2.pdf` via #raw("dec_audit_pdf.dec").

#figure(
  kind: image, [
#include "../figures/fig_04_qext_quarantine_pipeline.typ"
  ],
  caption: [Self-hosted pure-#raw("num") #raw("dec") verification pipeline enforcing `stage2 == stage3` bootstrap from upstream #raw("$AOD_ROOT/dec"), `strict_num` / `pure_math` surface firewalls, #raw("manual2-engine") double-run parity, zero-raster Typst compilation, and the one-way $Qext$ sink.],
) <fig:manual2-qext-pipeline>

#aod-paragraph[Falsification.]
Any `stage2 != stage3` bootstrap mismatch, any local `dec/` directory copy, any `.rs` source in the repository or `.py` engine script inside `manual2/engine/`, `manual2/dec/`, or `manual2/data/`, any failure of a positive fixture or unexpected pass of a hostile `nc01..nc07_*.dec` negative control, any CSV/JSON SHA-256 drift, or any raster image stream inside `manual2.pdf` fails the build immediately.

#aod-provenance[#mainsection("main:subsec:spine-audit")\; #mainsection("main:subsec:fusion-closure-audit")\; #mainsection("main:subsec:fractal-field-ring-gate-audit")\; #mainsection("main:subsec:external-comparison-quarantine")\; #maintable("main:tab:main-audit-falsification-matrix").]
