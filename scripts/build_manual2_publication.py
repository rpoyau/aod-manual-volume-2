#!/usr/bin/env python3
"""Deterministic paired Typst builder for AOD Main + Manual Volume II (Elementary Matter 1-118)."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]

MAIN_FIGURES = (
    "figures_jpg/null_four_edge_x_witness.png",
    "figures_jpg/fractal_tesseract_q4_witness.jpg",
    "figures_jpg/curling_curl_layers.png",
    "figures_jpg/cycle_disturbance_shedding.png",
    "figures_jpg/support_enclosure_retention.png",
    "figures_jpg/field_dynamics_layered_main.png",
)


def find_typst(explicit: str | None = None) -> str:
    if explicit:
        return explicit
    env_bin = os.environ.get("TYPST_BIN")
    if env_bin and Path(env_bin).is_file():
        return env_bin
    found = shutil.which("typst")
    if found:
        return found
    local_bin = Path.home() / ".local" / "bin" / "typst"
    if local_bin.is_file():
        return str(local_bin)
    raise FileNotFoundError("typst binary not found on PATH, TYPST_BIN, or ~/.local/bin/typst")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def compute_main_sources_digest(root: Path) -> tuple[str, list[str]]:
    """Compute deterministic SHA-256 matching upstream rpoyau/aod scripts/build_typst.py."""
    files: list[Path] = [
        root / "typst" / "main.typ",
        root / "typst" / "preamble.typ",
        root / "typst" / "lib" / "aod_schema.typ",
        root / "refs.bib",
    ]
    for opt in (root / "typst" / "lib" / "aod_plots.typ", root / "typst" / "figure_inventory.json"):
        if opt.is_file():
            files.append(opt)
    files.extend(sorted((root / "typst" / "sections").glob("*.typ")))
    files.extend(sorted((root / "typst" / "appendices").glob("*.typ")))
    main_figs_dir = root / "typst" / "lib" / "figures" / "main"
    if main_figs_dir.is_dir():
        files.extend(sorted(main_figs_dir.glob("*.typ")))
    files.extend(root / rel for rel in MAIN_FIGURES)

    h = hashlib.sha256()
    rel_list: list[str] = []
    for p in sorted(set(files), key=lambda x: x.relative_to(root).as_posix()):
        if not p.is_file():
            raise FileNotFoundError(f"Missing active Main Typst input: {p}")
        rel = p.relative_to(root).as_posix()
        rel_list.append(rel)
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update(sha256_file(p).encode("ascii"))
        h.update(b"\n")
    return h.hexdigest(), rel_list


def compute_manual2_sources_digest(root: Path) -> tuple[str, list[str]]:
    files: list[Path] = [
        root / "typst" / "manual2" / "main.typ",
        root / "typst" / "manual2" / "preamble.typ",
        root / "typst" / "lib" / "aod_schema.typ",
        root / "typst" / "lib" / "aod_plots.typ",
        root / "typst" / "lib" / "main_registry.json",
        root / "manual2" / "refs.bib",
    ]
    files.extend(sorted((root / "typst" / "manual2" / "sections").glob("*.typ")))
    files.extend(sorted((root / "typst" / "manual2" / "appendices").glob("*.typ")))
    files.extend(sorted((root / "typst" / "manual2" / "figures").glob("*.typ")))
    files.extend(
        root / "cicode" / "main" / name
        for name in ("relational_cadence.ci", "relational_cadence.declaration.json")
    )
    coupled_dir = root / "manual2" / "cicode" / "coupled"
    files.extend(
        coupled_dir / name
        for name in ("example.ci", "expanded.ci", "example.dec", "expected.stdout", "manual_two_view.dec", "README.md")
    )
    cadence_dir = root / "manual2" / "cicode" / "cadence"
    files.extend(
        cadence_dir / name
        for name in (
            "cadence_import.ci",
            "cadence_import.dec",
            "manual_two_cadence_adapter.dec",
            "expected.stdout",
            "README.md",
        )
    )
    files.extend(sorted((root / "manual2" / "data" / "m1").glob("*.csv")))
    apps_m1_dir = root / "manual2" / "data" / "m1" / "applications"
    if apps_m1_dir.is_dir():
        files.extend(sorted(apps_m1_dir.glob("*.csv")))
        files.extend(sorted(apps_m1_dir.glob("*.json")))
    files.extend(sorted((root / "manual2" / "data" / "m1" / "heavy_metals").glob("*.json")))
    files.extend(sorted((root / "manual2" / "data" / "qext").glob("*.csv")))
    apps_ev_dir = root / "manual2" / "evidence" / "applications"
    if apps_ev_dir.is_dir():
        files.extend(sorted(apps_ev_dir.glob("*.json")))

    h = hashlib.sha256()
    rel_list: list[str] = []
    for p in sorted(set(files), key=lambda x: x.relative_to(root).as_posix()):
        if not p.is_file():
            raise FileNotFoundError(f"Missing Manual II input: {p}")
        rel = p.relative_to(root).as_posix()
        rel_list.append(rel)
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update(sha256_file(p).encode("ascii"))
        h.update(b"\n")
    return h.hexdigest(), rel_list


def compile_doc(
    typst_bin: str,
    root: Path,
    src: Path,
    dst: Path,
    inputs: dict[str, str] | None = None,
) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    ts = os.environ.get("SOURCE_DATE_EPOCH", "0")
    cmd = [typst_bin, "compile", "--root", str(root), "--creation-timestamp", ts]
    for k, v in (inputs or {}).items():
        cmd.extend(["--input", f"{k}={v}"])
    cmd.extend([str(src), str(dst)])
    proc = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"typst compile failed for {src}:\n{proc.stderr}")


def run_typst_query(
    typst_bin: str,
    root: Path,
    src: Path,
    selector: str,
    inputs: dict[str, str] | None = None,
) -> list[dict]:
    cmd = [typst_bin, "eval", "--root", str(root)]
    for k, v in (inputs or {}).items():
        cmd.extend(["--input", f"{k}={v}"])
    cmd.extend([f"query({selector})", "--in", str(src)])
    proc = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"typst eval query failed ({selector} in {src}):\n{proc.stderr}")
    return json.loads(proc.stdout)


def build_all(root: Path, outdir: Path, typst_bin: str, check_registry: bool = True) -> dict:
    ver_proc = subprocess.run([typst_bin, "--version"], capture_output=True, text=True, check=True)
    typst_version = ver_proc.stdout.strip()

    main_digest, _ = compute_main_sources_digest(root)
    reg_path = root / "typst" / "lib" / "main_registry.json"
    reg = json.loads(reg_path.read_text(encoding="utf-8"))
    if check_registry and reg.get("main_sources_sha256") != main_digest:
        raise ValueError(
            f"main_registry.json digest {reg.get('main_sources_sha256')} != live Main digest {main_digest}"
        )

    main_pdf = outdir / "main.pdf"
    manual2_pdf = outdir / "manual2.pdf"

    compile_doc(typst_bin, root, root / "typst" / "main.typ", main_pdf)

    manual_inputs = {
        "expected_main_digest": main_digest,
        "expected_main_pdf_filename": main_pdf.name,
    }
    compile_doc(typst_bin, root, root / "typst" / "manual2" / "main.typ", manual2_pdf, inputs=manual_inputs)

    ref_entries = run_typst_query(
        typst_bin, root, root / "typst" / "manual2" / "main.typ", "<aod-ref-entry>", inputs=manual_inputs
    )
    mainref_uses = run_typst_query(
        typst_bin, root, root / "typst" / "manual2" / "main.typ", "<aod-mainref-use>", inputs=manual_inputs
    )
    cite_uses = run_typst_query(
        typst_bin, root, root / "typst" / "manual2" / "main.typ", "<aod-cite-use>", inputs=manual_inputs
    )

    manual2_digest, _ = compute_manual2_sources_digest(root)
    report = {
        "schema": "aod.manual2.publication.report.v1",
        "typst_version": typst_version,
        "creation_timestamp": os.environ.get("SOURCE_DATE_EPOCH", "0"),
        "main_sources_sha256": main_digest,
        "manual2_sources_sha256": manual2_digest,
        "main_pdf": main_pdf.name,
        "main_pdf_sha256": sha256_file(main_pdf),
        "main_pdf_bytes": main_pdf.stat().st_size,
        "manual2_pdf": manual2_pdf.name,
        "manual2_pdf_sha256": sha256_file(manual2_pdf),
        "manual2_pdf_bytes": manual2_pdf.stat().st_size,
        "manual2_ref_entries": len(ref_entries),
        "manual2_mainref_uses": len(mainref_uses),
        "manual2_cite_uses": len(cite_uses),
    }
    (outdir / "build_report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--outdir", type=Path, default=Path("build"))
    ap.add_argument("--typst-bin", default=None)
    ap.add_argument("--no-check-registry", action="store_true")
    args = ap.parse_args(argv)

    root = args.root.resolve()
    outdir = args.outdir if args.outdir.is_absolute() else (root / args.outdir)
    typst_bin = find_typst(args.typst_bin)
    report = build_all(root=root, outdir=outdir, typst_bin=typst_bin, check_registry=not args.no_check_registry)
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
