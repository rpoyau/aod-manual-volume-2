# Reproducible Build & Verification Guide (`aod-manual-volume-2`)

## Pinned Toolchain

- **Typst:** `0.15.1` (`typst-x86_64-unknown-linux-musl.tar.xz`, SHA-256: `a6d077d0a95eed5a2eba715b2dae06be954f624ccbf85758a03f389ded33118c`) + `fonts-lmodern`.
- **Python:** Python `3.12+` (`pytest`, `pypdf`; Stage 2 engine uses Python stdlib `fractions.Fraction` only, zero external packages).
- **Rust:** Stable `cargo` / `rustc` (`crates/aod-matter1` uses Rust `std` only, `--offline`, `#![forbid(unsafe_code)]`).
- **Optional Pure-Wave Dec Compiler:** `aodc` from `rpoyau/aod-dec@a49c896` (`AODC_BIN=/path/to/aodc`).

## Regenerating Deterministic CSV Manifests

```bash
python3 -B manual2/engine/verify_matter1.py --write-data
```

## Full Verification Gate

```bash
python3 scripts/verify_foundation_binding.py --check
python3 -B manual2/engine/verify_matter1.py --check-data --check-zero-float --report _build/s2_norm.json
python3 -B -O manual2/engine/verify_matter1.py --check-data --check-zero-float --report _build/s2_opt.json
cmp _build/s2_norm.json _build/s2_opt.json

CARGO_TARGET_DIR=_build/cargo-target cargo run --manifest-path crates/aod-matter1/Cargo.toml --offline -- --root . --check-zero-float --report _build/s4_debug.json
CARGO_TARGET_DIR=_build/cargo-target cargo run --release --manifest-path crates/aod-matter1/Cargo.toml --offline -- --root . --check-zero-float --report _build/s4_release.json
cmp _build/s4_debug.json _build/s4_release.json

python3 scripts/verify_dec_fixtures.py
python3 scripts/build_manual2_publication.py --outdir build
python3 tests/qa_typst_handoff.py --root . --require-typst --json
python3 -m pytest -q -o python_files="test_*.py *_test.py qa_*.py"
python3 -O -m pytest -q -o python_files="test_*.py *_test.py qa_*.py"
```

## Visual PNG Page Rendering (Gitignored)

```bash
MAIN_DIGEST=$(jq -r .main_sources_sha256 typst/lib/main_registry.json)
mkdir -p build/pages
typst compile --root . --format png --ppi 144 \
  --input "expected_main_digest=$MAIN_DIGEST" \
  --input "expected_main_pdf_filename=main.pdf" \
  typst/manual2/main.typ "build/pages/page-{0p}.png"
```
