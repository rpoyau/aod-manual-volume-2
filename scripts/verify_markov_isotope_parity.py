#!/usr/bin/env python3
"""Downstream Manual II caller verifying `rpoyau/aod/markov` against native 1-round H/D/T current distributions."""
from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[1]
SETUP_REL = "manual2/evidence/applications/markov_shared_setup.json"
CASE_RECORDS_REL = "manual2/evidence/applications/hydrogen_and_z1_z3_case_records.json"
WITNESS_REL = "manual2/evidence/applications/markov_isotope_parity_witness.json"


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _fmt_frac(q: Fraction) -> str:
    return str(q.numerator) if q.denominator == 1 else f"{q.numerator}/{q.denominator}"


def _parse_frac(s: str) -> Fraction:
    if "/" in s:
        num_s, den_s = s.split("/", 1)
        return Fraction(int(num_s), int(den_s))
    return Fraction(int(s), 1)


def _compare_isotope_cases(markov_doc: dict, case_records_doc: dict) -> dict[str, dict]:
    mk_by_name = {c["case"]: c for c in markov_doc["cases"]}
    m2_by_id = {c["case_id"]: c for c in case_records_doc["cases"]}
    pairs = [
        ("current/1H", "1H-neutral-free-run"),
        ("current/2H", "2H-neutral-free-run"),
        ("current/3H", "3H-neutral-free-run"),
    ]
    matched: dict[str, dict] = {}
    for mk_name, m2_id in pairs:
        if mk_name not in mk_by_name:
            raise ValueError(f"Missing {mk_name!r} in markov output")
        if m2_id not in m2_by_id:
            raise ValueError(f"Missing {m2_id!r} in Manual II case records")
        mk_case = mk_by_name[mk_name]
        m2_ens = m2_by_id[m2_id]["ensemble"]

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
        if mk_bins != m2_bins:
            raise ValueError(f"Bin mismatch for {mk_name} vs {m2_id}: {mk_bins} != {m2_bins}")
        if int(mk_case["total_paths"]) != int(m2_ens["path_count"]):
            raise ValueError(f"Path count mismatch for {mk_name}: {mk_case['total_paths']} != {m2_ens['path_count']}")

        mk_mean = _parse_frac(mk_case["mean"])
        m2_mean = _parse_frac(m2_ens["mean_J"])
        mk_var = _parse_frac(mk_case["variance"])
        m2_var = _parse_frac(m2_ens["var_J"])
        if mk_mean != m2_mean or mk_var != m2_var:
            raise ValueError(
                f"Moment mismatch for {mk_name}: markov=({mk_mean},{mk_var}) vs manual2=({m2_mean},{m2_var})"
            )

        matched[mk_name] = {
            "bin_count": len(mk_bins),
            "bins": mk_bins,
            "manual2_case_id": m2_id,
            "mean": _fmt_frac(mk_mean),
            "total_paths": int(mk_case["total_paths"]),
            "variance": _fmt_frac(mk_var),
        }
    return matched


def build_witness(root: Path, aod_root: Path) -> dict:
    setup_path = root / SETUP_REL
    case_rec_path = root / CASE_RECORDS_REL
    setup_bytes = setup_path.read_bytes()
    setup_sha = _sha256_bytes(setup_bytes)
    case_rec_bytes = case_rec_path.read_bytes()
    case_rec_doc = json.loads(case_rec_bytes.decode("utf-8"))

    # 1. Invoke CLI producer (`python3 -B -m markov exact ...`) from upstream rpoyau/aod
    with tempfile.TemporaryDirectory(prefix="m2_markov_") as tmp:
        out_path = Path(tmp) / "markov_exact.json"
        env = dict(os.environ)
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["PYTHONPATH"] = str(aod_root)
        cmd = [
            sys.executable,
            "-B",
            "-m",
            "markov",
            "exact",
            "--contract",
            "aod.markov.fixture.v1",
            "--setup",
            str(setup_path),
            "--output",
            str(out_path),
        ]
        proc = subprocess.run(cmd, cwd=aod_root, env=env, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"markov CLI failed ({proc.returncode}): {proc.stderr}")
        cli_bytes = out_path.read_bytes()
        cli_sha = _sha256_bytes(cli_bytes)
        cli_doc = json.loads(cli_bytes.decode("utf-8"))

    # 2. Invoke Python callable API (`markov.exact(setup_bytes, contract=...)`)
    added = False
    if str(aod_root) not in sys.path:
        sys.path.insert(0, str(aod_root))
        added = True
    try:
        markov_mod = importlib.import_module("markov")
        api_doc = markov_mod.exact(setup_bytes, contract="aod.markov.fixture.v1")
    finally:
        if added and sys.path and sys.path[0] == str(aod_root):
            sys.path.pop(0)

    if api_doc != cli_doc:
        raise ValueError("markov Python API output differed from markov CLI output")
    if cli_doc.get("setup_sha256") != setup_sha:
        raise ValueError(f"setup_sha256 mismatch: {cli_doc.get('setup_sha256')} != {setup_sha}")

    matched = _compare_isotope_cases(cli_doc, case_rec_doc)

    # 3. Negative control: perturbing one signed bin label must trigger rejection
    mutated = json.loads(cli_bytes.decode("utf-8"))
    for c in mutated["cases"]:
        if c["case"] == "current/1H":
            c["bins"][0]["label"] = -11
    neg_rejected = False
    try:
        _compare_isotope_cases(mutated, case_rec_doc)
    except ValueError:
        neg_rejected = True
    if not neg_rejected:
        raise RuntimeError("Negative control failed: mutated current/1H bin label was not rejected")

    fb_doc = json.loads((root / "manual2" / "evidence" / "foundation_binding.json").read_text(encoding="utf-8"))
    return {
        "contract": "aod.markov.fixture.v1",
        "matched_isotopes": matched,
        "matched_observable": "conditional_1round_post_formation_signed_contact_current_J",
        "negative_control": {
            "mutation": "current/1H bin[0].label -9 -> -11",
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
                "case_records_path": CASE_RECORDS_REL,
                "case_records_sha256": _sha256_bytes(case_rec_bytes),
                "driver": "manual2/dec/calculus.dec:m2_eval_light_ensemble",
                "repository": "https://github.com/rpoyau/aod-manual-volume-2",
            },
        },
        "schema": "aod.manual2.markov_isotope_parity_witness.v1",
        "scope_note": "1-round conditional post-formation signed current parity establishes neither atomic hyperfine Hz endpoints nor molecular formation.",
        "setup_path": SETUP_REL,
        "setup_sha256": setup_sha,
        "status": "PASS",
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--aod-root", type=Path, default=None, help="Upstream rpoyau/aod root containing markov/")
    ap.add_argument("--write", action="store_true", help="Write markov_isotope_parity_witness.json")
    ap.add_argument("--check", action="store_true", help="Verify committed markov_isotope_parity_witness.json")
    args = ap.parse_args(argv)

    root = args.root.resolve()
    aod_env = os.environ.get("AOD_ROOT", "").strip()
    aod_root = args.aod_root.resolve() if args.aod_root is not None else (Path(aod_env).resolve() if aod_env else None)
    witness_path = root / WITNESS_REL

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
    if committed.get("status") != "PASS":
        raise SystemExit("Committed markov_isotope_parity_witness.json status != PASS")

    if aod_root is not None and (aod_root / "markov" / "__init__.py").is_file():
        fresh = build_witness(root, aod_root)
        if fresh != committed:
            raise SystemExit("Live markov_isotope_parity_witness differed from committed witness")
    print(json.dumps({"live_verified": aod_root is not None, "status": "PASS"}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
