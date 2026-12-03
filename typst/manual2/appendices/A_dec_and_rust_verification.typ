#import "../preamble.typ": *

= Pure-Wave Dec and Stage 4 Rust Verification Fixtures <manual2:app:dec-rust>

== Pure-Wave v3 #raw(".dec") Fixture Suite <manual2:app:dec-suite>

#aod-paragraph[Setup & Verification Protocol.]
Four standalone Pure-Wave v3 Declared Edge Computation programs reside under #raw("manual2/dec/"), free of IEEE-754 floating-point types or implicit coercions:
1. #raw("01_matter1_primitives_and_parity.dec"): Verifies $Pi(1":"2, 3":"3, 3":"4) = (4, 30, 68)$, $R D^((1)) = (9, 61, 137)$, bare beat contrasts $1233 slash 9344$ and $549 slash 1820$, and 3-channel parity states across #raw("H-1"), #raw("He-4"), #raw("Be-9"), #raw("Tc-98"), #raw("Cs-133"), #raw("Pt-195"), and #raw("Og-294") (#raw("00_8 -> 543_8"), $355$ crossings, $625$ dwell burned).
2. #raw("02_shell_tiers_and_coord0_seating.dec"): Verifies #raw("Choice M1-Shell") harmonic sums $2 n^2 in brace.l 2, 8, 18, 32 brace.r$, active tier and period sums $118 = 118$, and Coord-0 $Gamma_3 dots.h Gamma_(11) = 6 dots.h 126$ with $s = 14 slash 22$ and $8$ unfilled $sans("C")_(22)$ slots at $Z = 118$ (#raw("00_8 -> 374_8"), $252$ crossings, $477$ dwell burned).
3. #raw("03_elements_1_118_balance_and_reactions.dec"): Verifies deterministic $(n_(33), n_(34), n_(12))$, baryon, neutrality, and open-duon $Delta Pi = 34 k_(beta^(-))$ balances across free-neutron $beta^(-)$ decay, $""^(12) upright("C")$/$""^(40) upright("Ca")$ $alpha$-closures, $""^(210) upright("Po")$ $alpha$-emission, $""^(238) upright("U") arrow.r ""^(206) upright("Pb")$, and $""^(294) upright("Og") arrow.r ""^(290) upright("Lv")$ (#raw("00_8 -> 610_8"), $392$ crossings, $643$ dwell burned).
4. #raw("04_matter1_frg_and_qext_quarantine.dec"): Verifies #raw("RG8") cross-return identities, #raw("RC-052") parity on #raw("Cs-133"), #raw("Yb-174/171"), #raw("Pb-208/207"), #raw("Po-210"), #raw("Rf-267"), #raw("Fl-289"), and #raw("Og-294"), and executes a one-way #raw("quarantine Q_ext:") sink binding #raw("BIPM"), #raw("Hellwig"), #raw("AME2020"), and #raw("Yb") benchmark decimals (#raw("00_8 -> 701_8"), $449$ crossings, $783$ dwell burned).

== Stage 4 Rust Verifier (#raw("crates/aod-matter1")) <manual2:app:rust-s4>

#aod-paragraph[Independent Oracle Contract.]
The #raw("crates/aod-matter1") binary compiles with #raw("#![forbid(unsafe_code)]"), zero external crates, and an internal source token scan rejecting floating-point types. It independently parses all committed #raw("manual2/data/m1/*.csv") tables and recomputes every primitive, tier capacity, Coord-0 ring, 118-element row, companion nuclide, and reaction balance using exact #raw("i128") Stein-GCD rationals, requiring byte-identical JSON reports across #raw("debug") and #raw("release") builds.

#aod-provenance[#mainsection("main:subsec:spine-audit")\; #mainsection("main:subsec:fractal-field-ring-gate-audit")\; #maintable("main:tab:main-audit-falsification-matrix").]
