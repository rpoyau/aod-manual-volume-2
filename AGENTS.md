# Repository Instructions (`rpoyau/aod-manual-volume-2`)

Maintain **Manual Volume II — Elementary Matter 1–118** as a downstream Typst-first execution package paired against frozen **Alpha↔Omega Dynamics (`rpoyau/aod@e6723eb0a10e296d5e870ccddcfc057aaf57acaf`)** and the self-hosted pure-`num` **`dec`** compiler (`$AOD_ROOT/dec/src/dec.dec`, cold-start bootstrapped from `rpoyau/aod-dec@f8a01dd9e990ddb3d8339914828467b16ff2b46f`).

## Core Firewalls

1. **Frozen Main & Upstream `dec/` Guard:** Local paired Main files (`frozen_main_files` and `upstream_main_declarations` in `manual2/evidence/foundation_binding.json`: `typst/main.typ`, `typst/preamble.typ`, `typst/lib/*`, `typst/sections/*`, `typst/appendices/*`, `figures_jpg/*`, `refs.bib`, `CANONICAL_VERSION.txt`, `cicode/main/relational_cadence.*`) are byte-for-byte imports from `rpoyau/aod`. Never edit them locally and never vendor a duplicate `dec/` directory at the root of this repository; `dec/` lives exclusively in upstream `rpoyau/aod` (`--aod-root` / `AOD_ROOT`) and is verified via `python3 scripts/verify_foundation_binding.py --check --aod-root "$AOD_ROOT" --require-aod-root`.
2. **AF & Main/Manual Separation:** Use AF for logical traceability, AFC for declared finite calculations, AOD Main for motif/closure/FRG/Awareness spine, and General Mechanics Corollary Blocks for presentation. Keep downstream modelling choices (`Choice M1-Chain`, `Choice M1-Shell`, `Choice M1-Fusion`) explicitly declared in `typst/manual2/` without elevating them to Main ontology.
3. **Zero-Float Pure-`num` Native Oracle:** Zero Rust crates (`crates/` absent) and zero Python scientific engine scripts (`manual2/engine/` absent; only the post-freeze `S3` observation-map evaluator `manual2/evidence/applications/metrology_m3_evaluation.py` resides under `manual2/`) exist in this repository. All 19 `manual2/dec/*.dec` modules and 4 `manual2/cicode/**/*.dec` consumer adapters forbid IEEE-754 floating-point tokens and non-`num` scalar aliases (`dec_audit strict_num`), while `roster_1_118.dec` and `calculus.dec` additionally enforce `dec_audit pure_math` (zero `aod::sys` syscalls, zero `dec::stdlib::text` I/O imports, and zero `qext_quarantine` imports).
4. **One-Way `Q_ext` Quarantine:** External masses, nuclear binding energies, covariances, half-lives, clock frequencies, and spectroscopic subshell tags (`AME2020`, `NUBASE2020`, `BIPM`, `NIST`, `Banerjee`, `Moscatelli`, `Kondev`) reside strictly under `manual2/data/qext/`, `qext_observations.json`, and `manual2/evidence/applications/metrology_m3_*.json`, isolated inside `manual2/dec/qext_quarantine.dec` and `metrology_m3_evaluation.py`, never feeding backward into native carrier seating or FRG residuals. Keep `HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS` and `HOLD_MATTER_I_EXTERNAL_CLOCK_TRANSCRIPTION` explicit.
5. **Git Hygiene:** Never commit `build/`, `_build/`, caches, or compiled PDFs/PNGs.

## Required Verification Before Commit / PR

With `AOD_ROOT=/path/to/aod` pointing to upstream `rpoyau/aod` and `_build/bin/dec` bootstrapped via `"$AOD_ROOT/dec/bootstrap.sh"`:

```bash
python3 -B scripts/verify_foundation_binding.py --check --aod-root "$AOD_ROOT" --require-aod-root
python3 -B scripts/reconcile_elements_1_118.py --check --run-negative-controls
python3 -B manual2/evidence/applications/metrology_m3_evaluation.py --check
_build/bin/dec build -I "$AOD_ROOT" "$AOD_ROOT/dec/tools/dec_fmt.dec" -o _build/bin/dec_fmt
_build/bin/dec build -I "$AOD_ROOT" "$AOD_ROOT/dec/tools/dec_audit.dec" -o _build/bin/dec_audit
_build/bin/dec build -I "$AOD_ROOT" "$AOD_ROOT/dec/tools/dec_audit_pdf.dec" -o _build/bin/dec_audit_pdf
_build/bin/dec build -I "$AOD_ROOT" manual2/dec/cli.dec -o _build/bin/manual2-engine
_build/bin/dec_fmt check manual2/dec/*.dec
for f in manual2/dec/*.dec; do _build/bin/dec_audit "$f" strict_num; done
_build/bin/dec_audit manual2/dec/roster_1_118.dec pure_math
_build/bin/dec_audit manual2/dec/calculus.dec pure_math
_build/bin/manual2-engine --aod-root "$AOD_ROOT" --check-data --verify-fixtures --check-zero-float --stage2-bin _build/bin/dec --work-dir _build/m2/work1 --report _build/m2/run1.json
_build/bin/manual2-engine --aod-root "$AOD_ROOT" --check-data --verify-fixtures --check-zero-float --stage2-bin _build/bin/dec --work-dir _build/m2/work2 --report _build/m2/run2.json
cmp _build/m2/run1.json _build/m2/run2.json
python3 scripts/build_manual2_publication.py --outdir _build/pub
_build/bin/dec_audit_pdf _build/pub/manual2.pdf
python3 tests/qa_typst_handoff.py --root . --require-typst --json
AOD_ROOT="$AOD_ROOT" python3 -B -m pytest -q -o python_files="test_*.py *_test.py qa_*.py"
AOD_ROOT="$AOD_ROOT" python3 -B -O -m pytest -q -o python_files="test_*.py *_test.py qa_*.py"
```
