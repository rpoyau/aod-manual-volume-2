# Repository Instructions (`rpoyau/aod-manual-volume-2`)

Maintain **Manual Volume II — Elementary Matter 1–118** as a downstream Typst-first execution package paired against frozen **Alpha↔Omega Dynamics (`rpoyau/aod@793df4a3c78e2c72315840f44582f1b19f918bb2`)** and **Declared Edge Computation (`rpoyau/aod-dec@a49c896d7c9defd9279858924971e35d2ff2a3c2`)**.

## Core Firewalls

1. **Frozen Main Guard:** Files listed in `manual2/evidence/foundation_binding.json` (`typst/main.typ`, `typst/preamble.typ`, `typst/lib/*`, `typst/sections/*`, `typst/appendices/*`, `figures_jpg/*`, `refs.bib`, `CANONICAL_VERSION.txt`) are byte-for-byte imports from `rpoyau/aod`. Never edit them locally; run `python3 scripts/verify_foundation_binding.py --check`.
2. **AF & Main/Manual Separation:** Use AF for logical traceability, AFC for declared finite calculations, AOD Main for motif/closure/FRG/Awareness spine, and General Mechanics Corollary Blocks for presentation. Keep downstream modelling choices (`Choice M1-Chain`, `Choice M1-Shell`) explicitly declared in `typst/manual2/` without elevating them to Main ontology.
3. **Zero-Float Native Oracles:** `manual2/engine/*.py`, `crates/aod-matter1/src/*.rs`, and `manual2/dec/*.dec` forbid IEEE-754 floating-point types, literals, and `unsafe` code.
4. **One-Way `Q_ext` Quarantine:** External masses, nuclear binding energies, half-lives, clock frequencies, and spectroscopic subshell tags (`AME2020`, `NUBASE2020`, `BIPM`, `NIST`) reside strictly under `manual2/data/qext/` and `quarantine Q_ext:` sinks, never feeding backward into native carrier seating or FRG residuals. Keep `HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS` and `HOLD_MATTER_I_EXTERNAL_CLOCK_TRANSCRIPTION` explicit.
5. **Git Hygiene:** Never commit `build/`, `_build/`, `target/`, caches, or compiled PDFs/PNGs.

## Required Verification Before Commit / PR

```bash
python3 scripts/verify_foundation_binding.py --check
python3 -B manual2/engine/verify_matter1.py --check-data --check-zero-float
python3 -B -O manual2/engine/verify_matter1.py --check-data --check-zero-float
CARGO_TARGET_DIR=_build/cargo-target cargo run --manifest-path crates/aod-matter1/Cargo.toml --offline -- --root . --check-zero-float
CARGO_TARGET_DIR=_build/cargo-target cargo run --release --manifest-path crates/aod-matter1/Cargo.toml --offline -- --root . --check-zero-float
python3 scripts/verify_dec_fixtures.py
python3 scripts/build_manual2_publication.py --outdir build
python3 -m pytest -q -o python_files="test_*.py *_test.py qa_*.py"
python3 -O -m pytest -q -o python_files="test_*.py *_test.py qa_*.py"
```
