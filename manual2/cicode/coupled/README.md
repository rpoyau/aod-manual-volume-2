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

## Standalone Self-Hosted `dec` Replay & Burden-vs-Signed Negative Control

Without `cicode` or Python, using only committed `manual2/cicode/coupled/*.dec` and `manual2/dec/*.dec` modules with self-hosted `dec` (`AOD_DEC_BIN` or `_build/bin/dec`) and `AOD_ROOT` pointing to `rpoyau/aod`:

```sh
workdir="$(mktemp -d)"
cp manual2/dec/calculus.dec manual2/dec/roster_1_118.dec \
   manual2/cicode/coupled/example.dec manual2/cicode/coupled/manual_two_view.dec "$workdir/"

# 1. Compile committed example.dec to a static ELF64 binary and verify stdout parity
"${AOD_DEC_BIN:-_build/bin/dec}" build -I "$AOD_ROOT" "$workdir/example.dec" -o "$workdir/example"
"$workdir/example" > "$workdir/example.stdout"
cmp "$workdir/example.stdout" manual2/cicode/coupled/expected.stdout

# 2. Negative control: substituting burden_C into signed_J passes H (9) & D (70) and fails T (207 != 189)
sed 's/show_one_round_isotopes("signed_J", 1)/show_one_round_isotopes("signed_J", 0)/' \
  manual2/cicode/coupled/manual_two_view.dec > "$workdir/manual_two_view.dec"
"${AOD_DEC_BIN:-_build/bin/dec}" build -I "$AOD_ROOT" "$workdir/example.dec" -o "$workdir/example_spoof"
"$workdir/example_spoof" > "$workdir/spoof.stdout"
head -n 3 "$workdir/spoof.stdout" > "$workdir/spoof_hd.txt"
head -n 3 manual2/cicode/coupled/expected.stdout > "$workdir/exp_hd.txt"
cmp "$workdir/spoof_hd.txt" "$workdir/exp_hd.txt"
test "$(sed -n '4p' "$workdir/spoof.stdout")" = "3 2381 40401 207"
! cmp -s "$workdir/spoof.stdout" manual2/cicode/coupled/expected.stdout
```
