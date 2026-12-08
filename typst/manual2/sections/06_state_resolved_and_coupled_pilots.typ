#import "../preamble.typ": *

= State-Resolved Catalog Gates, Survival Bookkeeping, and Coupled Pilots <manual2:state-coupled-pilots>

== State-Resolved Catalog Join Gate and Bridge Countermodel Rejection <manual2:element-properties>

#aod-paragraph[Setup.]
An elemental placement in #secref("manual2:elements-ledger") does not automatically specify a spectroscopic transition, ionization endpoint, or nuclear isomer. The Manual Volume II property schema separates four entity levels—`element`, `atom` (or ion in a declared electronic state and charge), `isotope` (in a declared nuclear state), and `atomic_isotope` (jointly binding $(Z, A)$, nuclear state, charge $Z - E$, and electronic state)—across $500$ entities and $4 thin 354$ typed property records ($1 thin 067$ numeric values, $267$ source text assignments, $2 thin 756$ unknowns, and $264$ inapplicable entries). Neutral ground-state ionization requires the singly charged continuum endpoint; second ionization begins from a singly charged ion; electron affinity requires the negative-ion endpoint; nuclear and neutral-atom masses carry distinct electron inventories. A decimal point value, an interval, a one-sided bound, a text token, and an unknown are distinct record types; an unknown uncertainty is never coerced to numerical zero.

#aod-paragraph[Derivation.]
Let $s$ denote a complete declared state identity, $p$ a property, and $c$ its experimental or evaluation conditions. An empirical comparison record is admissible only when prediction and target share the exact identity triple:

$ (s, p, c)_(upright("pred")) = (s, p, c)_(upright("target")). $ <eq:manual2-property-identity>

Equation #eqref("eq:manual2-property-identity") is a catalog join gate, not a physical observation law. Arithmetic differences between an unselected hypothetical map and a known target remain diagnostic expressions and do not pass #eqref("eq:manual2-property-identity"): an isotope-unspecified atomic evaluation cannot supply an isotope shift, and an unresolved total angular momentum label creates no magnetic sublevel.

For any linear mass combination $Q = sum_i c_i X_i$, repeated occurrences of a shared source input combine before variance propagation. When an authenticated covariance matrix $Sigma$ passes diagonal rounding compatibility, #mainsection("main:prop:m3-finite-law") (#mainequation("main:eq:m3-linear-covariance")) propagates exact rational affine variance $op("Var")(Q) = c^(sans("T")) Sigma c$. When joint covariance is absent, marginal standard-uncertainty magnitudes $u_i$ define $w_i = abs(c_i) u_i$ and $S = sum_i w_i$, bounding the conditional standard deviation within $[max(0, 2 max_i w_i - S), S]$—illustrated by $S_n (upright("D")) = S_p (upright("D")) = upright("ME")("H") + upright("ME")(n) - upright("ME")("D") = 2224.566229 thin upright("keV")$ ($[0.000412, 0.000468] thin upright("keV")$), whereas in the 6-reduction light-nuclide `AME2020` covariance block $""^(133) upright("Cs")$ fails half-last-digit diagonal compatibility and leaves its three mass reductions held.

To test whether native configuration cadences plus a single monotone $Z$-gain suffice as an atomic hyperfine bridge, let $q_i$ denote each pilot configuration's bounded native cadence and consider the stipulated common-gain countermodel family (#mainsection("main:prop:m3-atomic-gain")):

$ tilde(nu)_i = nu_(upright("Cs")) frac(q_i, q_(upright("Cs"))) (1 + lambda frac(55 - Z_i, 54)), wide lambda gt.eq 0, $ <eq:manual2-property-bridge-family>

normalized identically at $""^(133) upright("Cs")$ ($Z = 55$) for every $lambda gt.eq 0$. On the executed hydrogen-isotope histories ($Z_i = 1$), the bounded cadences evaluate to $q_(upright("H")) = 1 slash 3$, $q_(upright("D")) = 1 slash 22$, and $q_(upright("T")) = 1 slash 35$. Because all three isotopes share $Z = 1$, the common factor $(1 + lambda) > 0$ cancels identically in their intra-element ratios:

$ frac(tilde(nu)_(upright("D")), tilde(nu)_(upright("H"))) = frac(q_(upright("D")), q_(upright("H"))) = frac(3, 22), wide frac(tilde(nu)_(upright("T")), tilde(nu)_(upright("H"))) = frac(q_(upright("T")), q_(upright("H"))) = frac(3, 35). $ <eq:manual2-bridge-ratios>

#aod-paragraph[Calibration & Falsification.]
Joining #eqref("eq:manual2-bridge-ratios") post-freeze against the retained unperturbed ground-state hyperfine targets ($""^1 upright("H")$: $1 thin 420 thin 405 thin 751.768(2) thin upright("Hz")$; $""^2 upright("H")$: $327 thin 384 thin 352.5222(17) thin upright("Hz")$; $""^3 upright("H")$: $1 thin 516 thin 701 thin 470.775(7) thin upright("Hz")$ under $Qext$) places $3 slash 22$ and $3 slash 35$ strictly outside the retrospective source uncertainty envelopes for every $lambda gt.eq 0$. That discrepancy falsifies the stipulated common-gain bridge family #eqref("eq:manual2-property-bridge-family") under its declared diagnostic criterion without mutating native histories, claiming a completed atomic observation law, or rejecting distinct coupled #box[A$Omega$D] state models. Any charge substitution, altered transition endpoint, stripped source qualification, or target-induced rewrite of frozen native outputs likewise falsifies #eqref("eq:manual2-property-identity").


== Nucleon $alpha$-Grouping Bookkeeping and Finite Survival Framing <manual2:isotope-grouping-survival>

#aod-paragraph[Setup & Derivation.]
For any nuclide inventory $(Z, N)$ with $A = Z + N$, formal nucleon $alpha$-pair bookkeeping defines the exact integer coordinates

$ q = min(floor.l Z slash 2 floor.r, floor.l N slash 2 floor.r), wide r_p = Z - 2 q, wide r_n = N - 2 q, wide A = 4 q + r_p + r_n. $ <eq:manual2-isotope-grouping>

Identifying $q$ with a physical internal $alpha$-cluster or decay hazard requires an additional dynamical construction beyond #eqref("eq:manual2-isotope-grouping") (`HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS`; $""^(56) upright("Fe")$ versus $""^(62) upright("Ni")$ remains an explicit binding-energy control, and $brace.l ""^(289) upright("Fl"), ""^(294) upright("Og"), ""^(298) upright("Fl") brace.r$ is a comparison set rather than a decay chain).

Within a declared finite $Qfour$ scope (#mainequation("main:eq:admitted-kernel"), #mainequation("main:eq:sadar-orientation-antisymmetry"), #mainequation("main:eq:shedding-excess"), #mainequation("main:eq:m3-finite-law")), pairing the retained square return paths $gamma_+ = (0000, 1000, 1001, 0001, 0000)$ and $gamma_- = (0000, 0100, 0101, 0001, 0000)$ with excess $X_h = max(0, abs(R_h) - C)$ and step kernel $(P_+(h), P_-(h), P_(upright("exit"))(h)) = (1, 1, lambda X_h) slash (2 + lambda X_h)$ ($R_(h sigma) = R_h + sigma$, $sigma in brace.l -1, +1 brace.r$) propagates exact prefix probabilities $S(c) = sum_(h upright(" retained after ") c) mu_h$ without exponential assumptions. At $(R_(diameter), C, lambda) = (0, 1, 1)$ across $255$ unmerged prefixes, exact propagation yields

$ (S(0), dots.h, S(8)) = (1, 1, 1, frac(5, 6), frac(3, 4), frac(3, 5), frac(19, 36), frac(703, 1680), frac(211, 576)), $ <eq:manual2-survival-results>

crossing $S(c) lt.eq 1 slash 2$ on the discrete reference-return interval $(6, 7]$ (shifting to $(4, 5]$ at $lambda = 2$, $(2, 3]$ at $C = 0$, and remaining $S(c) = 1$ through $c = 8$ when response commits freeze at $c = 2$).

#aod-paragraph[Specialization & Falsification.]
An identity-insensitive surrogate state paired with a shared clock predicts unit half-life ratios ($1$), which is excluded by retrospective superheavy source-envelope intervals ($""^(294) upright("Og") slash ""^(290) upright("Lv")$: central $29 slash 415 in [2 slash 59, 51 slash 320]$; $""^(290) upright("Lv") slash ""^(286) upright("Fl")$: $1 slash 20 in [16 slash 515, 59 slash 695]$; $""^(293) upright("Lv") slash ""^(289) upright("Fl")$: $19 slash 480 in [17 slash 800, 79 slash 950]$). Separately, the two retained $""^(290) upright("Lv")$ implantation-to-#box[$alpha$-decay] detector intervals ($5.66 thin upright("ms") = 283 slash 50 thin 000 thin upright("s")$ and $17.3 thin upright("ms") = 173 slash 10 thin 000 thin upright("s")$) are individual post-implantation waiting delays, strictly distinct from formation duration and ensemble $T_(1 slash 2)$, while a nominal $125 thin upright("MS/s")$ digitizer rating supplies no calibrated timestamp uncertainty. Equating a single detector interval to an ensemble median $c_(1 slash 2)$ or treating observational `stbl` tokens as measured infinite lifetimes falsifies this framing.


== Coupled Bare and Neutral H/D/T and $Z = 1 dots.h 3$ Pilots <manual2:coupled-preparation-pilots>

#aod-paragraph[Setup.]
To test how adding bound $1":"2$ carriers alters finite trajectories under identical recurrence rules before any empirical target is read, execute one inner round and one outer return at seed `20261111` on bare ($E = 0$) and neutral ($E = Z$) constituent rings of inventory $(Z, A - Z, E)$, outward support $B = 30 Z + 68(A - Z) + 4 E$, and structural duration $R D = 2 B + 1$ (#mainequation("main:eq:b-scoped-divergence"), #mainequation("main:eq:relational-time"), #mainequation("main:eq:m3-finite-law")). Multi-center shared-$1":"2$ covalent and heteronuclear diatomic systems (`H_2`, `HD`, `LiH`) lie strictly outside single-center *Elementary Matter 1–118* and belong to downstream *Matter II — Molecular*.

#aod-paragraph[Derivation & Specialization.]
Across every coupled pilot, signed current $J$ sums post-formation oriented contacts, $C$ sums their absolute burdens, $n_i$ counts newly executed inner reclosures, $n_c$ counts committed inner contacts, $k_o$ records the outer commit cut, and whole-ring node divergence sums identically to zero ($sum_v op("div")(v) = 0$) without erasing nonzero channel divergences (for `T-neutral`, node divergences $(-70, -76, 137, 9)$ sum to $0$ while $J = 189 eq.not C = 207$). #tabref("tab:manual2-coupled-pilots") reports the six `H / D / T` bare/neutral single-run histories alongside their exact 1-round path-enumerated finite laws (where path probabilities sum to $1$ and $bb(E)[J] = 0$ in every row, while $n_r = 1$ leaves local cadence undefined on `H` and evaluates to $1 slash 7$ on `D` and $1 slash 10$ on `T`).

#figure(
  kind: table, [
#manual2-booktabs-table(
  columns: (0.95fr, 0.44fr, 0.48fr, 0.36fr, 0.40fr, 0.62fr, 0.44fr, 0.44fr, 0.44fr, 0.62fr, 0.92fr, 0.40fr, 0.68fr),
  align: (left, right, right, right, right, right, right, right, right, right, center, right, center),
  size: 6.4pt,
  inset: (x: 1.7pt, y: 2.1pt),
  headers: (
    [Preparation], [$B$], [$R D$], [$n_i$], [$n_c$], [$k_o$], [$J$], [$C$], [Paths], [$op("Var")(J)$], [Window $[k_0, k_o]$], [$n_r$], [Cadence],
  ),
  rows: (
    ([`H` bare], [30], [61], [1], [0], [4910], [0], [0], [2], [0], [$[1125, 4910]$], [1], [undefined]),
    ([`H` neutral], [34], [69], [2], [6], [5689], [9], [9], [4], [81], [$[1285, 5689]$], [1], [undefined]),
    ([`D` bare], [98], [197], [2], [6], [29261], [61], [61], [4], [3721], [$[1797, 29261]$], [7], [$1 slash 7$]),
    ([`D` neutral], [102], [205], [3], [9], [29305], [70], [70], [8], [3802], [$[1833, 29305]$], [7], [$1 slash 7$]),
    ([`T` bare], [166], [333], [3], [9], [40357], [198], [198], [8], [22490], [$[2345, 40357]$], [10], [$1 slash 10$]),
    ([`T` neutral], [170], [341], [4], [12], [40401], [189], [207], [16], [22571], [$[2381, 40401]$], [10], [$1 slash 10$]),
  ),
)
  ],
  caption: [Coupled `H / D / T` bare ($E = 0$) and neutral ($E = 1$) 1-round histories (seed `20261111`) and complete path-enumerated finite laws ($bb(E)[J] = 0$, $sum_v op("div")(v) = 0$).],
) <tab:manual2-coupled-pilots>

#block(breakable: false)[
  #aod-paragraph[CICode worked example. Signed current in one prepared round.]
  Use the three neutral isotope preparations and the seed-20261111 orientation prefixes from #tabref("tab:manual2-coupled-pilots"). Observe oriented contacts from the end of formation through the first outer commit. Sum the signed contributions for $J$ and their magnitudes for $C$.

  #let listing(file) = block(inset: (left: 0.7em), above: 0.35em, below: 0.65em)[
    #set par(justify: false, leading: 0.38em)
    #show raw: set text(size: 8.6pt)
    #raw(read("/manual2/cicode/coupled/" + file).trim(at: end), block: true)
  ]
  *Structured English*
  #listing("example.ci")
  *Generated D.E.C.*
  #listing("example.dec")
  *Native output*
  #listing("expected.stdout")

  For tritium under the single seed-`20261111` prefix (`---+`) over $(2381, 40401]$, the realized single-preparation signed sum is $+189$ and the realized absolute burden is $207$. Replacing the signed field with the burden field passes the protium and deuterium rows and fails the tritium row. Joining that one-round tritium preparation by observable ($J$) and window to the independent $16$-path sign-ensemble comparison (#raw("current/3H") in #raw("markov_isotope_parity_witness.json")) separates the single-path realization ($J = +189$, $C = 207$) from the finite-model probability law: across all $2^4 = 16$ sign histories, $J$ takes the eight exact values $brace.l -207, -189, -85, -67, +67, +85, +189, +207 brace.r$, each with multiplicity $2$ and exact finite-model probability $1 slash 8$ ($bb(E)[J] = 0$, $op("Var")(J) = 22 thin 571$). The reader can inspect the prepared inputs and both observed fields in #raw("manual_two_view.dec") and replay both the production Rust #raw("cicode compile ... --compact --target dec-native-manual") / #raw("cicode jit") commands and the standalone self-hosted #raw("dec build") plus burden-versus-signed negative-control check in #raw("manual2/cicode/coupled/README.md").
] <manual2:worked-cicode-isotope-current>

#block(breakable: true)[
  #aod-paragraph[CICode shared Main declaration import. Native relational cadence (`aod.main.cadence_ratio`).]
  Importing the pinned Main declaration #raw("aod.main.cadence_ratio") (#raw("cicode/main/relational_cadence.ci"), declaration SHA-256 #raw("ecfa278a..."), bound to #mainequation("main:eq:coupling-trace"), #mainequation("main:eq:wavelet-overlap-dedup"), #mainequation("main:eq:cadence-ratio"), and #mainequation("main:eq:wavelet-reference-timing")) onto the same neutral one-round `H / D / T` preparations binds identity-bearing reference returns and outer pair contacts while verifying passive observer-on/off commitment parity (`observer = 1` versus `observer = 0` in #raw("manual_two_cadence_adapter.dec")).

  #let cadence-listing(file, sz: 7.0pt) = block(inset: (left: 0.7em), above: 0.32em, below: 0.58em)[
    #set par(justify: false, leading: 0.36em)
    #show raw: set text(size: sz)
    #raw(read("/manual2/cicode/cadence/" + file).trim(at: end), block: true)
  ]
  *Imported declaration consumer (`cadence_import.ci`)*
  #cadence-listing("cadence_import.ci", sz: 6.8pt)
  *Generated D.E.C. (`cadence_import.dec`)*
  #cadence-listing("cadence_import.dec", sz: 6.8pt)
  *Native output & hostile controls (`expected.stdout`)*
  #cadence-listing("expected.stdout", sz: 6.2pt)

  Protium (`H`, $A = 1$) records $6$ inner contacts ($J = +9$, $C = 9$) but only $1$ outer/reference contact across $(1285, 5689]$, leaving relational cadence `unavailable` (`cadence null`, native storage slot `0`), whereas deuterium (`D`, $A = 2$) and tritium (`T`, $A = 3$) certify $7$ and $10$ repeated outer contacts and evaluate to $1 slash 7$ and $1 slash 10$. Spoofing `H`'s $6$ inner contacts onto the outer channel (`swap_h_inner_outer_contacts`), stripping its unavailable flag (`strip_h_unavailable_flag`), or shifting the reference window to $(5700, 6000]$ (`altered_reference_window`) each fail closed (#raw("manual2/cicode/cadence/README.md"))\; raw formation and SI Hz comparisons require separate observation witnesses.
] <manual2:worked-cicode-cadence-import>

Extending `H` neutral to a second coupled round enumerates $16$ exact paths under #mainequation("main:eq:m3-finite-law") with

$ bb(E)[J] &= 0, wide bb(E)[C] = 18, wide bb(E)[k_o] = frac(20593, 2), \
  op("Var")(J) &= 162, wide op("Var")(k_o) = frac(301401, 4), wide op("Cov")(J, k_o) = frac(4941, 2), $ <eq:manual2-h-neutral-2round>

proving that shared current and timing histories cannot be factored into independent marginals. Here $k_o = (c_(upright("fin")) + 1) + R D$ is a derived stopping cut rather than an independently witnessed outer closure, and seed `20261111` replays frozen orientation strings from producer commit `dc1a434c`. Along a matched fixed orientation path after a common first round, `H` neutral commits at $k_o = 10 thin 571$ (path mass $5 slash 44$) with feedback active versus $k_o = 9 thin 473$ (path mass $1 slash 16$) with feedback disabled; in the executable paired cancellation control (`++--` $arrow.r$ `++--++`, $J = 0, C = 18$, $k_o^((2)) = 10 thin 022$, compatible-support retention $9$, cancelled export $9$), retained current shifts the Round-3 $3":"3$ orientation kernel from $(1 slash 2, 1 slash 2)$ to $(10 slash 11, 1 slash 11)$, inner $3":"3$ return from $14 thin 222$ to $14 thin 771$, and scheduled outer return by $+ 549 = 61 times 9$ from $14 thin 355$ to $14 thin 904$.

Across the 118-element reference extension ($236$ bare/neutral preparation slots), #tabref("tab:manual2-z1-z3-pilots") records the executed first tranche at $Z = 1, 2, 3$ (`H-1`, `He-4`, `Li-7` bare and neutral; $230$ slots remain prepared and $0$ slots are miscounted as physical Hz predictions).

#figure(
  kind: table, [
#manual2-booktabs-table(
  columns: (0.98fr, 0.42fr, 0.44fr, 0.44fr, 0.48fr, 0.52fr, 0.42fr, 0.44fr, 0.64fr, 0.48fr, 0.48fr, 0.52fr, 0.66fr),
  align: (left, right, right, right, right, right, right, right, right, right, right, right, center),
  size: 6.4pt,
  inset: (x: 1.7pt, y: 2.1pt),
  headers: (
    [Slot ID], [$Z$], [$A$], [$E$], [$B$], [$R D$], [$n_i$], [$n_c$], [$k_o$], [$J$], [$C$], [$Sigma op("div")$], [Cadence],
  ),
  rows: (
    ([`H-1` bare], [1], [1], [0], [30], [61], [1], [0], [4910], [0], [0], [0], [undefined]),
    ([`H-1` neutral], [1], [1], [1], [34], [69], [2], [6], [5689], [9], [9], [0], [undefined]),
    ([`He-4` bare], [2], [4], [0], [196], [393], [4], [12], [40661], [198], [198], [0], [$1 slash 10$]),
    ([`He-4` neutral], [2], [4], [2], [204], [409], [6], [18], [40749], [268], [268], [0], [$1 slash 10$]),
    ([`Li-7` bare], [3], [7], [0], [362], [725], [7], [21], [42333], [−76], [198], [0], [$1 slash 10$]),
    ([`Li-7` neutral], [3], [7], [3], [374], [749], [10], [30], [42465], [−24], [268], [0], [$1 slash 10$]),
  ),
)
  ],
  caption: [First executed tranche ($Z = 1 dots.h 3$) of the 236-slot bare/neutral reference preparation matrix at seed `20261111`; diatomic molecules (`H_2`, `HD`, `LiH`) belong strictly to *Matter II — Molecular*.],
) <tab:manual2-z1-z3-pilots>


== Neutral Hydrogen Application Controls, Observation Maps, and Molecular Handoff <manual2:hydrogen-applications>

#aod-paragraph[Setup.]
Neutral species-count preparations $(1, 0, 1)$, $(1, 1, 1)$, and $(1, 2, 1)$ separate three duration classes without conflation: core `RC-049` durations ($61$, $99$, and conditional $167 slash 168$ with $0_H$ chiral-flip contrasts $549 slash 1820$, $11 slash 60$, and $1503 slash 13 thin 904$ or $336 slash 3127$), outer coupled structural durations ($69, 205, 341$), and external SI durations (#mainequation("main:eq:m3-observation-map"), #mainequation("main:eq:m3-conditional-si-anchor")). Because an unparameterized incoming-edge driver for free-running atomic recurrence is not yet bound (`unparameterized_raw_atomic_driver_missing`), `manual2/dec/08_hydrogen_chamber_elements_and_metrology.dec` executes the swapped $(3":"3, 1":"2)$ binary-chiral chamber (`DeclaredSandboxNotS3Authenticated`) alongside the coupled `H / D / T` and $Z = 1 dots.h 3$ constituent lineages (`H1-inst-alpha`, `H1-inst-beta`, `D2-inst-alpha`, `He4-inst-alpha`, `Li7-inst-alpha`) exported for downstream *Matter II — Molecular* contact tests.

#aod-paragraph[Derivation & Specialization.]
Across Open ($4$ and $24$ ticks) and Reflective ($48$ ticks) cavities, `run_chamber_committed_edges` with passive sensor tracing enabled versus disabled emits byte-for-byte identical committed-edge streams (#figref("fig:manual2-hydrogen-applications")). Stopping at $t = 4$ records the mandatory $0_H$ chiral lane flips ($+1 arrow.r -1$ and $-1 arrow.r +1$) with right-censored first-passage waits ($0$ returns); at Open cut $t = 24$, Carrier $2$ ($1":"2":"6$) certifies a single $Qfour$ origin return at $t = 21$ (leaving inter-return cadence `null` under `single_return_in_window` and Carrier $1$ right-censored), while swapping $(3":"3, 1":"2)$ seatings preserves the projected edge stream (`bd6b53d6...`) yet separates complete internal pressure digests (`98019625432846622` versus `655664493595914174`). Extending to Reflective $t = 48$ certifies three outer bips ($t = 21, 37, 40$), separating Carrier $2$'s first-passage wait ($21$ ticks) from its observed inter-return interval ($40 - 21 = 19$ ticks).

#figure(
  kind: image, [
#include "../figures/fig_07_hydrogen_applications_and_ensemble.typ"
  ],
  caption: [Neutral hydrogen swapped $(3":"3, 1":"2)$ chamber before/contact/after history (`TR-CH-01..10`, `WAIT-CH-01..05`) and exact 2-round $(J, k_o)$ joint ensemble (`ENS-1H2R-01..04`) with Round-3 paired-cancellation shift $14 thin 355 arrow.r 14 thin 904$ (`TR-PC-01..04`).],
) <fig:manual2-hydrogen-applications>

#aod-paragraph[Calibration & Falsification.]
Under #mainequation("main:eq:m3-conditional-si-anchor") and #mainequation("main:eq:m3-linear-covariance"), the synthetic arithmetic covariance control ($A = 3$, $R = 2$ cycles, $F = 100 thin upright("Hz")$, $M = 149 thin upright("Hz")$, $op("Var")(F) = op("Var")(M) = 1 thin upright("Hz")^2$, $op("Cov")(F, M) = 1 slash 2 thin upright("Hz")^2$) evaluates to $f = 150 thin upright("Hz")$, signed residual $d = + 1 thin upright("Hz")$, and variance $7 slash 4 thin upright("Hz")^2$ versus $13 slash 4 thin upright("Hz")^2$ under independent $F, M$, while rejecting $op("Cov")(F, M)^2 > op("Var")(F) op("Var")(M)$ (`nc07`) and withholding $R lt.eq 0$ or unmatched state endpoints. Freezing native SHA-256 digests prior to reading `hyperfine_target_inventory.json` and `dt_external_transitions.json` keeps Hellwig $""^1 upright("H")$ ($1 thin 420 thin 405 thin 751.768(2) thin upright("Hz")$), BIPM / NIST-F2 $""^(133) upright("Cs")$ ($9 thin 192 thin 631 thin 770 thin upright("Hz")$ exact SI definition versus nonzero fountain realization uncertainty), Wineland–Ramsey $""^2 upright("H")$ (shared $""^1 upright("H")$ reference), and two-tier Mathur / Kramida $""^3 upright("H")$ strictly withheld (`signed_residual: null`, `standard_uncertainty: null`, `spin_multiplet_and_apparatus_gain_map_unbound`) under permanent `S3` quarantine (#secref("manual2:registry")). Any observer-induced trajectory mutation, non-zero ring divergence sum, target substitution into native inputs, or fabricated numerical Hz residual falsifies this section.

#aod-provenance[#mainequation("main:eq:admitted-kernel")\; #mainequation("main:eq:coupling-trace")\; #mainequation("main:eq:wavelet-overlap-dedup")\; #mainequation("main:eq:cadence-ratio")\; #mainequation("main:eq:relational-time")\; #mainequation("main:eq:wavelet-reference-timing")\; #mainequation("main:eq:b-scoped-divergence")\; #mainequation("main:eq:sadar-orientation-antisymmetry")\; #mainequation("main:eq:shedding-excess")\; #mainsection("main:prop:m3-finite-law")\; #mainequation("main:eq:m3-finite-law")\; #mainequation("main:eq:m3-linear-covariance")\; #mainequation("main:eq:m3-observation-map")\; #mainequation("main:eq:m3-conditional-si-anchor")\; #mainsection("main:prop:m3-atomic-gain").]

#aod-literature-note[SI $""^(133) upright("Cs")$ standard and NIST-F2 fountain: BIPM #aod-cite("bipm-second")\; Heavner et al. #aod-cite("heavner-nist-f2-2014"). Hydrogen-isotope hyperfine measurements and evaluations: Hellwig et al. #aod-cite("hellwig1970")\; Wineland and Ramsey #aod-cite("wineland1972")\; Mathur et al. #aod-cite("mathur1967")\; Kramida #aod-cite("kramida2010"). Atomic spectral compilations: Kramida et al. #aod-cite("nist-asd"). Nuclear masses, covariances, and half-lives: Huang et al. #aod-cite("iupac-ame-i")\; Wang et al. #aod-cite("isotopes-ame2020")\; Kondev et al. #aod-cite("isotopes-nubase2020")\; NNDC ENSDF #aod-cite("isotopes-ensdf"). Superheavy $""^(290) upright("Lv")$ event chains: Gates et al. #aod-cite("gates-lv-2024").]
