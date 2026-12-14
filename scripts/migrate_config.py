#!/usr/bin/env python3
"""Migrate a private config using a matching official OpenCore Sample.plist.
Output is a review candidate, NOT a boot-ready EFI.
"""
import argparse
import copy
import plistlib
from pathlib import Path

def merge(sample, old, path="", changes=None):
    if changes is None:
        changes = []
    if isinstance(sample, dict) and isinstance(old, dict):
        result = {}
        # Dynamic maps contain device paths, GUIDs or arbitrary properties.
        if path in {"DeviceProperties/Add", "DeviceProperties/Delete",
                    "NVRAM/Add", "NVRAM/Delete", "NVRAM/LegacySchema"}:
            return copy.deepcopy(old)
        for key, value in sample.items():
            if key.startswith("#"):
                continue
            p = f"{path}/{key}".strip("/")
            if key in old:
                result[key] = merge(value, old[key], p, changes)
            else:
                changes.append(f"NEW DEFAULT: {p}")
                result[key] = copy.deepcopy(value)
        for key in old.keys() - sample.keys():
            if not key.startswith("#"):
                changes.append(f"REVIEW REMOVED KEY: {path}/{key}")
        return result
    if isinstance(sample, list) and isinstance(old, list):
        # OpenCore arrays contain heterogeneous entries and must not be
        # migrated by applying the first element as a universal template.
        # Preserve them exactly and require explicit per-entry review.
        if sample and isinstance(sample[0], dict):
            changes.append(f"REVIEW ARRAY SCHEMA: {path} (preserved original entries)")
        return copy.deepcopy(old)
    if type(sample) is not type(old):
        changes.append(f"TYPE MISMATCH: {path}; retained sample default")
        return copy.deepcopy(sample)
    return copy.deepcopy(old)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sample", type=Path)
    p.add_argument("original", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    if a.output.resolve() in {a.sample.resolve(), a.original.resolve()}:
        p.error("Output must not overwrite input")
    sample = plistlib.loads(a.sample.read_bytes())
    original = plistlib.loads(a.original.read_bytes())
    changes = []
    result = merge(sample, original, changes=changes)
    # Strip identity values from all PlatformInfo sub-dictionaries.
    private = {"SystemSerialNumber", "SystemUUID", "MLB", "ROM",
               "BoardSerialNumber", "ChassisSerialNumber"}
    def scrub(node):
        if isinstance(node, dict):
            for key, value in node.items():
                if key in private:
                    node[key] = b"" if isinstance(value, bytes) else ""
                else:
                    scrub(value)
        elif isinstance(node, list):
            for item in node:
                scrub(item)
    scrub(result.get("PlatformInfo", {}))
    # Do not publish even this output: arbitrary NVRAM and properties may
    # still contain private values. Keep it under diagnostics-private/.
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open("xb") as f:
        plistlib.dump(result, f, sort_keys=False)
    print("\n".join(changes))
    print("Review all defaults, array entries, identifiers and security settings.")
    print("Run matching ocvalidate; no boot compatibility is implied.")

if __name__ == "__main__":
    main()
