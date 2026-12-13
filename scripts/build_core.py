#!/usr/bin/env python3
"""Build a local test candidate, preserving the original EFI."""
import argparse
import plistlib
import shutil
from pathlib import Path
from audit_efi import audit

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("destination", type=Path)
    a = p.parse_args()
    src, dst = a.source.resolve(), a.destination.resolve()
    if dst.exists() or src in dst.parents:
        p.error("Destination must be new and outside source")
    config = src / "OC/config.plist"
    cfg = plistlib.loads(config.read_bytes())
    # Radio experiments are excluded from the initial boot profile.
    tokens = ("airportitlwm", "itlwm", "intelbluetooth", "intelbtpatcher",
              "bluetoolfixup", "fibocom", "cellphonehelper", "amfipass")
    for entry in cfg["Kernel"]["Add"]:
        if any(t in entry["BundlePath"].lower() for t in tokens):
            entry["Enabled"] = False
    # Keep baseline ACPI and graphics intact until hardware validation.
    shutil.copytree(src, dst)
    (dst / "OC/config.plist").write_bytes(plistlib.dumps(cfg, sort_keys=False))
    errors = audit(dst, (24, 0, 0))
    for error in errors:
        print(error)
    print("Private test candidate only. Do not publish: SMBIOS identifiers retained.")
    print("Run matching ocvalidate before attempting boot.")
    raise SystemExit(bool(errors))

if __name__ == "__main__":
    main()
