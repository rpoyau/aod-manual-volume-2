# Signed current in one prepared round

`example.ci` is the compact Structured English CICode input rendered in Section 6 (`<manual2:worked-cicode-isotope-current>`). The active manual displays `example.ci`, the emitted `example.dec`, and the checked native output in `expected.stdout`. The generated program imports `manual_two_view.dec`, which calls `local::calculus::m2_eval_coupled_prep` on the seed-`20261111` orientation prefix (`m2_ori_xe132_bare_1r`).

## Production Rust `cicode` AOT & JIT Replay (No Python Required)

With `cicode`, self-hosted `dec` (`AOD_DEC_BIN` or `_build/bin/dec`), and `AOD_ROOT` pointing to `rpoyau/aod`:

```sh
workdir="$(mktemp -d)"
cp manual2/dec/calculus.dec manual2/dec/roster_1_118.dec manual2/cicode/coupled/manual_two_view.dec "$workdir/"

# 1. Compile compact English -> expanded.ci + example.dec and verify byte parity
cicode compile manual2/cicode/coupled/example.ci --compact --target dec-native-manual \
  --expanded-out "$workdir/expanded.ci" -o "$workdir/example.dec"
cmp "$workdir/expanded.ci" manual2/cicode/coupled/expanded.ci
cmp "$workdir/example.dec" manual2/cicode/coupled/example.dec

# 2. Run via native D.E.C. AOT backend and language-level JIT
cicode run manual2/cicode/coupled/example.ci --backend dec-aot \
  --dec-bin "${AOD_DEC_BIN:-_build/bin/dec}" -I "$AOD_ROOT" --stage-dir "$workdir"
cicode jit manual2/cicode/coupled/example.ci --target dec-native-manual \
  --dec-bin "${AOD_DEC_BIN:-_build/bin/dec}" -I "$AOD_ROOT" --stage-dir "$workdir" \
  --evidence "$workdir/jit_events.jsonl" > "$workdir/jit.stdout"
cmp "$workdir/jit.stdout" manual2/cicode/coupled/expected.stdout
```

## Diagnostic `replay.py` Checkpoint

From this repository root, with `REQUEST_ROOT` set to the extracted R05/R08 specification on Linux x86-64:

```sh
workdir="$(mktemp -d)"
python3 "$REQUEST_ROOT/cicode/replay.py" manual-ii --example-dir "$PWD/manual2/cicode/coupled" --controls --keep "$workdir/replay"
```

The replay checks that the compact source reproduces the explicit `expanded.ci` graph and the exact `example.dec` bytes, compiles and executes the static ELF, compares all labelled output, and exercises the alternate burden observable (`207` vs `189` on tritium).
