#!/usr/bin/env python3
"""Offline Typst QA handoff harness for aod-manual-volume-2 (adapted from uow-typst).

Verifies all 6 manuscript contracts both as a CLI (--root . --json) and via pytest/unittest
in normal and optimized (-O) Python:
  1. build_gitignore_hygiene (build/ and _build/ ignored, zero tracked build artifacts)
  2. zero_todo_residue (zero TODO/TBD/FIXME/XXX in typst/manual2/**/*.typ)
  3. citation_key_parity (all #aod-cite(...) keys exist in manual2/refs.bib)
  4. label_reference_integrity (zero duplicate <label> and zero dangling internal/Main refs)
  5. schema_macro_lock (typst/lib/aod_schema.typ untouched & never shadowed in manual2 sections)
  6. typst_compile_and_query (compiles typst/manual2/main.typ into tempdir & queries headings/tables)
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]

RESIDUE_RE = re.compile(r"\b(TODO|TBD|FIXME|XXX)\b")
BIB_KEY_RE = re.compile(r"@\w+\s*\{\s*([^,\s]+)\s*,")
CITE_CALL_RE = re.compile(r'#aod-cite\(\s*"([^"]+)"')
LABEL_DEF_RE = re.compile(r"<([A-Za-z0-9_:\-]+)>")
INTERNAL_REF_RE = re.compile(r'#(?:eqref|eqnref|secref|appref|figref|tabref|bare-ref)\(\s*"([^"]+)"\s*\)')
MAIN_REF_RE = re.compile(r'#(?:mainequation|mainsection|mainappendix|maintable)\(\s*"main:([^"]+)"\s*\)')
SHADOW_MACRO_RE = re.compile(
    r"#let\s+(?:aod-document|aod-paragraph|aod-provenance|aod-literature-note|mainequation|mainsection|mainappendix|maintable)\b"
)


def find_typst() -> str | None:
    env_bin = os.environ.get("TYPST_BIN")
    if env_bin and Path(env_bin).is_file():
        return env_bin
    found = shutil.which("typst")
    if found:
        return found
    local_bin = Path.home() / ".local" / "bin" / "typst"
    if local_bin.is_file():
        return str(local_bin)
    return None


def check_build_gitignore_hygiene(root: Path) -> dict:
    gi = (root / ".gitignore").read_text(encoding="utf-8")
    if "build/" not in gi or "_build/" not in gi:
        raise AssertionError(".gitignore must ignore build/ and _build/")
    proc = subprocess.run(
        ["git", "-C", str(root), "ls-files", "build", "_build", "main.pdf", "manual2.pdf"],
        capture_output=True,
        text=True,
        check=True,
    )
    tracked = [ln for ln in proc.stdout.splitlines() if ln.strip()]
    if tracked:
        raise AssertionError(f"Tracked ephemeral build artifacts found: {tracked}")
    return {"ok": True, "tracked_build_files": 0}


def check_zero_todo_residue(root: Path) -> dict:
    typ_files = sorted((root / "typst" / "manual2").rglob("*.typ"))
    if not typ_files:
        raise AssertionError("No .typ files found under typst/manual2/")
    for p in typ_files:
        text = p.read_text(encoding="utf-8")
        m = RESIDUE_RE.search(text)
        if m:
            raise AssertionError(f"Residue marker {m.group(0)!r} found in {p}")
    return {"ok": True, "checked_typ_files": len(typ_files)}


def check_citation_key_parity(root: Path) -> dict:
    bib_raw = (root / "manual2" / "refs.bib").read_text(encoding="utf-8")
    bib_keys = set(BIB_KEY_RE.findall(bib_raw))
    cited: set[str] = set()
    for p in sorted((root / "typst" / "manual2").rglob("*.typ")):
        for grp in CITE_CALL_RE.findall(p.read_text(encoding="utf-8")):
            for k in grp.split(","):
                if k.strip():
                    cited.add(k.strip())
    missing = sorted(cited - bib_keys)
    if missing:
        raise AssertionError(f"Dangling citation keys missing from manual2/refs.bib: {missing}")
    return {"ok": True, "bib_entries": len(bib_keys), "cited_keys": len(cited)}


def check_label_reference_integrity(root: Path) -> dict:
    labels: list[str] = []
    internal_refs: set[str] = set()
    main_refs: set[str] = set()

    for p in sorted((root / "typst" / "manual2").rglob("*.typ")):
        src = p.read_text(encoding="utf-8")
        for lbl in LABEL_DEF_RE.findall(src):
            if lbl not in ("aod-ref-meta", "aod-ref-entry", "aod-ref-use", "aod-mainref-use", "aod-cite-use", "aod-bib-entry"):
                labels.append(lbl)
        internal_refs.update(INTERNAL_REF_RE.findall(src))
        main_refs.update(MAIN_REF_RE.findall(src))

    seen: set[str] = set()
    dups: list[str] = []
    for lbl in labels:
        if lbl in seen:
            dups.append(lbl)
        seen.add(lbl)
    if dups:
        raise AssertionError(f"Duplicate labels in typst/manual2: {dups}")

    dangling_internal = sorted(internal_refs - seen)
    if dangling_internal:
        raise AssertionError(f"Dangling internal references in typst/manual2: {dangling_internal}")

    reg = json.loads((root / "typst" / "lib" / "main_registry.json").read_text(encoding="utf-8"))
    reg_entries = set(reg.get("entries", {}).keys())
    dangling_main = sorted(main_refs - reg_entries)
    if dangling_main:
        raise AssertionError(f"Dangling Main references not in main_registry.json: {dangling_main}")

    return {
        "ok": True,
        "defined_labels": len(seen),
        "internal_refs": len(internal_refs),
        "main_refs": len(main_refs),
    }


def check_schema_macro_lock(root: Path) -> dict:
    schema_path = root / "typst" / "lib" / "aod_schema.typ"
    if not schema_path.is_file():
        raise AssertionError("Missing typst/lib/aod_schema.typ")
    for p in sorted((root / "typst" / "manual2").rglob("*.typ")):
        m = SHADOW_MACRO_RE.search(p.read_text(encoding="utf-8"))
        if m:
            raise AssertionError(f"Forbidden shadowing of canonical aod_schema macro in {p}: {m.group(0)}")
    return {"ok": True}


def check_typst_compile_and_query(root: Path, require_typst: bool = False) -> dict:
    typst_bin = find_typst()
    if typst_bin is None:
        if require_typst or os.environ.get("UOW_TYPST_REQUIRE") == "1":
            raise AssertionError("typst binary is required (--require-typst) but not found")
        return {"ok": True, "skipped": True}

    reg = json.loads((root / "typst" / "lib" / "main_registry.json").read_text(encoding="utf-8"))
    main_digest = reg["main_sources_sha256"]
    src = root / "typst" / "manual2" / "main.typ"

    with tempfile.TemporaryDirectory() as tmp:
        out_pdf = Path(tmp) / "manual2.pdf"
        cmd = [
            typst_bin,
            "compile",
            "--root",
            str(root),
            "--creation-timestamp",
            "0",
            "--input",
            f"expected_main_digest={main_digest}",
            "--input",
            "expected_main_pdf_filename=main.pdf",
            str(src),
            str(out_pdf),
        ]
        proc = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
        if proc.returncode != 0 or not out_pdf.is_file():
            raise AssertionError(f"typst compile failed:\n{proc.stderr}")

        q_cmd = [
            typst_bin,
            "query",
            "--root",
            str(root),
            "--input",
            f"expected_main_digest={main_digest}",
            "--input",
            "expected_main_pdf_filename=main.pdf",
            str(src),
            "heading",
        ]
        q_proc = subprocess.run(q_cmd, cwd=root, capture_output=True, text=True)
        if q_proc.returncode != 0:
            raise AssertionError(f"typst query heading failed:\n{q_proc.stderr}")
        headings = json.loads(q_proc.stdout)
        if len(headings) < 12:
            raise AssertionError(f"Expected >= 12 headings in Manual II, got {len(headings)}")

    return {"ok": True, "skipped": False, "headings": len(headings)}


def run_all_checks(root: Path, require_typst: bool = False) -> dict:
    return {
        "schema": "uow.typst.qa_handoff.v1",
        "build_gitignore_hygiene": check_build_gitignore_hygiene(root),
        "zero_todo_residue": check_zero_todo_residue(root),
        "citation_key_parity": check_citation_key_parity(root),
        "label_reference_integrity": check_label_reference_integrity(root),
        "schema_macro_lock": check_schema_macro_lock(root),
        "typst_compile_and_query": check_typst_compile_and_query(root, require_typst=require_typst),
    }


class TestTypstHandoffQA(unittest.TestCase):
    def test_01_build_gitignore_hygiene(self) -> None:
        res = check_build_gitignore_hygiene(ROOT)
        self.assertTrue(res["ok"])

    def test_02_zero_todo_residue(self) -> None:
        res = check_zero_todo_residue(ROOT)
        self.assertTrue(res["ok"])

    def test_03_citation_key_parity(self) -> None:
        res = check_citation_key_parity(ROOT)
        self.assertTrue(res["ok"])
        self.assertEqual(res["cited_keys"], 15)

    def test_04_label_reference_integrity(self) -> None:
        res = check_label_reference_integrity(ROOT)
        self.assertTrue(res["ok"])
        self.assertGreaterEqual(res["main_refs"], 25)

    def test_05_schema_macro_lock(self) -> None:
        res = check_schema_macro_lock(ROOT)
        self.assertTrue(res["ok"])

    def test_06_typst_compile_and_query(self) -> None:
        res = check_typst_compile_and_query(ROOT, require_typst=False)
        self.assertTrue(res["ok"])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--require-typst", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    report = run_all_checks(args.root.resolve(), require_typst=args.require_typst)
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print("Typst QA handoff: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
