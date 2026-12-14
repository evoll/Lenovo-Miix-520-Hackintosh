#!/usr/bin/env python3
"""Inventory and decompile private ACPI table binaries without modifying them.

Example:
  python3 scripts/acpi_inventory.py /path/to/ACPI --output /tmp/acpi-report.json

The input directory is read-only. Decompiled DSL is written only to a temporary
directory unless --dsl-dir is explicitly supplied. Do not publish private dumps.
"""
import argparse
import json
import re
import shutil
import hashlib
import subprocess
import tempfile
from pathlib import Path

AML_SIGNATURES = {b"DSDT", b"SSDT"}


def acpi_signature(path):
    try:
        with path.open("rb") as handle:
            return handle.read(4)
    except OSError:
        return b""


PATTERNS = {
    "definition_blocks": r"DefinitionBlock\s*\(",
    "external_declarations": r"^\s*External\s*\(",
    "scopes": r"^\s*Scope\s*\(",
    "devices": r"^\s*Device\s*\(",
    "methods": r"^\s*Method\s*\(",
    "operation_regions": r"^\s*OperationRegion\s*\(",
    "names": r"^\s*Name\s*\(",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("acpi_dir", type=Path)
    parser.add_argument("--output", type=Path, default=Path("acpi-inventory.json"))
    parser.add_argument("--dsl-dir", type=Path,
                        help="Optional private output directory for decompiled DSL")
    parser.add_argument("--iasl", default="iasl")
    args = parser.parse_args()

    root = args.acpi_dir.resolve()
    if not root.is_dir():
        parser.error(f"Not a directory: {root}")
    iasl = shutil.which(args.iasl)
    if not iasl:
        parser.error(f"iasl not found: {args.iasl}")

    aml_files = sorted(
        p for p in root.rglob("*")
        if p.is_file()
        and p.suffix.lower() in {".aml", ".dat"}
        and acpi_signature(p) in AML_SIGNATURES
    )
    if not aml_files:
        parser.error(f"No DSDT/SSDT .aml/.dat tables found under {root}")

    temporary = None
    if args.dsl_dir:
        dsl_root = args.dsl_dir.resolve()
        dsl_root.mkdir(parents=True, exist_ok=True)
    else:
        temporary = tempfile.TemporaryDirectory(prefix="miix-acpi-")
        dsl_root = Path(temporary.name)

    records = []
    for index, aml in enumerate(aml_files):
        target = dsl_root / f"{index:03d}-{aml.stem}.dsl"
        proc = subprocess.run(
            [iasl, "-d", "-p", str(target.with_suffix("")), str(aml)],
            text=True, capture_output=True, check=False
        )
        generated = target if target.exists() else target.with_suffix(".dsl")
        digest = hashlib.sha256(aml.read_bytes()).hexdigest()
        record = {
            "file": aml.relative_to(root).as_posix(),
            "size_bytes": aml.stat().st_size,
            "sha256": digest,
            "decompile_returncode": proc.returncode,
            "decompiled": generated.is_file(),
            "iasl_output": (proc.stdout + proc.stderr)[-4000:],
            "symbols": {},
        }
        if generated.is_file():
            text = generated.read_text(encoding="utf-8", errors="replace")
            for name, pattern in PATTERNS.items():
                record["symbols"][name] = len(re.findall(pattern, text, re.MULTILINE))
            record["dsl_file"] = str(generated) if args.dsl_dir else None
        records.append(record)

    report = {
        "schema_version": 1,
        "input_directory": str(root),
        "iasl": subprocess.run([iasl, "-v"], text=True, capture_output=True).stdout.strip(),
        "files_found": len(aml_files),
        "files_decompiled": sum(r["decompiled"] for r in records),
        "files_decompile_exit_zero": sum(
            r["decompiled"] and r["decompile_returncode"] == 0 for r in records
        ),
        "records": records,
        "limitations": [
            "Inventory only; does not prove ACPI correctness or hardware compatibility.",
            "Review namespace collisions, External declarations, _STA/_CRS, power and wake methods manually.",
            "Keep original AML and all reports private; they may disclose machine-specific identifiers.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    print(f"Found {len(aml_files)} AML files; decompiled {report['files_decompiled']}.")
    print(f"Private inventory written to {args.output}")
    return 0 if (
        report["files_decompiled"] == len(aml_files)
        and report["files_decompile_exit_zero"] == len(aml_files)
    ) else 2


if __name__ == "__main__":
    raise SystemExit(main())
