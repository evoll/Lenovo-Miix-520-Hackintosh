#!/usr/bin/env python3
"""Build a local test candidate, preserving the original EFI."""
import argparse
import hashlib
import plistlib
import shutil
from pathlib import Path
from audit_efi import audit, BINARY_DEVICE_PROPERTIES


def dependency_order(oc, entries):
    """Return enabled Kernel/Add entries in stable dependency-first order."""
    active = [entry for entry in entries if entry.get("Enabled", False)]
    disabled = [entry for entry in entries if not entry.get("Enabled", False)]
    records = []
    identifiers = {}
    for index, entry in enumerate(active):
        bundle = oc / "Kexts" / entry["BundlePath"]
        info = bundle / entry["PlistPath"]
        if not info.is_file():
            raise ValueError(f"Missing kext plist: {info}")
        data = plistlib.loads(info.read_bytes())
        ident = data.get("CFBundleIdentifier")
        if not ident:
            raise ValueError(f"Missing CFBundleIdentifier: {info}")
        if ident in identifiers:
            raise ValueError(f"Duplicate active bundle identifier: {ident}")
        identifiers[ident] = index
        records.append((entry, ident, set(
            dep for dep in data.get("OSBundleLibraries", {})
            if not dep.startswith("com.apple.")
        )))

    dependencies = []
    for entry, ident, deps in records:
        missing = deps - identifiers.keys()
        if missing:
            raise ValueError(
                f"{ident}: required non-Apple kext(s) not enabled/present: "
                + ", ".join(sorted(missing))
            )
        dependencies.append(deps)

    # Stable Kahn topological sort: preserve original order among ready nodes.
    remaining = set(range(len(records)))
    ordered = []
    loaded = set()
    while remaining:
        ready = [
            i for i in sorted(remaining)
            if dependencies[i] <= loaded
        ]
        if not ready:
            cycle = ", ".join(records[i][1] for i in sorted(remaining))
            raise ValueError(f"Kext dependency cycle: {cycle}")
        for i in ready:
            ordered.append(records[i][0])
            loaded.add(records[i][1])
            remaining.remove(i)
    return ordered + disabled


def normalize_hex_device_properties(config):
    """Convert unambiguous '<hex bytes>' strings to plist Data in the candidate."""
    changes = []
    for device_path, properties in config.get("DeviceProperties", {}).get("Add", {}).items():
        for key in BINARY_DEVICE_PROPERTIES:
            if key not in properties:
                continue
            value = properties[key]
            if isinstance(value, bytes):
                continue
            if not isinstance(value, str):
                raise ValueError(
                    f"{device_path}/{key}: expected Data or an unambiguous hex string"
                )
            normalized = value.strip().strip("<>").replace(" ", "").replace("\n", "").replace("\t", "")
            if not normalized or len(normalized) % 2 or any(
                char not in "0123456789abcdefABCDEF" for char in normalized
            ):
                raise ValueError(
                    f"{device_path}/{key}: cannot safely convert malformed value to Data"
                )
            properties[key] = bytes.fromhex(normalized)
            changes.append(f"Converted {device_path}/{key} from hex string to plist Data")
    return changes



EXPECTED_OLARILA_DUPLICATE_TABLES = {
    "SSDT-OLARILA-MOBILE.aml": "bb18ef9e8f7c8dad210c7d13c5245020220f760407e560ebc582e9c63f32ee4a",
    "SSDT-ALS0.aml": "ea060e444e2d2c43af0442539b8be778f2aaaf679a794c457c32e37d14de40b3",
    "SSDT-USBX.aml": "07784ef8cbae1bf2f1c556cfaf68dbc04069ba6fb825d2f111cce8f43bb2625b",
}


def disable_duplicate_olarila_tables(source, config, expected_hashes=None):
    """Disable exact redundant ALS0/USBX tables already defined by this Olarila SSDT."""
    expected = expected_hashes or EXPECTED_OLARILA_DUPLICATE_TABLES
    acpi_dir = source / "OC" / "ACPI"
    entries = config.get("ACPI", {}).get("Add", [])
    by_path = {}
    for entry in entries:
        by_path.setdefault(entry.get("Path"), []).append(entry)

    for name in expected:
        matches = by_path.get(name, [])
        if len(matches) != 1 or not matches[0].get("Enabled", False):
            raise ValueError(f"Expected exactly one enabled ACPI/Add entry for {name}")
        table = acpi_dir / name
        if not table.is_file():
            raise ValueError(f"Missing ACPI table required for safe deduplication: {table}")
        digest = hashlib.sha256(table.read_bytes()).hexdigest()
        if digest != expected[name]:
            raise ValueError(
                f"ACPI table hash mismatch for {name}; refusing automatic deduplication"
            )

    changes = []
    for name in ("SSDT-ALS0.aml", "SSDT-USBX.aml"):
        by_path[name][0]["Enabled"] = False
        changes.append(f"Disabled redundant {name}; identical device is defined by SSDT-OLARILA-MOBILE.aml")
    return changes


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("destination", type=Path)
    p.add_argument("--sort-kexts", action="store_true",
                   help="Reorder enabled kexts by declared dependencies")
    p.add_argument("--deduplicate-olarila-acpi", action="store_true",
                   help="Disable exact redundant ALS0/USBX tables after SHA-256 verification")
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
    # Normalize known binary GPU properties in the candidate only; source is untouched.
    for change in normalize_hex_device_properties(cfg):
        print(change)
    if a.deduplicate_olarila_acpi:
        for change in disable_duplicate_olarila_tables(src, cfg):
            print(change)
    # Preserve the source order by default; opt in for known dependency-order defects.
    if a.sort_kexts:
        cfg["Kernel"]["Add"] = dependency_order(src / "OC", cfg["Kernel"]["Add"])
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
