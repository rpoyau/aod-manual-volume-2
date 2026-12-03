#!/usr/bin/env python3
"""Verify or write the cryptographic SHA-256 foundation binding for imported Main files."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]

UPSTREAM_AOD_COMMIT = "793df4a3c78e2c72315840f44582f1b19f918bb2"
UPSTREAM_AOD_DEC_COMMIT = "a49c896"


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


def build_manifest(root: Path) -> dict:
    files = collect_frozen_main_files(root)
    entries: dict[str, str] = {}
    for p in files:
        if not p.is_file():
            raise FileNotFoundError(f"Missing frozen Main file: {p}")
        entries[p.relative_to(root).as_posix()] = sha256_file(p)
    reg = json.loads((root / "typst" / "lib" / "main_registry.json").read_text(encoding="utf-8"))
    return {
        "schema": "aod.manual2.foundation-binding.v1",
        "upstream_aod_repository": "https://github.com/rpoyau/aod",
        "upstream_aod_commit": UPSTREAM_AOD_COMMIT,
        "upstream_aod_main_sources_sha256": reg["main_sources_sha256"],
        "upstream_aod_dec_repository": "https://github.com/rpoyau/aod-dec",
        "upstream_aod_dec_commit": UPSTREAM_AOD_DEC_COMMIT,
        "frozen_main_file_count": len(entries),
        "frozen_main_files_sha256": entries,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--write", action="store_true", help="Write manual2/evidence/foundation_binding.json")
    ap.add_argument("--check", action="store_true", help="Verify committed foundation_binding.json")
    args = ap.parse_args(argv)

    root = args.root.resolve()
    manifest = build_manifest(root)
    target = root / "manual2" / "evidence" / "foundation_binding.json"
    rendered = json.dumps(manifest, indent=2, sort_keys=True) + "\n"

    if args.write:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered, encoding="utf-8")

    if args.check or not args.write:
        if not target.is_file():
            print(f"MISSING: {target}", file=sys.stderr)
            return 1
        committed = target.read_text(encoding="utf-8")
        if committed != rendered:
            print("FOUNDATION BINDING MISMATCH: frozen Main files were modified or out of sync!", file=sys.stderr)
            return 1

    print(
        json.dumps(
            {
                "status": "PASS",
                "upstream_aod_commit": manifest["upstream_aod_commit"],
                "frozen_main_file_count": manifest["frozen_main_file_count"],
                "main_sources_sha256": manifest["upstream_aod_main_sources_sha256"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
