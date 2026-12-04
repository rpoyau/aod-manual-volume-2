# Alpha↔Omega Dynamics (AΩD) — Manual Volume II: Elementary Matter 1–118

Downstream Typst-first sector execution package of **Alpha↔Omega Dynamics (`rpoyau/aod@d88254ac6f879b5d32fd695db3f0ef14fbec0f6a`, DOI: `10.5281/zenodo.23426642`)** and **Axiomatic Fundamentalism Calculus (`rpoyau/afc`, DOI: `10.5281/zenodo.17795590`)**, verified end-to-end by the self-hosted sole-primitive `num` **`dec`** compiler (`dec/src/dec.dec`, cold-start bootstrapped from `rpoyau/aod-dec@539e4dce1eaa2cd974ec277a186f02bebf9ec4ee`) with **zero Rust crates** and **zero Python scientific engines**.

Evaluates the complete discrete elemental spine $Z = 1 \dots 118$ from integer curling-curl carrier inventories $(n_{33}, n_{34}, n_{12})$, single-hinge reflection durations $RD^{(1)} = (61, 137, 9)$, 3-channel chiral parity splits, Main's Coord-0 $\Gamma_m = m(m+1)-6$ enclosure stack paired with `Choice M1-Shell` ($2n^2$ harmonic sub-enclosures & active $118$-seat period closures), state-resolved catalog join gates and coupled `H / D / T` & $Z = 1 \dots 3$ bare/neutral pilots, 23 heavy/actinide/superheavy multi-gate Fractal Field Ring Gate (FRG) & single-edge operativity ($\operatorname{Op}_{e^*} = 1$) configurations, 5 coupled heavy preparations, 12-nuclide `AME2020` $(10^{-9}\,\mathrm{u})^2$ covariance gates, and quarantined external `AME2020`, `NUBASE2020`, `BIPM`, `NIST`, `Banerjee`, `Moscatelli`, and `Kondev` targets under $\mathsf{Q}_{\mathrm{ext}}(\nu; \mathcal{T})$.

## Repository Architecture

```text
aod-manual-volume-2/
├── typst/
│   ├── main.typ, preamble.typ, sections/, appendices/, lib/   # Frozen paired AΩD Main (SHA-256 locked)
│   └── manual2/                                               # Manual Volume II Typst manuscript
│       ├── main.typ                                           # Root Manual II publication driver
│       ├── preamble.typ                                       # Imports aod_schema.typ + live CSV/JSON table helpers
│       ├── sections/                                          # §§1–9 General Mechanics Corollary Block sections
│       ├── figures/                                           # 5 pure-vector, zero-raster live-CSV/JSON figures
│       └── appendices/                                        # App. A (Self-hosted dec), App. B (Q_ext), App. C (118 manifest)
├── dec/                                                       # Frozen paired self-hosted pure-num `dec` compiler & tools
│   ├── BOOTSTRAP_SEED.json & bootstrap.sh                     # POSIX `stage2 == stage3` fixed-point verifier
│   ├── src/dec.dec                                            # Self-hosted x86_64-linux static ELF64 `dec` compiler
│   ├── stdlib/*.dec                                           # 11 pure-num standard library modules
│   └── tools/dec_{fmt,audit,audit_pdf}.dec                    # Formatter, 6-hook firewall auditor, & zero-raster PDF auditor
├── manual2/
│   ├── refs.bib                                               # Quarantined external bibliography (18 entries)
│   ├── evidence/foundation_binding.json                       # 78 frozen upstream Main & dec/ file SHA-256 locks
│   ├── dec/                                                   # Pure-num `manual2-engine` (`cli.dec`), `01..06_*.dec`, `nc01..nc05`
│   └── data/
│       ├── m1/                                                # 12 live CSVs, `heavy_metals/*.json`, & `matter1_engine_report.json`
│       └── qext/                                              # Quarantined AME2020/NUBASE2020/BIPM CSVs & raw snapshots
├── scripts/                                                   # Paired Typst builder & upstream SHA-256 foundation guard
└── tests/                                                     # Typst handoff QA, pure-num `manual2-engine`, & Q_ext pytest suite
```

## Quick Verification & Build

See [`BUILD.md`](BUILD.md) for full details including cold-start Stage-0 seed emission. From the repository root:

```bash
# 1. Verify 78 frozen upstream Main & dec/ file SHA-256 locks
python3 scripts/verify_foundation_binding.py --check

# 2. Bootstrap self-hosted static ELF64 `dec` (`stage2 == stage3`) and build tools + `manual2-engine`
./dec/bootstrap.sh /tmp/dec-seed-linux-x86_64 _build/bin/dec
_build/bin/dec build dec/tools/dec_fmt.dec -o _build/bin/dec_fmt
_build/bin/dec build dec/tools/dec_audit.dec -o _build/bin/dec_audit
_build/bin/dec build dec/tools/dec_audit_pdf.dec -o _build/bin/dec_audit_pdf
_build/bin/dec build manual2/dec/cli.dec -o _build/bin/manual2-engine

# 3. Audit `strict_num` / `pure_math` surface firewalls and verify double-run `manual2-engine` determinism
_build/bin/dec_fmt check manual2/dec/*.dec
for f in manual2/dec/*.dec; do _build/bin/dec_audit "$f" strict_num; done
_build/bin/dec_audit manual2/dec/roster_1_118.dec pure_math
_build/bin/dec_audit manual2/dec/calculus.dec pure_math
_build/bin/manual2-engine --check-data --verify-fixtures --check-zero-float --stage2-bin _build/bin/dec --work-dir _build/m2/work1 --report _build/m2/run1.json
_build/bin/manual2-engine --check-data --verify-fixtures --check-zero-float --stage2-bin _build/bin/dec --work-dir _build/m2/work2 --report _build/m2/run2.json
cmp _build/m2/run1.json _build/m2/run2.json

# 4. Build deterministic paired PDFs and certify zero-raster `manual2.pdf`
python3 scripts/build_manual2_publication.py --outdir _build/pub
_build/bin/dec_audit_pdf _build/pub/manual2.pdf

# 5. Run full pytest + Typst QA handoff suite (normal & -O)
python3 tests/qa_typst_handoff.py --root . --require-typst --json
python3 -m pytest -q -o python_files="test_*.py *_test.py qa_*.py"
python3 -O -m pytest -q -o python_files="test_*.py *_test.py qa_*.py"
```
