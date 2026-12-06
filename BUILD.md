# Reproducible Build & Verification Guide (`aod-manual-volume-2`)

## Pinned Toolchain & Surface Hygiene

- **Typst:** `0.15.1` (`typst-x86_64-unknown-linux-musl.tar.xz`, SHA-256: `a6d077d0a95eed5a2eba715b2dae06be954f624ccbf85758a03f389ded33118c`) + `fonts-lmodern`.
- **Upstream Self-Hosted Pure-`num` `dec` Compiler (`AOD_ROOT=/path/to/aod`):** `$AOD_ROOT/dec/src/dec.dec` (locked to `rpoyau/aod@f16ab2b957bb45ad4f162ddfa889a8df19b46641` via `manual2/evidence/foundation_binding.json`), cold-start bootstrapped from `rpoyau/aod-dec@f8a01dd9e990ddb3d8339914828467b16ff2b46f` (`$AOD_ROOT/dec/BOOTSTRAP_SEED.json`) to a static libc-free `x86_64-linux` ELF64 binary with `SHA256(stage2) == SHA256(stage3)`.
- **Zero-Duplicate-`dec/` / Zero-Rust / Zero-Python Engine Invariant:** Neither `dec/`, `crates/`, nor `manual2/engine/` exists in this repository; zero `*.rs` files exist anywhere in the repository, and zero `*.py` files exist under `manual2/` except the post-freeze `S3` metrology observation-map evaluator `manual2/evidence/applications/metrology_m3_evaluation.py`.
- **Python Build/Test Orchestration:** Python `3.12+` (`pytest`, `pypdf`, `sympy` for live upstream `markov` checks) is used solely for `scripts/verify_foundation_binding.py`, `scripts/reconcile_elements_1_118.py`, `scripts/verify_markov_isotope_parity.py`, `scripts/build_manual2_publication.py`, `manual2/evidence/applications/metrology_m3_evaluation.py`, and `tests/*.py`.

## 1. Upstream `rpoyau/aod` Checkout, Stage-0 Seed Emission, & Fixed-Point Bootstrap

```bash
export AOD_ROOT=/path/to/aod   # or clone rpoyau/aod@f16ab2b957bb45ad4f162ddfa889a8df19b46641 to /tmp/aod-upstream

SEED_COMMIT="$(python3 -c 'import json, os; print(json.load(open(os.environ["AOD_ROOT"] + "/dec/BOOTSTRAP_SEED.json"))["origin_commit"])')"
rm -rf /tmp/aod-dec-seed /tmp/aod-dec-seed-target /tmp/dec-seed-linux-x86_64
git init /tmp/aod-dec-seed
git -C /tmp/aod-dec-seed fetch --depth 1 https://github.com/rpoyau/aod-dec.git "$SEED_COMMIT"
git -C /tmp/aod-dec-seed checkout FETCH_HEAD
CARGO_TARGET_DIR=/tmp/aod-dec-seed-target cargo run --release \
  --manifest-path /tmp/aod-dec-seed/Cargo.toml --offline --locked -- \
  bootstrap-verify --compiler /tmp/aod-dec-seed/self_host/dec_seed.dec \
  --emit-stage2 /tmp/dec-seed-linux-x86_64
rm -rf /tmp/aod-dec-seed /tmp/aod-dec-seed-target

"$AOD_ROOT/dec/bootstrap.sh" /tmp/dec-seed-linux-x86_64 _build/bin/dec
_build/bin/dec version
```

## 2. Full Verification & Publication Gate

```bash
# Lock check across all 60 local paired Main files, Main CICode declarations & upstream rpoyau/aod dec/ files
python3 -B scripts/verify_foundation_binding.py --check --aod-root "$AOD_ROOT" --require-aod-root

# R04/R08 Z=1..118 cohort reconciliation, live Markov isotope parity & post-freeze M3 metrology quarantine check
python3 -B scripts/reconcile_elements_1_118.py --check --run-negative-controls
python3 -B scripts/verify_markov_isotope_parity.py --check --aod-root "$AOD_ROOT"
python3 -B manual2/evidence/applications/metrology_m3_evaluation.py --check

# Compile upstream self-hosted tools & pure-num manual2-engine with -I "$AOD_ROOT"
_build/bin/dec build -I "$AOD_ROOT" "$AOD_ROOT/dec/tools/dec_fmt.dec" -o _build/bin/dec_fmt
_build/bin/dec build -I "$AOD_ROOT" "$AOD_ROOT/dec/tools/dec_audit.dec" -o _build/bin/dec_audit
_build/bin/dec build -I "$AOD_ROOT" "$AOD_ROOT/dec/tools/dec_audit_pdf.dec" -o _build/bin/dec_audit_pdf
_build/bin/dec build -I "$AOD_ROOT" manual2/dec/cli.dec -o _build/bin/manual2-engine

# Format & 6-hook surface firewall checks across all 19 manual2/dec/*.dec + 4 manual2/cicode/**/*.dec files
_build/bin/dec_fmt check manual2/dec/*.dec manual2/cicode/coupled/*.dec manual2/cicode/cadence/*.dec
for f in manual2/dec/*.dec manual2/cicode/coupled/*.dec manual2/cicode/cadence/*.dec; do
  _build/bin/dec_audit "$f" strict_num
done
_build/bin/dec_audit manual2/dec/roster_1_118.dec pure_math
_build/bin/dec_audit manual2/dec/calculus.dec pure_math

# Double-run deterministic execution of manual2-engine + fixtures + negative controls
mkdir -p _build/m2/work1 _build/m2/work2
_build/bin/manual2-engine --aod-root "$AOD_ROOT" --check-data --verify-fixtures --check-zero-float \
  --stage2-bin _build/bin/dec --work-dir _build/m2/work1 --report _build/m2/run1.json
_build/bin/manual2-engine --aod-root "$AOD_ROOT" --check-data --verify-fixtures --check-zero-float \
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
AOD_ROOT="$AOD_ROOT" python3 -B -m pytest -q -o python_files="test_*.py *_test.py qa_*.py"
AOD_ROOT="$AOD_ROOT" python3 -B -O -m pytest -q -o python_files="test_*.py *_test.py qa_*.py"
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
