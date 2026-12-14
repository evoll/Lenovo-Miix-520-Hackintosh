#!/usr/bin/env python3
import argparse
import plistlib
from pathlib import Path

BINARY_DEVICE_PROPERTIES = {
    "AAPL,ig-platform-id", "device-id",
    "framebuffer-con1-alldata", "framebuffer-con2-alldata",
    "framebuffer-con1-enable", "framebuffer-con2-enable",
    "framebuffer-fbmem", "framebuffer-stolenmem",
    "framebuffer-patch-enable",
}


def version(s):
    if not s:
        return ()
    parts = tuple(int(x) for x in s.split("."))
    if len(parts) > 3 or any(x < 0 for x in parts):
        raise ValueError(f"Invalid Darwin version: {s}")
    return parts + (0,) * (3 - len(parts))


def active(entry, target):
    return entry.get("Enabled", False) and (
        not entry.get("MinKernel") or version(entry["MinKernel"]) <= target
    ) and (not entry.get("MaxKernel") or target <= version(entry["MaxKernel"]))


def audit(root, target):
    oc = root / "OC"
    cfg = plistlib.loads((oc / "config.plist").read_bytes())
    errors = []
    seen = set()
    for section, key, folder in [("ACPI", "Add", "ACPI"), ("UEFI", "Drivers", "Drivers")]:
        for entry in cfg[section][key]:
            if entry.get("Enabled"):
                path = oc / folder / entry["Path"]
                if not path.is_file():
                    errors.append(f"Missing: {path}")

    for device_path, properties in cfg.get("DeviceProperties", {}).get("Add", {}).items():
        for key, value in properties.items():
            if key in BINARY_DEVICE_PROPERTIES and not isinstance(value, bytes):
                errors.append(
                    f"DeviceProperties {device_path}/{key}: expected plist Data, "
                    f"got {type(value).__name__}"
                )

    for entry in cfg["Kernel"]["Add"]:
        if not active(entry, target):
            continue
        bundle = oc / "Kexts" / entry["BundlePath"]
        info = bundle / entry["PlistPath"]
        if not info.is_file():
            errors.append(f"Missing: {info}")
            continue
        executable = entry.get("ExecutablePath")
        if executable and not (bundle / executable).is_file():
            errors.append(f"Missing executable: {bundle / executable}")
        data = plistlib.loads(info.read_bytes())
        ident = data.get("CFBundleIdentifier")
        if not ident:
            errors.append(f"Missing bundle identifier: {bundle}")
            continue
        if ident in seen:
            errors.append(f"Duplicate active bundle: {ident}")
        for dep in data.get("OSBundleLibraries", {}):
            if not dep.startswith("com.apple.") and dep not in seen:
                errors.append(f"{ident}: dependency absent or loaded later: {dep}")
        seen.add(ident)
    return errors


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("efi", type=Path, help="EFI directory containing OC")
    p.add_argument("--kernel", default="24.0.0")
    args = p.parse_args()
    errors = audit(args.efi, version(args.kernel))
    for error in errors:
        print(error)
    print(f"{len(errors)} findings; matching ocvalidate and physical tests still required")
    raise SystemExit(bool(errors))
