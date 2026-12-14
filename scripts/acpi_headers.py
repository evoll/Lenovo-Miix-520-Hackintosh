#!/usr/bin/env python3
"""Read ACPI table headers and verify lengths/checksums without decompiling AML/DAT tables."""
import argparse
import hashlib
import json
import struct
from collections import Counter
from pathlib import Path

HEADER_SIZE = 36
AML_SIGNATURES = {"DSDT", "SSDT"}


def parse_table(path):
    data = path.read_bytes()
    record = {
        "file": path.name,
        "size_bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "valid": True,
        "errors": [],
    }
    if len(data) < 8:
        record["valid"] = False
        record["errors"].append("shorter than ACPI table signature/length header (8 bytes)")
        return record

    signature = data[:4].decode("ascii", errors="replace")
    length = struct.unpack_from("<I", data, 4)[0]
    record["signature"] = signature
    record["declared_length"] = length
    if signature == "FACS":
        if length != len(data):
            record["errors"].append(
                f"FACS length {length} does not match file length {len(data)}"
            )
        if length < 64:
            record["errors"].append("FACS length is smaller than the 64-byte standard structure")
        record["valid"] = not record["errors"]
        record["checksum_mod256"] = None
        record["checksum"] = "not defined for FACS"
        return record

    if len(data) < HEADER_SIZE:
        record["valid"] = False
        record["errors"].append(f"shorter than standard ACPI header ({HEADER_SIZE} bytes)")
        return record

    revision, checksum = data[8], data[9]
    oem_id = data[10:16].decode("ascii", errors="replace").rstrip("\x00 ")
    table_id = data[16:24].decode("ascii", errors="replace").rstrip("\x00 ")
    oem_revision = struct.unpack_from("<I", data, 24)[0]
    creator_id = data[28:32].decode("ascii", errors="replace")
    creator_revision = struct.unpack_from("<I", data, 32)[0]

    record.update({
        "signature": signature,
        "declared_length": length,
        "revision": revision,
        "checksum_byte": checksum,
        "checksum_mod256": sum(data[:length]) % 256 if 0 < length <= len(data) else None,
        "oem_id": oem_id,
        "table_id": table_id,
        "oem_revision": oem_revision,
        "creator_id": creator_id,
        "creator_revision": creator_revision,
    })
    if not signature.isascii() or not all(ch.isupper() or ch.isdigit() or ch == "_" for ch in signature):
        record["errors"].append(f"invalid ACPI signature: {signature}")
    if length != len(data):
        record["errors"].append(
            f"header length {length} does not match file length {len(data)}"
        )
    if length < HEADER_SIZE:
        record["errors"].append(f"declared length is smaller than {HEADER_SIZE}")
    elif length <= len(data) and sum(data[:length]) % 256:
        record["errors"].append("ACPI checksum is invalid")
    record["valid"] = not record["errors"]
    return record


def inventory(root):
    paths = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in {".aml", ".dat"})
    records = [parse_table(path) for path in paths]
    ids = Counter(
        (r.get("signature"), r.get("oem_id"), r.get("table_id"))
        for r in records if r.get("signature") in AML_SIGNATURES
    )
    for record in records:
        key = (record.get("signature"), record.get("oem_id"), record.get("table_id"))
        if ids[key] > 1:
            record["errors"].append("duplicate ACPI signature/OEM ID/table ID")
            record["valid"] = False
    return {
        "schema_version": 1,
        "files_found": len(records),
        "files_valid": sum(r["valid"] for r in records),
        "records": records,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("acpi_dir", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    root = args.acpi_dir.resolve()
    if not root.is_dir():
        parser.error(f"Not a directory: {root}")
    result = inventory(root)
    if not result["files_found"]:
        parser.error(f"No .aml/.dat ACPI table files found under {root}")
    rendered = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8") as handle:
            handle.write(rendered)
        print(f"Private ACPI header report written to {args.output}")
    else:
        print(rendered, end="")
    print(
        f"Validated {result['files_valid']}/{result['files_found']} ACPI table headers.",
        file=__import__("sys").stderr,
    )
    return 0 if result["files_valid"] == result["files_found"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
