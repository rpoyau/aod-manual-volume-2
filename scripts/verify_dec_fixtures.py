#!/usr/bin/env python3
"""Verify Pure-Wave v3 .dec fixtures in manual2/dec/ statically and (when available) via aodc."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
FLOAT_LIT_RE = re.compile(r"(?<![A-Za-z0-9_])\d+\.\d+(?![A-Za-z0-9_])")


def find_aodc(explicit: str | None = None) -> str | None:
    if explicit:
        return explicit if Path(explicit).is_file() else None
    env_bin = os.environ.get("AODC_BIN")
    if env_bin and Path(env_bin).is_file():
        return env_bin
    found = shutil.which("aodc")
    if found:
        return found
    for candidate in (
        Path("/tmp/aod-dec-target/debug/aodc"),
        Path("/tmp/aod-dec-target/release/aodc"),
        ROOT.parent / "aod-dec" / "target" / "release" / "aodc",
        ROOT.parent / "aod-dec" / "target" / "debug" / "aodc",
    ):
        if candidate.is_file():
            return str(candidate)
    return None


def verify_static_dec_hygiene(dec_dir: Path) -> list[str]:
    dec_files = sorted(dec_dir.glob("*.dec"))
    if len(dec_files) < 4:
        raise ValueError(f"Expected >= 4 .dec fixtures in {dec_dir}, found {len(dec_files)}")
    checked: list[str] = []
    for f in dec_files:
        src = f.read_text(encoding="utf-8")
        for line_no, line in enumerate(src.splitlines(), start=1):
            code = line.split("#", 1)[0]
            # Strip b"..." byte literals (used inside quarantine Q_ext: ext_decimal(b"..."))
            stripped = re.sub(r'b"[^"]*"', 'b""', code)
            if FLOAT_LIT_RE.search(stripped):
                raise ValueError(f"Forbidden float literal outside byte token in {f}:{line_no}")
            if "{" in stripped or "}" in stripped:
                raise ValueError(f"Forbidden legacy brace syntax in Pure-Wave v3 file {f}:{line_no}")
        stdout_path = f.with_suffix(".stdout")
        if not stdout_path.is_file() or not stdout_path.read_text(encoding="utf-8").strip():
            raise ValueError(f"Missing or empty golden .stdout companion for {f}")
        checked.append(f.name)
    return checked


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--aodc-bin", default=None)
    ap.add_argument("--require-aodc", action="store_true")
    args = ap.parse_args(argv)

    root = args.root.resolve()
    dec_dir = root / "manual2" / "dec"
    checked = verify_static_dec_hygiene(dec_dir)
    aodc_bin = find_aodc(args.aodc_bin)

    if aodc_bin is None:
        if args.require_aodc:
            print("ERROR: --require-aodc set, but aodc binary was not found.", file=sys.stderr)
            return 1
        print(
            json.dumps(
                {"status": "PASS_STATIC_ONLY", "aodc_executed": False, "checked_files": checked},
                indent=2,
            )
        )
        return 0

    for fname in checked:
        fpath = dec_dir / fname
        for subcmd in (["fmt", "--check", str(fpath)], ["check", str(fpath)], ["audit-dec", str(fpath)]):
            proc = subprocess.run([aodc_bin, *subcmd], cwd=root, capture_output=True, text=True)
            if proc.returncode != 0:
                print(f"aodc {' '.join(subcmd)} failed:\n{proc.stdout}\n{proc.stderr}", file=sys.stderr)
                return 1

    test_proc = subprocess.run([aodc_bin, "test", str(dec_dir)], cwd=root, capture_output=True, text=True)
    if test_proc.returncode != 0:
        print(f"aodc test failed:\n{test_proc.stdout}\n{test_proc.stderr}", file=sys.stderr)
        return 1

    print(
        json.dumps(
            {
                "status": "PASS_FULL_AODC",
                "aodc_executed": True,
                "aodc_bin": aodc_bin,
                "checked_files": checked,
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
