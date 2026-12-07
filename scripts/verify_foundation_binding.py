#!/usr/bin/env python3
"""Verify or write the cryptographic SHA-256 foundation binding for frozen local Main, Main CICode declarations & upstream rpoyau/aod dec/ files."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]

SCHEMA_VERSION = "aod.manual2.foundation-binding.v4"
UPSTREAM_AOD_COMMIT = "39e347812379c99a45f26601a0ec66b73b7fc568"
UPSTREAM_AOD_TREE = "a3b24481909296ff084e24fa73748530f821c5f4"
UPSTREAM_AOD_DEC_COMMIT = "f8a01dd9e990ddb3d8339914828467b16ff2b46f"
EXPECTED_CADENCE_DECL_SHA256 = "ecfa278a6b40717014dd172db7a2d135a9780517d1634687eda81a6921bbba88"

MAIN_DECLARATION_REL_PATHS = (
    "cicode/main/relational_cadence.ci",
    "cicode/main/relational_cadence.declaration.json",
)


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


def compute_main_declaration_entries(root: Path) -> tuple[dict[str, str], str]:
    entries: dict[str, str] = {}
    for rel in MAIN_DECLARATION_REL_PATHS:
        p = root / rel
        if not p.is_file():
            raise FileNotFoundError(f"Missing frozen Main declaration file: {p}")
        entries[rel] = sha256_file(p)
    decl_doc = json.loads((root / "cicode" / "main" / "relational_cadence.declaration.json").read_text(encoding="utf-8"))
    decl_sha = decl_doc.get("declaration_sha256")
    if decl_sha != EXPECTED_CADENCE_DECL_SHA256:
        raise ValueError(
            f"cicode/main/relational_cadence.declaration.json declaration_sha256 {decl_sha!r} != {EXPECTED_CADENCE_DECL_SHA256!r}"
        )
    return entries, decl_sha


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


def probe_aod_checkout(aod_root: Path) -> tuple[str, str | None, str | None]:
    if not (aod_root / ".git").exists():
        return "exported_tree", None, None
    head_proc = subprocess.run(
        ["git", "-C", str(aod_root), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
    )
    tree_proc = subprocess.run(
        ["git", "-C", str(aod_root), "rev-parse", "HEAD^{tree}"],
        capture_output=True,
        text=True,
    )
    if head_proc.returncode != 0 or tree_proc.returncode != 0:
        raise RuntimeError(
            f"Failed to probe Git HEAD / HEAD^{{tree}} under {aod_root}: {head_proc.stderr.strip()} {tree_proc.stderr.strip()}"
        )
    return "git_checkout", head_proc.stdout.strip(), tree_proc.stdout.strip()


def resolve_aod_root(cli_aod_root: Path | None) -> Path | None:
    if cli_aod_root is not None:
        return cli_aod_root.resolve()
    env_val = os.environ.get("AOD_ROOT", "").strip()
    if env_val:
        return Path(env_val).resolve()
    return None


def build_manifest(root: Path, aod_root: Path, allow_exported_or_rebound_commit: bool = False) -> dict:
    main_entries, main_digest = compute_main_entries(root)
    decl_entries, decl_sha = compute_main_declaration_entries(root)
    dec_entries, seed_sha = compute_upstream_dec_entries(aod_root)
    checkout_kind, obs_commit, obs_tree = probe_aod_checkout(aod_root)
    if obs_tree is not None and obs_tree != UPSTREAM_AOD_TREE:
        raise ValueError(
            f"Observed upstream Git tree {obs_tree!r} != expected_upstream_aod_tree {UPSTREAM_AOD_TREE!r}"
        )
    if obs_commit is not None and obs_commit != UPSTREAM_AOD_COMMIT and not allow_exported_or_rebound_commit:
        raise ValueError(
            f"Observed upstream Git commit {obs_commit!r} != expected_upstream_aod_commit {UPSTREAM_AOD_COMMIT!r}"
        )
    return {
        "schema": SCHEMA_VERSION,
        "upstream_aod_repository": "https://github.com/rpoyau/aod",
        "upstream_aod_commit": UPSTREAM_AOD_COMMIT,
        "expected_upstream_aod_commit": UPSTREAM_AOD_COMMIT,
        "expected_upstream_aod_tree": UPSTREAM_AOD_TREE,
        "observed_upstream_aod_commit": obs_commit,
        "observed_upstream_aod_tree": obs_tree,
        "checkout_kind": checkout_kind,
        "upstream_aod_main_sources_sha256": main_digest,
        "cadence_ratio_declaration_sha256": decl_sha,
        "upstream_main_declaration_count": len(decl_entries),
        "upstream_main_declarations": decl_entries,
        "upstream_aod_dec_repository": "https://github.com/rpoyau/aod-dec",
        "upstream_aod_dec_commit": UPSTREAM_AOD_DEC_COMMIT,
        "bootstrap_seed_elf64_sha256": seed_sha,
        "frozen_main_file_count": len(main_entries),
        "frozen_main_files": main_entries,
        "upstream_dec_file_count": len(dec_entries),
        "upstream_dec_files": dec_entries,
    }


def _strip_checkout_observation_fields(doc: dict) -> dict:
    out = dict(doc)
    out.pop("checkout_kind", None)
    out.pop("observed_upstream_aod_commit", None)
    out.pop("observed_upstream_aod_tree", None)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--aod-root", type=Path, default=None, help="Upstream rpoyau/aod root containing dec/")
    ap.add_argument("--require-aod-root", action="store_true", help="Fail closed if --aod-root / AOD_ROOT is absent")
    ap.add_argument(
        "--allow-exported-or-rebound-commit",
        action="store_true",
        help="Permit verifying file & tree hashes when --aod-root is an exported tree or same-tree rebound commit while recording observed commit separately",
    )
    ap.add_argument("--write", action="store_true", help="Write manual2/evidence/foundation_binding.json")
    ap.add_argument("--check", action="store_true", help="Verify committed foundation_binding.json")
    args = ap.parse_args(argv)

    root = args.root.resolve()
    aod_root = resolve_aod_root(args.aod_root)
    target = root / "manual2" / "evidence" / "foundation_binding.json"

    checkout_kind: str = "unchecked"
    obs_commit: str | None = None
    obs_tree: str | None = None

    try:
        if (root / "dec").exists():
            raise RuntimeError(
                f"Forbidden duplicate dec/ directory exists at {root / 'dec'}; dec/ belongs exclusively in upstream rpoyau/aod"
            )
        if (args.write or args.require_aod_root) and aod_root is None:
            raise RuntimeError("--aod-root or AOD_ROOT environment variable is required")

        if args.write:
            assert aod_root is not None
            manifest = build_manifest(
                root, aod_root, allow_exported_or_rebound_commit=args.allow_exported_or_rebound_commit
            )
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
            decl_entries, decl_sha = compute_main_declaration_entries(root)
            if (
                committed.get("schema") != SCHEMA_VERSION
                or committed.get("upstream_aod_commit") != UPSTREAM_AOD_COMMIT
                or committed.get("expected_upstream_aod_commit") != UPSTREAM_AOD_COMMIT
                or committed.get("expected_upstream_aod_tree") != UPSTREAM_AOD_TREE
                or committed.get("upstream_aod_dec_commit") != UPSTREAM_AOD_DEC_COMMIT
                or committed.get("upstream_aod_main_sources_sha256") != main_digest
                or committed.get("cadence_ratio_declaration_sha256") != decl_sha
                or committed.get("upstream_main_declaration_count") != len(decl_entries)
                or committed.get("upstream_main_declarations") != decl_entries
                or committed.get("frozen_main_file_count") != len(main_entries)
                or committed.get("frozen_main_files") != main_entries
            ):
                print(
                    "FOUNDATION BINDING MISMATCH: frozen local Main files or Main CICode declarations were modified or out of sync!",
                    file=sys.stderr,
                )
                return 1
            dec_map = committed.get("upstream_dec_files")
            if not isinstance(dec_map, dict) or len(dec_map) == 0 or committed.get("upstream_dec_file_count") != len(dec_map):
                print("FOUNDATION BINDING MISMATCH: invalid upstream_dec_files table!", file=sys.stderr)
                return 1
            if aod_root is not None:
                expected_manifest = build_manifest(
                    root, aod_root, allow_exported_or_rebound_commit=args.allow_exported_or_rebound_commit
                )
                checkout_kind = expected_manifest["checkout_kind"]
                obs_commit = expected_manifest["observed_upstream_aod_commit"]
                obs_tree = expected_manifest["observed_upstream_aod_tree"]
                if _strip_checkout_observation_fields(committed) != _strip_checkout_observation_fields(expected_manifest):
                    print(
                        "FOUNDATION BINDING MISMATCH: upstream rpoyau/aod dec/ or declaration files drifted from foundation_binding.json!",
                        file=sys.stderr,
                    )
                    return 1
                for rel_p, local_sha in {**main_entries, **decl_entries}.items():
                    up_p = aod_root / rel_p
                    if not up_p.is_file() or sha256_file(up_p) != local_sha:
                        print(f"FOUNDATION BINDING MISMATCH: local {rel_p} differs from upstream {up_p}!", file=sys.stderr)
                        return 1
            manifest = committed
        else:
            checkout_kind = manifest["checkout_kind"]
            obs_commit = manifest["observed_upstream_aod_commit"]
            obs_tree = manifest["observed_upstream_aod_tree"]
    except Exception as exc:
        print(f"FOUNDATION BINDING ERROR: {exc}", file=sys.stderr)
        return 1

    print(
        json.dumps(
            {
                "status": "PASS",
                "upstream_aod_commit": manifest["upstream_aod_commit"],
                "expected_upstream_aod_commit": manifest["expected_upstream_aod_commit"],
                "expected_upstream_aod_tree": manifest["expected_upstream_aod_tree"],
                "observed_upstream_aod_commit": obs_commit,
                "observed_upstream_aod_tree": obs_tree,
                "checkout_kind": checkout_kind,
                "upstream_aod_dec_commit": manifest["upstream_aod_dec_commit"],
                "frozen_main_file_count": manifest["frozen_main_file_count"],
                "upstream_main_declaration_count": manifest["upstream_main_declaration_count"],
                "cadence_ratio_declaration_sha256": manifest["cadence_ratio_declaration_sha256"],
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
