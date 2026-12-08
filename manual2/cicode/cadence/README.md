# Manual II Shared Main Cadence Consumer (`aod.main.cadence_ratio`)

`cadence_import.ci` imports the frozen Main relational-cadence declaration `aod.main.cadence_ratio` v1 (`../../../cicode/main/relational_cadence.ci`, declaration SHA-256 `ecfa278a6b40717014dd172db7a2d135a9780517d1634687eda81a6921bbba88`) and binds all eight open roles onto the Manual Volume II neutral one-round `H / D / T` coupled preparations (`<manual2:worked-cicode-cadence-import>`).

The pure-`num` adapter `manual_two_cadence_adapter.dec` calls `local::calculus::m2_eval_coupled_prep`, verifies passive observer-on/off commitment invariance (`observer = 1` vs `observer = 0`), reconstructs identity-bearing reference returns and outer pair contacts across `(ref_lo, outer_commit]`, preserves `H` as `unavailable` (`1` outer contact vs `6` inner contacts, storage slot `0`), evaluates `D = 1/7` and `T = 1/10`, and executes three discriminating hostile controls (`swap_h_inner_outer_contacts`, `strip_h_unavailable_flag`, and `altered_reference_window`).

## Compile & Replay with Rust `cicode` and Self-Hosted `dec`

```sh
workdir="$(mktemp -d)"
cp manual2/dec/calculus.dec manual2/dec/roster_1_118.dec \
   manual2/cicode/cadence/manual_two_cadence_adapter.dec "$workdir/"

# 1. Compile cadence_import.ci -> cadence_import.dec and check byte parity
cicode compile manual2/cicode/cadence/cadence_import.ci --target dec-cadence \
  -o "$workdir/cadence_import.dec"
cmp "$workdir/cadence_import.dec" manual2/cicode/cadence/cadence_import.dec

# 2. Execute via dec-aot and language-level JIT
cicode run manual2/cicode/cadence/cadence_import.ci --backend dec-aot \
  --dec-bin "${AOD_DEC_BIN:-_build/bin/dec}" -I "$AOD_ROOT" --stage-dir "$workdir"
cicode jit manual2/cicode/cadence/cadence_import.ci --target dec-cadence \
  --dec-bin "${AOD_DEC_BIN:-_build/bin/dec}" -I "$AOD_ROOT" --stage-dir "$workdir" \
  --evidence "$workdir/jit_events.jsonl" > "$workdir/jit.stdout"
cmp "$workdir/jit.stdout" manual2/cicode/cadence/expected.stdout
```
