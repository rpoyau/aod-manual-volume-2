#!/usr/bin/env python3
"""Downstream Manual II caller verifying `rpoyau/aod/markov` against live native D.E.C. 1-round H/D/T current enumerations."""
from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import importlib
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[1]
SETUP_REL = "manual2/evidence/applications/markov_shared_setup.json"
CASE_RECORDS_REL = "manual2/evidence/applications/hydrogen_and_z1_z3_case_records.json"
WITNESS_REL = "manual2/evidence/applications/markov_isotope_parity_witness.json"
EXPECTED_NATIVE_RAW_28ROWS_SHA256 = "d9c09bda85f173a45e0c7854eb10f0352e992b82e2e950a8fffea3ccf6e5c92e"


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _fmt_frac(q: Fraction) -> str:
    return str(q.numerator) if q.denominator == 1 else f"{q.numerator}/{q.denominator}"


def _parse_frac(s: str) -> Fraction:
    if "/" in s:
        num_s, den_s = s.split("/", 1)
        return Fraction(int(num_s), int(den_s))
    return Fraction(int(s), 1)


def generate_native_probe_source() -> str:
    src = """use local::calculus:
    m2_eval_coupled_prep
use aod::sys:
    num_to_text, write_stdout
use dec::stdlib::text:
    join_text

dec show(a: num, o: [num]) -> num:
    let r = m2_eval_coupled_prep(1, a, 1, 1, 1, 1, o)
    write_stdout(join_text([num_to_text(a), " ", num_to_text(r.signed_j), " ", num_to_text(r.path_prob), "\\n"]))

dec main() -> ():
"""
    for a in (1, 2, 3):
        for idx, signs in enumerate(product([-1, 1], repeat=a + 1)):
            vec_lit = "[" + ", ".join(str(x) for x in signs) + "]"
            src += f"    let _r{a}_{idx} = show({a}, {vec_lit})\n"
    return src


def resolve_dec_bin(root: Path, aod_root: Path, temp_dir: Path) -> Path:
    env_bin = os.environ.get("AOD_DEC_BIN", "").strip()
    if env_bin:
        cand = Path(env_bin).resolve()
        if not (cand.is_file() and os.access(cand, os.X_OK)):
            raise RuntimeError(f"AOD_DEC_BIN={env_bin!r} does not point to an executable dec binary")
        return cand

    for cand in (
        root / "_build" / "bin" / "dec",
        Path("/home/antigravity/rpoyau/r08_swarm_delivery/aod_compiler/dec_r08"),
        Path("/tmp/dec_bin"),
    ):
        if cand.is_file() and os.access(cand, os.X_OK):
            return cand.resolve()

    seed_elf = Path("/tmp/dec-seed-linux-x86_64")
    bootstrap_sh = aod_root / "dec" / "bootstrap.sh"
    if seed_elf.is_file() and bootstrap_sh.is_file():
        boot_out = temp_dir / "dec_bootstrapped"
        proc = subprocess.run(
            ["/bin/sh", str(bootstrap_sh), str(seed_elf), str(boot_out)],
            cwd=temp_dir,
            capture_output=True,
            text=True,
        )
        if proc.returncode == 0 and boot_out.is_file() and os.access(boot_out, os.X_OK):
            return boot_out.resolve()

    raise RuntimeError(
        "Live native isotope parity requires an executable self-hosted `dec` binary "
        "(set AOD_DEC_BIN or build _build/bin/dec before running with --aod-root)"
    )


def parse_native_28rows(raw_stdout: str) -> dict[str, dict]:
    lines = [ln.strip() for ln in raw_stdout.splitlines() if ln.strip()]
    if len(lines) != 28:
        raise ValueError(f"Expected 28 native path rows (4 + 8 + 16), got {len(lines)}")

    counts_by_a: dict[int, Counter[int]] = {1: Counter(), 2: Counter(), 3: Counter()}
    probs_by_a: dict[int, dict[int, Fraction]] = {1: {}, 2: {}, 3: {}}

    for ln in lines:
        parts = ln.split()
        if len(parts) != 3:
            raise ValueError(f"Malformed native probe row: {ln!r}")
        a = int(parts[0])
        j = int(parts[1])
        p = _parse_frac(parts[2])
        if a not in (1, 2, 3):
            raise ValueError(f"Unexpected mass number A={a} in native probe output")
        if p <= 0:
            raise ValueError(f"Non-positive path probability {p} in native probe output")
        counts_by_a[a][j] += 1
        probs_by_a[a][j] = probs_by_a[a].get(j, Fraction(0, 1)) + p

    expected_paths = {1: 4, 2: 8, 3: 16}
    expected_bins = {1: 2, 2: 4, 3: 8}
    out: dict[str, dict] = {}
    for a in (1, 2, 3):
        total_paths = sum(counts_by_a[a].values())
        if total_paths != expected_paths[a]:
            raise ValueError(f"Native path count mismatch for A={a}: {total_paths} != {expected_paths[a]}")
        labels = sorted(counts_by_a[a])
        if len(labels) != expected_bins[a]:
            raise ValueError(f"Native bin count mismatch for A={a}: {len(labels)} != {expected_bins[a]}")
        total_mass = sum(probs_by_a[a].values(), Fraction(0, 1))
        if total_mass != 1:
            raise ValueError(f"Native total probability mass for A={a} is {total_mass} != 1")
        mean_j = sum(Fraction(lbl, 1) * probs_by_a[a][lbl] for lbl in labels)
        var_j = sum(((Fraction(lbl, 1) - mean_j) ** 2) * probs_by_a[a][lbl] for lbl in labels)
        bins = [
            {
                "count": int(counts_by_a[a][lbl]),
                "label": int(lbl),
                "mass": _fmt_frac(probs_by_a[a][lbl]),
            }
            for lbl in labels
        ]
        out[f"current/{a}H"] = {
            "bin_count": len(bins),
            "bins": bins,
            "mean": _fmt_frac(mean_j),
            "total_paths": total_paths,
            "variance": _fmt_frac(var_j),
        }
    return out


def run_isolated_native_enumeration(root: Path, aod_root: Path, dec_bin: Path) -> dict:
    calc_src = root / "manual2" / "dec" / "calculus.dec"
    roster_src = root / "manual2" / "dec" / "roster_1_118.dec"
    if not calc_src.is_file() or not roster_src.is_file():
        raise FileNotFoundError("Missing manual2/dec/{calculus.dec,roster_1_118.dec} required for live native probe")

    probe_src = generate_native_probe_source()
    probe_src_bytes = probe_src.encode("utf-8")
    probe_src_sha = _sha256_bytes(probe_src_bytes)
    dec_sha = _sha256_file(dec_bin)

    with tempfile.TemporaryDirectory(prefix="m2_native_iso_") as tmp:
        tdir = Path(tmp).resolve()
        shutil.copyfile(calc_src, tdir / "calculus.dec")
        shutil.copyfile(roster_src, tdir / "roster_1_118.dec")
        (tdir / "probe.dec").write_bytes(probe_src_bytes)

        # Verify strict isolation: only the 3 .dec files exist in tdir prior to compilation
        staged_names = sorted(p.name for p in tdir.iterdir())
        if staged_names != ["calculus.dec", "probe.dec", "roster_1_118.dec"]:
            raise RuntimeError(f"Unexpected files in isolated native probe directory: {staged_names}")

        clean_env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(tdir)}
        build_proc = subprocess.run(
            [str(dec_bin), "build", "-I", str(aod_root), "probe.dec", "-o", "probe"],
            cwd=tdir,
            env=clean_env,
            capture_output=True,
            text=True,
        )
        if build_proc.returncode != 0:
            raise RuntimeError(f"Native probe compilation failed ({build_proc.returncode}): {build_proc.stderr}")

        elf_path = tdir / "probe"
        elf_present = elf_path.is_file() and os.access(elf_path, os.X_OK)
        if not elf_present:
            raise RuntimeError("Native probe ELF binary was not emitted")
        elf_sha = _sha256_file(elf_path)

        run_proc = subprocess.run(
            [str(elf_path)],
            cwd=tdir,
            env=clean_env,
            capture_output=True,
            text=True,
        )
        if run_proc.returncode != 0:
            raise RuntimeError(f"Native probe execution failed ({run_proc.returncode}): {run_proc.stderr}")
        raw_stdout = run_proc.stdout

    raw_sha = _sha256_bytes(raw_stdout.encode("utf-8"))
    native_cases = parse_native_28rows(raw_stdout)
    return {
        "cases": native_cases,
        "dec_compiler_sha256": dec_sha,
        "native_probe_elf_present": True,
        "native_probe_elf_sha256": elf_sha,
        "native_probe_source_sha256": probe_src_sha,
        "native_raw_28rows_sha256": raw_sha,
        "raw_stdout": raw_stdout,
    }


def run_isolated_analytical_reference(aod_root: Path, setup_bytes: bytes) -> tuple[dict, str]:
    setup_sha = _sha256_bytes(setup_bytes)
    with tempfile.TemporaryDirectory(prefix="m2_analytical_iso_") as tmp:
        tdir = Path(tmp).resolve()
        isolated_setup = tdir / "shared_setup.json"
        isolated_out = tdir / "markov_exact.json"
        isolated_setup.write_bytes(setup_bytes)

        # Verify strict isolation: only shared_setup.json exists in tdir prior to execution
        if [p.name for p in tdir.iterdir()] != ["shared_setup.json"]:
            raise RuntimeError("Analytical reference directory is not isolated")

        env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": os.environ.get("HOME", str(Path.home())),
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONPATH": str(aod_root),
        }
        cmd = [
            sys.executable,
            "-B",
            "-m",
            "markov",
            "exact",
            "--contract",
            "aod.markov.fixture.v1",
            "--setup",
            str(isolated_setup),
            "--output",
            str(isolated_out),
        ]
        proc = subprocess.run(cmd, cwd=tdir, env=env, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"markov CLI failed ({proc.returncode}): {proc.stderr}")
        cli_bytes = isolated_out.read_bytes()
        cli_sha = _sha256_bytes(cli_bytes)
        cli_doc = json.loads(cli_bytes.decode("utf-8"))

        # Cross-check standalone Rust markov_ref when rustc and markov/src/main.rs are available
        rs_main = aod_root / "markov" / "src" / "main.rs"
        rustc_bin = shutil.which("rustc")
        if rustc_bin and rs_main.is_file():
            rs_bin = tdir / "markov_ref"
            rs_out = tdir / "markov_exact_rs.json"
            c_proc = subprocess.run(
                [rustc_bin, "--edition", "2021", str(rs_main), "-O", "-o", str(rs_bin)],
                cwd=tdir,
                capture_output=True,
                text=True,
            )
            if c_proc.returncode != 0:
                raise RuntimeError(f"rustc markov_ref build failed: {c_proc.stderr}")
            r_proc = subprocess.run(
                [
                    str(rs_bin),
                    "exact",
                    "--contract",
                    "aod.markov.fixture.v1",
                    "--setup",
                    str(isolated_setup),
                    "--output",
                    str(rs_out),
                ],
                cwd=tdir,
                env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(tdir)},
                capture_output=True,
                text=True,
            )
            if r_proc.returncode != 0:
                raise RuntimeError(f"markov_ref exact failed: {r_proc.stderr}")
            rs_doc = json.loads(rs_out.read_text(encoding="utf-8"))
            if rs_doc != cli_doc:
                raise ValueError("Rust markov_ref exact output differed from Python/SymPy markov CLI output")

    # Cross-check Python callable API
    added = False
    if str(aod_root) not in sys.path:
        sys.path.insert(0, str(aod_root))
        added = True
    try:
        markov_mod = importlib.import_module("markov")
        if not Path(markov_mod.__file__).resolve().is_relative_to(aod_root):
            raise RuntimeError(f"Loaded markov module from unexpected location: {markov_mod.__file__}")
        api_doc = markov_mod.exact(setup_bytes, contract="aod.markov.fixture.v1")
    finally:
        if added and sys.path and sys.path[0] == str(aod_root):
            sys.path.pop(0)

    if api_doc != cli_doc:
        raise ValueError("markov Python API output differed from markov CLI output")
    if cli_doc.get("setup_sha256") != setup_sha:
        raise ValueError(f"setup_sha256 mismatch: {cli_doc.get('setup_sha256')} != {setup_sha}")
    return cli_doc, cli_sha


def compare_isotope_cases(
    native_cases: dict[str, dict],
    markov_doc: dict,
    case_records_doc: dict,
) -> dict[str, dict]:
    mk_by_name = {c["case"]: c for c in markov_doc["cases"]}
    m2_by_id = {c["case_id"]: c for c in case_records_doc["cases"]}
    pairs = [
        ("current/1H", "1H-neutral-free-run"),
        ("current/2H", "2H-neutral-free-run"),
        ("current/3H", "3H-neutral-free-run"),
    ]
    matched: dict[str, dict] = {}
    for mk_name, m2_id in pairs:
        if mk_name not in native_cases:
            raise ValueError(f"Missing {mk_name!r} in live native D.E.C. output")
        if mk_name not in mk_by_name:
            raise ValueError(f"Missing {mk_name!r} in analytical markov output")
        if m2_id not in m2_by_id:
            raise ValueError(f"Missing {m2_id!r} in Manual II case records")

        nat_case = native_cases[mk_name]
        mk_case = mk_by_name[mk_name]
        m2_ens = m2_by_id[m2_id]["ensemble"]

        nat_bins = [
            {
                "count": int(b["count"]),
                "label": int(b["label"]),
                "mass": _fmt_frac(_parse_frac(b["mass"])),
            }
            for b in nat_case["bins"]
        ]
        mk_bins = [
            {
                "count": int(b["count"]),
                "label": int(b["label"]),
                "mass": _fmt_frac(_parse_frac(b["mass"])),
            }
            for b in mk_case["bins"]
        ]
        m2_bins = [
            {
                "count": int(b["path_count"]),
                "label": int(b["signed_j"]),
                "mass": _fmt_frac(_parse_frac(b["exact_mass"])),
            }
            for b in m2_ens["outcome_bins"]
        ]

        if nat_bins != mk_bins:
            raise ValueError(f"Live native D.E.C. vs analytical markov bin mismatch for {mk_name}: {nat_bins} != {mk_bins}")
        if nat_bins != m2_bins:
            raise ValueError(f"Live native D.E.C. vs case_records bin mismatch for {mk_name}: {nat_bins} != {m2_bins}")
        if int(nat_case["total_paths"]) != int(mk_case["total_paths"]) or int(nat_case["total_paths"]) != int(
            m2_ens["path_count"]
        ):
            raise ValueError(f"Path count mismatch for {mk_name}")

        nat_mean = _parse_frac(nat_case["mean"])
        mk_mean = _parse_frac(mk_case["mean"])
        m2_mean = _parse_frac(m2_ens["mean_J"])
        nat_var = _parse_frac(nat_case["variance"])
        mk_var = _parse_frac(mk_case["variance"])
        m2_var = _parse_frac(m2_ens["var_J"])
        if not (nat_mean == mk_mean == m2_mean and nat_var == mk_var == m2_var):
            raise ValueError(
                f"Moment mismatch for {mk_name}: native=({nat_mean},{nat_var}), "
                f"markov=({mk_mean},{mk_var}), case_records=({m2_mean},{m2_var})"
            )

        matched[mk_name] = {
            "bin_count": len(nat_bins),
            "bins": nat_bins,
            "manual2_case_id": m2_id,
            "mean": _fmt_frac(nat_mean),
            "total_paths": int(nat_case["total_paths"]),
            "variance": _fmt_frac(nat_var),
        }
    return matched


def validate_upstream_aod_root(aod_root: Path) -> None:
    if not aod_root.is_dir():
        raise FileNotFoundError(f"Upstream --aod-root directory does not exist: {aod_root}")
    if not (aod_root / "markov" / "__init__.py").is_file():
        raise FileNotFoundError(f"Upstream --aod-root lacks markov/__init__.py: {aod_root}")
    if not (aod_root / "dec" / "src" / "dec.dec").is_file():
        raise FileNotFoundError(f"Upstream --aod-root lacks dec/src/dec.dec: {aod_root}")


def build_witness(
    root: Path,
    aod_root: Path,
    *,
    native_cases_override: dict[str, dict] | None = None,
) -> dict:
    validate_upstream_aod_root(aod_root)
    setup_path = root / SETUP_REL
    case_rec_path = root / CASE_RECORDS_REL
    setup_bytes = setup_path.read_bytes()
    setup_sha = _sha256_bytes(setup_bytes)
    case_rec_bytes = case_rec_path.read_bytes()
    case_rec_doc = json.loads(case_rec_bytes.decode("utf-8"))

    with tempfile.TemporaryDirectory(prefix="m2_dec_boot_") as boot_tmp:
        dec_bin = resolve_dec_bin(root, aod_root, Path(boot_tmp))
        native_run = run_isolated_native_enumeration(root, aod_root, dec_bin)

    cli_doc, cli_sha = run_isolated_analytical_reference(aod_root, setup_bytes)
    live_native_cases = native_cases_override if native_cases_override is not None else native_run["cases"]
    matched = compare_isotope_cases(live_native_cases, cli_doc, case_rec_doc)

    if native_cases_override is None and native_run["native_raw_28rows_sha256"] != EXPECTED_NATIVE_RAW_28ROWS_SHA256:
        raise ValueError(
            f"Unexpected native 28-row stdout SHA-256: {native_run['native_raw_28rows_sha256']} != {EXPECTED_NATIVE_RAW_28ROWS_SHA256}"
        )

    # Negative control: perturbing one live native bin label must trigger rejection
    mutated_native = json.loads(json.dumps(live_native_cases))
    mutated_native["current/1H"]["bins"][0]["label"] = -11
    neg_rejected = False
    try:
        compare_isotope_cases(mutated_native, cli_doc, case_rec_doc)
    except ValueError:
        neg_rejected = True
    if not neg_rejected:
        raise RuntimeError("Negative control failed: mutated native current/1H bin label was not rejected")

    fb_doc = json.loads((root / "manual2" / "evidence" / "foundation_binding.json").read_text(encoding="utf-8"))
    return {
        "analytical_cli_output_sha256": cli_sha,
        "contract": "aod.markov.fixture.v1",
        "dec_compiler_sha256": native_run["dec_compiler_sha256"],
        "matched_isotopes": matched,
        "matched_observable": "conditional_1round_post_formation_signed_contact_current_J",
        "native_probe_elf_present": native_run["native_probe_elf_present"],
        "native_probe_elf_sha256": native_run["native_probe_elf_sha256"],
        "native_probe_source_sha256": native_run["native_probe_source_sha256"],
        "native_raw_28rows_sha256": native_run["native_raw_28rows_sha256"],
        "negative_control": {
            "mutation": "native current/1H bin[0].label -9 -> -11",
            "rejected": True,
        },
        "producers": {
            "analytical_reference": {
                "cli_output_sha256": cli_sha,
                "entry": "python3 -B -m markov exact --contract aod.markov.fixture.v1",
                "package_path": "markov/",
                "repository": "https://github.com/rpoyau/aod",
                "upstream_aod_commit": fb_doc["upstream_aod_commit"],
            },
            "native_manual2": {
                "calculus_sha256": _sha256_file(root / "manual2" / "dec" / "calculus.dec"),
                "case_records_path": CASE_RECORDS_REL,
                "case_records_sha256": _sha256_bytes(case_rec_bytes),
                "dec_compiler_sha256": native_run["dec_compiler_sha256"],
                "driver": "manual2/dec/calculus.dec:m2_eval_coupled_prep (28 sign-history ELF probe)",
                "native_probe_elf_present": native_run["native_probe_elf_present"],
                "native_probe_elf_sha256": native_run["native_probe_elf_sha256"],
                "native_probe_source_sha256": native_run["native_probe_source_sha256"],
                "native_raw_28rows_sha256": native_run["native_raw_28rows_sha256"],
                "repository": "https://github.com/rpoyau/aod-manual-volume-2",
                "roster_sha256": _sha256_file(root / "manual2" / "dec" / "roster_1_118.dec"),
            },
        },
        "schema": "aod.manual2.markov_isotope_parity_witness.v2",
        "scope_note": "1-round conditional post-formation signed current parity establishes neither atomic hyperfine Hz endpoints nor molecular formation.",
        "setup_path": SETUP_REL,
        "setup_sha256": setup_sha,
        "status": "PASS",
    }


def _validate_committed_witness_structure(committed: dict) -> None:
    if committed.get("status") != "PASS":
        raise SystemExit("Committed markov_isotope_parity_witness.json status != PASS")
    if committed.get("native_raw_28rows_sha256") != EXPECTED_NATIVE_RAW_28ROWS_SHA256:
        raise SystemExit("Committed witness missing or invalid native_raw_28rows_sha256")
    if committed.get("native_probe_elf_present") is not True:
        raise SystemExit("Committed witness native_probe_elf_present != True")
    for req_key in ("dec_compiler_sha256", "native_probe_source_sha256", "analytical_cli_output_sha256"):
        val = committed.get(req_key, "")
        if not isinstance(val, str) or len(val) != 64:
            raise SystemExit(f"Committed witness missing valid 64-hex {req_key}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--aod-root", type=Path, default=None, help="Upstream rpoyau/aod root containing markov/ and dec/")
    ap.add_argument("--write", action="store_true", help="Write markov_isotope_parity_witness.json")
    ap.add_argument("--check", action="store_true", help="Verify committed markov_isotope_parity_witness.json")
    args = ap.parse_args(argv)

    root = args.root.resolve()
    aod_env = os.environ.get("AOD_ROOT", "").strip()
    if args.aod_root is not None:
        raw_arg = str(args.aod_root).strip()
        if not raw_arg:
            raise SystemExit("Empty --aod-root argument supplied; failing closed")
        aod_root: Path | None = args.aod_root.resolve()
    elif aod_env:
        aod_root = Path(aod_env).resolve()
    else:
        aod_root = None

    witness_path = root / WITNESS_REL

    try:
        if args.write:
            if aod_root is None:
                raise SystemExit("--write requires --aod-root or AOD_ROOT")
            witness = build_witness(root, aod_root)
            witness_path.write_text(json.dumps(witness, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            print(json.dumps({"status": "WROTE", "witness": str(witness_path)}, sort_keys=True))
            return 0

        if not witness_path.is_file():
            raise SystemExit(f"Missing witness file: {witness_path}")
        committed_raw = witness_path.read_text(encoding="utf-8")
        committed = json.loads(committed_raw)
        if committed_raw != json.dumps(committed, indent=2, sort_keys=True) + "\n":
            raise SystemExit("Non-canonical JSON formatting in markov_isotope_parity_witness.json")
        _validate_committed_witness_structure(committed)

        if aod_root is not None:
            fresh = build_witness(root, aod_root)
            if fresh != committed:
                raise SystemExit("Live markov_isotope_parity_witness differed from committed witness")
            print(json.dumps({"live_verified": True, "status": "PASS"}, sort_keys=True))
            return 0

        print(json.dumps({"live_verified": False, "status": "PASS"}, sort_keys=True))
        return 0
    except SystemExit:
        raise
    except Exception as exc:
        raise SystemExit(f"MARKOV ISOTOPE PARITY ERROR: {exc}") from exc


if __name__ == "__main__":
    raise SystemExit(main())
