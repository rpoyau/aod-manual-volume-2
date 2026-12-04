# Reproducible Build & Verification Guide (`aod-manual-volume-2`)

## Pinned Toolchain & Surface Hygiene

- **Typst:** `0.15.1` (`typst-x86_64-unknown-linux-musl.tar.xz`, SHA-256: `a6d077d0a95eed5a2eba715b2dae06be954f624ccbf85758a03f389ded33118c`) + `fonts-lmodern`.
- **Self-Hosted Pure-`num` `dec` Compiler:** `dec/src/dec.dec` (locked to `rpoyau/aod@d88254ac6f879b5d32fd695db3f0ef14fbec0f6a`), cold-start bootstrapped from `rpoyau/aod-dec@539e4dce1eaa2cd974ec277a186f02bebf9ec4ee` (`dec/BOOTSTRAP_SEED.json`) to a static libc-free `x86_64-linux` ELF64 binary with `SHA256(stage2) == SHA256(stage3)`.
- **Zero-Rust / Zero-Python Engine Invariant:** Neither `crates/` nor `manual2/engine/` exists; zero `*.rs` files exist anywhere in the repository, and zero `*.py` files exist under `dec/` or `manual2/`.
- **Python Build/Test Orchestration:** Python `3.12+` (`pytest`, `pypdf`) is used solely for `scripts/verify_foundation_binding.py`, `scripts/build_manual2_publication.py`, and `tests/*.py`.

## 1. Cold-Start Stage-0 Seed Emission & Fixed-Point Bootstrap

```bash
SEED_COMMIT="$(python3 -c 'import json; print(json.load(open("dec/BOOTSTRAP_SEED.json"))["origin_commit"])')"
rm -rf /tmp/aod-dec-seed /tmp/aod-dec-seed-target /tmp/dec-seed-linux-x86_64
git init /tmp/aod-dec-seed
git -C /tmp/aod-dec-seed fetch --depth 1 https://github.com/rpoyau/aod-dec.git "$SEED_COMMIT"
git -C /tmp/aod-dec-seed checkout FETCH_HEAD
CARGO_TARGET_DIR=/tmp/aod-dec-seed-target cargo run --release \
  --manifest-path /tmp/aod-dec-seed/Cargo.toml --offline --locked -- \
  bootstrap-verify --compiler /tmp/aod-dec-seed/self_host/dec_seed.dec \
  --emit-stage2 /tmp/dec-seed-linux-x86_64
rm -rf /tmp/aod-dec-seed /tmp/aod-dec-seed-target

./dec/bootstrap.sh /tmp/dec-seed-linux-x86_64 _build/bin/dec
_build/bin/dec version
```

## 2. Full Verification & Publication Gate

```bash
# Lock check across all 78 frozen upstream Main & dec/ files
python3 scripts/verify_foundation_binding.py --check

# Compile self-hosted tools & pure-num manual2-engine
_build/bin/dec build dec/tools/dec_fmt.dec -o _build/bin/dec_fmt
_build/bin/dec build dec/tools/dec_audit.dec -o _build/bin/dec_audit
_build/bin/dec build dec/tools/dec_audit_pdf.dec -o _build/bin/dec_audit_pdf
_build/bin/dec build manual2/dec/cli.dec -o _build/bin/manual2-engine

# Format & 6-hook surface firewall checks
_build/bin/dec_fmt check manual2/dec/*.dec
for f in manual2/dec/*.dec; do
  _build/bin/dec_audit "$f" strict_num
done
_build/bin/dec_audit manual2/dec/roster_1_118.dec pure_math
_build/bin/dec_audit manual2/dec/calculus.dec pure_math

# Double-run deterministic execution of manual2-engine + fixtures + negative controls
mkdir -p _build/m2/work1 _build/m2/work2
_build/bin/manual2-engine --check-data --verify-fixtures --check-zero-float \
  --stage2-bin _build/bin/dec --work-dir _build/m2/work1 --report _build/m2/run1.json
_build/bin/manual2-engine --check-data --verify-fixtures --check-zero-float \
  --stage2-bin _build/bin/dec --work-dir _build/m2/work2 --report _build/m2/run2.json
cmp _build/m2/run1.json _build/m2/run2.json

# Deterministic paired Typst compilation & zero-raster manual2.pdf check
python3 scripts/build_manual2_publication.py --outdir _build/pub1
python3 scripts/build_manual2_publication.py --outdir _build/pub2
cmp _build/pub1/main.pdf _build/pub2/main.pdf
cmp _build/pub1/manual2.pdf _build/pub2/manual2.pdf
_build/bin/dec_audit_pdf _build/pub1/manual2.pdf _build/pub2/manual2.pdf

# Offline Typst handoff QA & pytest (normal and -O)
python3 tests/qa_typst_handoff.py --root . --require-typst --json
python3 -m pytest -q -o python_files="test_*.py *_test.py qa_*.py"
python3 -O -m pytest -q -o python_files="test_*.py *_test.py qa_*.py"
```

## 3. Visual PNG Page Rendering (Gitignored)

```bash
MAIN_DIGEST=$(jq -r .main_sources_sha256 typst/lib/main_registry.json)
mkdir -p build/pages
typst compile --root . --format png --ppi 144 \
  --input "expected_main_digest=$MAIN_DIGEST" \
  --input "expected_main_pdf_filename=main.pdf" \
  typst/manual2/main.typ "build/pages/page-{0p}.png"
```
