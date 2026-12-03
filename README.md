# Alpha↔Omega Dynamics (AΩD) — Manual Volume II: Elementary Matter 1–118

Downstream Typst-first sector execution package of **Alpha↔Omega Dynamics (`rpoyau/aod@793df4a3c78e2c72315840f44582f1b19f918bb2`, DOI: `10.5281/zenodo.23426642`)** and **Axiomatic Fundamentalism Calculus (`rpoyau/afc`, DOI: `10.5281/zenodo.17795590`)**.

Evaluates the complete discrete elemental spine $Z = 1 \dots 118$ from integer curling-curl carrier inventories $(n_{33}, n_{34}, n_{12})$, single-hinge reflection durations $RD^{(1)} = (61, 137, 9)$, 3-channel chiral parity splits, Main's Coord-0 $\Gamma_m = m(m+1)-6$ enclosure stack paired with `Choice M1-Shell` ($2n^2$ harmonic sub-enclosures & active $118$-seat period closures), and `RC-052` multi-shell Fractal Field Ring Gate (FRG) / Awareness screening before joining quarantined external `AME2020`, `NUBASE2020`, `BIPM`, and `NIST` targets under $\mathsf{Q}_{\mathrm{ext}}(\nu; \mathcal{T})$.

## Repository Architecture

```text
aod-manual-volume-2/
├── typst/
│   ├── main.typ, preamble.typ, sections/, appendices/, lib/   # Frozen paired AΩD Main (SHA-256 locked)
│   └── manual2/                                               # Manual Volume II Typst manuscript
│       ├── main.typ                                           # Root Manual II publication driver (21 pages)
│       ├── preamble.typ                                       # Imports aod_schema.typ + #manual2-csv-table + #aod-choice
│       ├── sections/                                          # §§1–7 General Mechanics Corollary Block sections
│       ├── figures/                                           # 4 pure-vector, zero-raster live-CSV figures
│       └── appendices/                                        # App. A (Dec/Rust), App. B (Q_ext), App. C (118-row manifest)
├── manual2/
│   ├── refs.bib                                               # Quarantined external bibliography (15 entries)
│   ├── evidence/foundation_binding.json                       # 60 frozen Main file SHA-256 locks
│   ├── engine/                                                # Zero-float Stage 2 Python exact-rational engine
│   ├── dec/                                                   # 4 Pure-Wave v3 .dec fixtures + golden .stdout files
│   └── data/
│       ├── m1/                                                # 12 deterministic live CSVs + matter1_engine_report.json
│       └── qext/                                              # Quarantined AME2020/NUBASE2020/BIPM CSVs & raw snapshots
├── crates/aod-matter1/                                        # Zero-float, #![forbid(unsafe_code)] Stage 4 Rust verifier
├── scripts/                                                   # Paired Typst builder, foundation guard, & Dec verifier
└── tests/                                                     # Typst handoff QA, S2/S4 parity, & Q_ext firewall pytest suite
```

## Quick Verification & Build

See [`BUILD.md`](BUILD.md) for full details. From the repository root:

```bash
# 1. Verify frozen Main SHA-256 binding
python3 scripts/verify_foundation_binding.py --check

# 2. Verify Stage 2 Python zero-float exact engine (normal & -O)
python3 -B manual2/engine/verify_matter1.py --check-data --check-zero-float
python3 -B -O manual2/engine/verify_matter1.py --check-data --check-zero-float

# 3. Verify Stage 4 Rust zero-float exact oracle (debug & release)
CARGO_TARGET_DIR=_build/cargo-target cargo run --manifest-path crates/aod-matter1/Cargo.toml --offline -- --root . --check-zero-float
CARGO_TARGET_DIR=_build/cargo-target cargo run --release --manifest-path crates/aod-matter1/Cargo.toml --offline -- --root . --check-zero-float

# 4. Verify Pure-Wave v3 .dec fixtures (static + aodc when installed)
python3 scripts/verify_dec_fixtures.py

# 5. Build deterministic paired PDFs (build/main.pdf & build/manual2.pdf) with Typst 0.15.1
python3 scripts/build_manual2_publication.py --outdir build

# 6. Run full pytest + Typst QA handoff suite (normal & -O)
python3 -m pytest -q -o python_files="test_*.py *_test.py qa_*.py"
python3 -O -m pytest -q -o python_files="test_*.py *_test.py qa_*.py"
```
