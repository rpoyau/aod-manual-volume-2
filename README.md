# Alpha↔Omega Dynamics (AΩD) — Manual Volume II: Elementary Matter 1–118

Downstream Typst-first sector execution package of **Alpha↔Omega Dynamics (`rpoyau/aod@f16ab2b957bb45ad4f162ddfa889a8df19b46641`, DOI: `10.5281/zenodo.23426642`)** and **Axiomatic Fundamentalism Calculus (`rpoyau/afc`, DOI: `10.5281/zenodo.17795590`)**, verified end-to-end by the upstream self-hosted sole-primitive `num` **`dec`** compiler (`$AOD_ROOT/dec/src/dec.dec`, cold-start bootstrapped from `rpoyau/aod-dec@f8a01dd9e990ddb3d8339914828467b16ff2b46f`) with **zero duplicate local `dec/` copy**, **zero Rust crates**, and **zero Python scientific engines**.

Evaluates the complete discrete elemental spine $Z = 1 \dots 118$ from integer curling-curl carrier inventories $(n_{33}, n_{34}, n_{12})$ and lossless `a;b;c:L` count-compression shorthand, single-hinge reflection durations $RD^{(1)} = (61, 137, 9)$, 3-channel chiral parity splits, Main's Coord-0 $\Gamma_m = m(m+1)-6$ enclosure stack paired with `Choice M1-Shell` ($2n^2$ harmonic sub-enclosures & active $118$-seat period closures), the 15-rung single-center ($n_F = 1$) contact-fusion ladder (`F01..F15`) and $\Gamma_m$ exoshedding lifts, state-resolved catalog join gates, $Q_4$ square-path finite survival prefixes, coupled `H / D / T` & $Z = 1 \dots 3$ bare/neutral pilots, CICode one-round current & shared Main `aod.main.cadence_ratio` consumers, 23 heavy/actinide/superheavy multi-gate Fractal Field Ring Gate (FRG) & single-edge operativity ($\operatorname{Op}_{e^*} = 1$) configurations, 5 coupled heavy preparations, 12-nuclide `AME2020` $(10^{-9}\,\mathrm{u})^2$ covariance gates, and quarantined external `AME2020`, `NUBASE2020`, `BIPM`, `NIST`, `Banerjee`, `Moscatelli`, and `Kondev` targets under $\mathsf{Q}_{\mathrm{ext}}(\nu; \mathcal{T})$.

## Repository Architecture

```text
aod-manual-volume-2/
├── cicode/main/                                               # Frozen Main relational_cadence.ci & .declaration.json
├── typst/
│   ├── main.typ, preamble.typ, sections/, appendices/, lib/   # Frozen paired AΩD Main (60 files SHA-256 locked)
│   └── manual2/                                               # Manual Volume II Typst manuscript
│       ├── main.typ                                           # Root Manual II publication driver
│       ├── preamble.typ                                       # Imports aod_schema.typ + live CSV/JSON table helpers
│       ├── sections/                                          # §§1–10 General Mechanics Corollary Block sections
│       ├── figures/                                           # 7 pure-vector, zero-raster live-CSV/JSON figures
│       └── appendices/                                        # App. A (Self-hosted dec), App. B (Q_ext), App. C (118 manifest)
├── manual2/
│   ├── refs.bib                                               # Quarantined external bibliography (18 entries)
│   ├── cicode/                                                # Coupled current & shared Main cadence CICode/D.E.C. consumers
│   ├── evidence/foundation_binding.json                       # SHA-256 locks for 60 Main files, Main declarations & `rpoyau/aod/dec/`
│   ├── dec/                                                   # 19 pure-num `.dec` files (`cli.dec`, `01..08_*.dec`, `nc01..nc07_*.dec`)
│   └── data/
│       ├── m1/                                                # 13 live CSVs, `applications/*`, `heavy_metals/*.json`, & `matter1_engine_report.json`
│       └── qext/                                              # Quarantined AME2020/NUBASE2020/BIPM CSVs & raw snapshots
├── scripts/                                                   # Paired Typst builder, cohort/Markov verifiers & upstream SHA-256 guard
└── tests/                                                     # Typst handoff QA, pure-num `manual2-engine`, CICode & Q_ext pytest suite
```

## Quick Verification & Build

Set `AOD_ROOT=/path/to/aod` pointing to an upstream `rpoyau/aod` checkout (defaulting to `../aod` or `/tmp/aod-upstream`). See [`BUILD.md`](BUILD.md) for full details including cold-start Stage-0 seed emission:

```bash
export AOD_ROOT=/path/to/aod

# 1. Verify 60 frozen paired Main files, Main CICode declarations & upstream rpoyau/aod dec/ SHA-256 locks
python3 scripts/verify_foundation_binding.py --check --aod-root "$AOD_ROOT" --require-aod-root

# 2. Bootstrap self-hosted static ELF64 `dec` (`stage2 == stage3`) and build tools + `manual2-engine`
"$AOD_ROOT/dec/bootstrap.sh" /tmp/dec-seed-linux-x86_64 _build/bin/dec
_build/bin/dec build -I "$AOD_ROOT" "$AOD_ROOT/dec/tools/dec_fmt.dec" -o _build/bin/dec_fmt
_build/bin/dec build -I "$AOD_ROOT" "$AOD_ROOT/dec/tools/dec_audit.dec" -o _build/bin/dec_audit
_build/bin/dec build -I "$AOD_ROOT" "$AOD_ROOT/dec/tools/dec_audit_pdf.dec" -o _build/bin/dec_audit_pdf
_build/bin/dec build -I "$AOD_ROOT" manual2/dec/cli.dec -o _build/bin/manual2-engine

# 3. Audit `strict_num` / `pure_math` surface firewalls (all 19 `manual2/dec/*.dec` + 4 `manual2/cicode/**/*.dec` files) and verify double-run determinism
_build/bin/dec_fmt check manual2/dec/*.dec manual2/cicode/coupled/*.dec manual2/cicode/cadence/*.dec
for f in manual2/dec/*.dec manual2/cicode/coupled/*.dec manual2/cicode/cadence/*.dec; do _build/bin/dec_audit "$f" strict_num; done
_build/bin/dec_audit manual2/dec/roster_1_118.dec pure_math
_build/bin/dec_audit manual2/dec/calculus.dec pure_math
_build/bin/manual2-engine --aod-root "$AOD_ROOT" --check-data --verify-fixtures --check-zero-float --stage2-bin _build/bin/dec --work-dir _build/m2/work1 --report _build/m2/run1.json
_build/bin/manual2-engine --aod-root "$AOD_ROOT" --check-data --verify-fixtures --check-zero-float --stage2-bin _build/bin/dec --work-dir _build/m2/work2 --report _build/m2/run2.json
cmp _build/m2/run1.json _build/m2/run2.json

# 4. Build deterministic paired PDFs and certify zero-raster `manual2.pdf`
python3 scripts/build_manual2_publication.py --outdir _build/pub
_build/bin/dec_audit_pdf _build/pub/manual2.pdf

# 5. Run full pytest + Typst QA handoff suite (normal & -O)
python3 tests/qa_typst_handoff.py --root . --require-typst --json
python3 -B -m pytest -q -o python_files="test_*.py *_test.py qa_*.py"
python3 -B -O -m pytest -q -o python_files="test_*.py *_test.py qa_*.py"
```
