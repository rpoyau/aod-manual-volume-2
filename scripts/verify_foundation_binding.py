#!/usr/bin/env python3
"""Verify or write the cryptographic SHA-256 foundation binding for frozen local Main & upstream rpoyau/aod dec/ files."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]

UPSTREAM_AOD_COMMIT = "ca1ba4bbe93942d7d0e4718abd57681b6146b2cb"
UPSTREAM_AOD_DEC_COMMIT = "f8a01dd9e990ddb3d8339914828467b16ff2b46f"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def collect_frozen_main_files(root: Path) -> list[Path]:
    files: list[Path] = [
        root / "CANONICAL_VERSION.txt",
        root / "refs.bib",
        root / "typst" / "main.typ",
        root / "typst" / "preamble.typ",
        root / "typst" / "figure_inventory.json",
        root / "typst" / "lib" / "aod_schema.typ",
        root / "typst" / "lib" / "aod_plots.typ",
        root / "typst" / "lib" / "main_registry.json",
    ]
    files.extend(sorted((root / "typst" / "sections").glob("*.typ")))
    files.extend(sorted((root / "typst" / "appendices").glob("*.typ")))
    files.extend(sorted((root / "typst" / "lib" / "figures" / "main").glob("*.typ")))
    files.extend(sorted(p for p in (root / "figures_jpg").iterdir() if p.is_file()))
    return sorted(set(files), key=lambda p: p.relative_to(root).as_posix())


def collect_upstream_dec_files(aod_root: Path) -> list[Path]:
    files: list[Path] = [
        aod_root / "dec" / "BOOTSTRAP_SEED.json",
        aod_root / "dec" / "bootstrap.sh",
        aod_root / "dec" / "README.md",
        aod_root / "dec" / "src" / "dec.dec",
    ]
    files.extend(sorted((aod_root / "dec" / "stdlib").glob("*.dec")))
    files.extend(sorted((aod_root / "dec" / "tools").glob("dec_*.dec")))
    return sorted(set(files), key=lambda p: p.relative_to(aod_root).as_posix())


def compute_main_entries(root: Path) -> tuple[dict[str, str], str]:
    if (root / "dec").exists():
        raise RuntimeError(
            f"Forbidden duplicate dec/ directory exists at {root / 'dec'}; dec/ belongs exclusively in upstream rpoyau/aod"
        )
    main_files = collect_frozen_main_files(root)
    entries: dict[str, str] = {}
    for p in main_files:
        if not p.is_file():
            raise FileNotFoundError(f"Missing frozen local Main file: {p}")
        entries[p.relative_to(root).as_posix()] = sha256_file(p)
    reg = json.loads((root / "typst" / "lib" / "main_registry.json").read_text(encoding="utf-8"))
    return entries, reg["main_sources_sha256"]


def compute_upstream_dec_entries(aod_root: Path) -> tuple[dict[str, str], str]:
    if not (aod_root / "dec" / "src" / "dec.dec").is_file():
        raise FileNotFoundError(f"Upstream dec/src/dec.dec not found under aod_root={aod_root}")
    dec_files = collect_upstream_dec_files(aod_root)
    entries: dict[str, str] = {}
    for p in dec_files:
        if not p.is_file():
            raise FileNotFoundError(f"Missing upstream dec/ file: {p}")
        entries[p.relative_to(aod_root).as_posix()] = sha256_file(p)
    seed = json.loads((aod_root / "dec" / "BOOTSTRAP_SEED.json").read_text(encoding="utf-8"))
    if seed.get("origin_commit") != UPSTREAM_AOD_DEC_COMMIT:
        raise ValueError(
            f"dec/BOOTSTRAP_SEED.json origin_commit {seed.get('origin_commit')!r} != {UPSTREAM_AOD_DEC_COMMIT!r}"
        )
    return entries, seed["seed_elf64_sha256"]


def resolve_aod_root(cli_aod_root: Path | None) -> Path | None:
    if cli_aod_root is not None:
        return cli_aod_root.resolve()
    env_val = os.environ.get("AOD_ROOT", "").strip()
    if env_val:
        return Path(env_val).resolve()
    return None


def build_manifest(root: Path, aod_root: Path) -> dict:
    main_entries, main_digest = compute_main_entries(root)
    dec_entries, seed_sha = compute_upstream_dec_entries(aod_root)
    return {
        "schema": "aod.manual2.foundation-binding.v3",
        "upstream_aod_repository": "https://github.com/rpoyau/aod",
        "upstream_aod_commit": UPSTREAM_AOD_COMMIT,
        "upstream_aod_main_sources_sha256": main_digest,
        "upstream_aod_dec_repository": "https://github.com/rpoyau/aod-dec",
        "upstream_aod_dec_commit": UPSTREAM_AOD_DEC_COMMIT,
        "bootstrap_seed_elf64_sha256": seed_sha,
        "frozen_main_file_count": len(main_entries),
        "frozen_main_files": main_entries,
        "upstream_dec_file_count": len(dec_entries),
        "upstream_dec_files": dec_entries,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--aod-root", type=Path, default=None, help="Upstream rpoyau/aod root containing dec/")
    ap.add_argument("--require-aod-root", action="store_true", help="Fail closed if --aod-root / AOD_ROOT is absent")
    ap.add_argument("--write", action="store_true", help="Write manual2/evidence/foundation_binding.json")
    ap.add_argument("--check", action="store_true", help="Verify committed foundation_binding.json")
    args = ap.parse_args(argv)

    root = args.root.resolve()
    aod_root = resolve_aod_root(args.aod_root)
    target = root / "manual2" / "evidence" / "foundation_binding.json"

    try:
        if (root / "dec").exists():
            raise RuntimeError(
                f"Forbidden duplicate dec/ directory exists at {root / 'dec'}; dec/ belongs exclusively in upstream rpoyau/aod"
            )
        if (args.write or args.require_aod_root) and aod_root is None:
            raise RuntimeError("--aod-root or AOD_ROOT environment variable is required")

        if args.write:
            assert aod_root is not None
            manifest = build_manifest(root, aod_root)
            rendered = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(rendered, encoding="utf-8")

        if args.check or not args.write:
            if not target.is_file():
                print(f"MISSING: {target}", file=sys.stderr)
                return 1
            committed_raw = target.read_text(encoding="utf-8")
            committed = json.loads(committed_raw)
            canonical_raw = json.dumps(committed, indent=2, sort_keys=True) + "\n"
            if committed_raw != canonical_raw:
                print("FOUNDATION BINDING MISMATCH: non-canonical JSON formatting", file=sys.stderr)
                return 1
            main_entries, main_digest = compute_main_entries(root)
            if (
                committed.get("schema") != "aod.manual2.foundation-binding.v3"
                or committed.get("upstream_aod_commit") != UPSTREAM_AOD_COMMIT
                or committed.get("upstream_aod_dec_commit") != UPSTREAM_AOD_DEC_COMMIT
                or committed.get("upstream_aod_main_sources_sha256") != main_digest
                or committed.get("frozen_main_file_count") != len(main_entries)
                or committed.get("frozen_main_files") != main_entries
            ):
                print("FOUNDATION BINDING MISMATCH: frozen local Main files were modified or out of sync!", file=sys.stderr)
                return 1
            dec_map = committed.get("upstream_dec_files")
            if not isinstance(dec_map, dict) or len(dec_map) == 0 or committed.get("upstream_dec_file_count") != len(dec_map):
                print("FOUNDATION BINDING MISMATCH: invalid upstream_dec_files table!", file=sys.stderr)
                return 1
            if aod_root is not None:
                expected_manifest = build_manifest(root, aod_root)
                if committed != expected_manifest:
                    print("FOUNDATION BINDING MISMATCH: upstream rpoyau/aod dec/ files drifted from foundation_binding.json!", file=sys.stderr)
                    return 1
                for rel_p, local_sha in main_entries.items():
                    up_p = aod_root / rel_p
                    if not up_p.is_file() or sha256_file(up_p) != local_sha:
                        print(f"FOUNDATION BINDING MISMATCH: local {rel_p} differs from upstream {up_p}!", file=sys.stderr)
                        return 1
            manifest = committed
    except Exception as exc:
        print(f"FOUNDATION BINDING ERROR: {exc}", file=sys.stderr)
        return 1

    print(
        json.dumps(
            {
                "status": "PASS",
                "upstream_aod_commit": manifest["upstream_aod_commit"],
                "upstream_aod_dec_commit": manifest["upstream_aod_dec_commit"],
                "frozen_main_file_count": manifest["frozen_main_file_count"],
                "upstream_dec_file_count": manifest["upstream_dec_file_count"],
                "upstream_dec_verified": aod_root is not None,
                "main_sources_sha256": manifest["upstream_aod_main_sources_sha256"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
