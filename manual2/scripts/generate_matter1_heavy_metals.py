#!/usr/bin/env python3
"""Explicitly generate Manual Volume II heavy-metal FRG, coupled, mass-covariance, and Q_ext artifacts."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matter1_heavy_metals as heavy


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=heavy.ROOT)
    parser.add_argument("--output-root", type=Path)
    args = parser.parse_args()
    try:
        report = heavy.generate(args.root, args.output_root)
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(1, f"FAIL_GENERATE_HEAVY_METALS: {exc}\n")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
