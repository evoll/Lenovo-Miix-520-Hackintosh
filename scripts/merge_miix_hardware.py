#!/usr/bin/env python3
"""Merge only verified Miix 520 hardware overrides into the modern OCBoot Core."""
import argparse
import copy
import plistlib
import shlex
import shutil
from pathlib import Path

from audit_efi import audit
from build_core import normalize_hex_device_properties

NVRAM_GUID = "7C436110-AB2A-4BBB-A880-FE41995C9F82"
CPU_NVRAM_GUID = "4D1FDA02-38C7-4A6A-9CC6-4BCCA8B30102"
IGPU_PATH = "PciRoot(0x0)/Pci(0x2,0x0)"
AUDIO_PATH = "PciRoot(0x0)/Pci(0x1f,0x3)"
SMBIOS_KEYS = ("SystemSerialNumber", "MLB", "ROM", "SystemUUID", "SpoofVendor")
RADIO_TOKENS = (
    "airportitlwm", "itlwm", "intelbluetooth", "intelbtpatcher",
    "bluetoolfixup", "fibocom", "cellphonehelper", "amfipass",
)


def _token_key(token):
    if "=" in token:
        return token.split("=", 1)[0]
    return token


def merge_boot_args(core_args, hardware_args):
    """Merge arguments by key; hardware-specific source values override Core values."""
    merged = {}
    order = []
    for token in shlex.split(core_args or "") + shlex.split(hardware_args or ""):
        key = _token_key(token)
        if key not in merged:
            order.append(key)
        merged[key] = token
    return " ".join(merged[key] for key in order)


def merge_configs(core_config, hardware_config, copy_smbios=False,
                  cpu_name="Intel(R) Core(TM) i7-8550U CPU @ 1.80GHz"):
    """Return a Core-based config with a narrow allowlist of owner hardware overrides."""
    result = copy.deepcopy(core_config)
    core_product = result.get("PlatformInfo", {}).get("Generic", {}).get("SystemProductName")
    source_product = hardware_config.get("PlatformInfo", {}).get("Generic", {}).get("SystemProductName")
    if not core_product or source_product != core_product:
        raise ValueError(
            f"SMBIOS model mismatch: Core={core_product!r}, owner EFI={source_product!r}"
        )

    source_add = hardware_config.get("DeviceProperties", {}).get("Add", {})
    if IGPU_PATH not in source_add:
        raise ValueError(f"Owner EFI has no iGPU DeviceProperties entry at {IGPU_PATH}")
    missing_gpu_keys = {"AAPL,ig-platform-id", "device-id"} - source_add[IGPU_PATH].keys()
    if missing_gpu_keys:
        raise ValueError("Owner iGPU properties are missing: " + ", ".join(sorted(missing_gpu_keys)))
    target_add = result.setdefault("DeviceProperties", {}).setdefault("Add", {})
    target_gpu = target_add.setdefault(IGPU_PATH, {})
    copied_gpu = []
    for key, value in source_add[IGPU_PATH].items():
        if key in {"AAPL,ig-platform-id", "device-id"} or key.startswith("framebuffer-"):
            target_gpu[key] = copy.deepcopy(value)
            copied_gpu.append(key)

    source_audio = source_add.get(AUDIO_PATH, {})
    if "layout-id" in source_audio:
        target_add.setdefault(AUDIO_PATH, {})["layout-id"] = copy.deepcopy(
            source_audio["layout-id"]
        )

    base_nvram = result.setdefault("NVRAM", {}).setdefault("Add", {})
    source_nvram = hardware_config.get("NVRAM", {}).get("Add", {})
    base_os = base_nvram.setdefault(NVRAM_GUID, {})
    source_os = source_nvram.get(NVRAM_GUID, {})
    base_os["boot-args"] = merge_boot_args(
        base_os.get("boot-args", ""), source_os.get("boot-args", "")
    )

    cpu_nvram = base_nvram.get(CPU_NVRAM_GUID)
    if cpu_nvram is not None and "revcpuname" in cpu_nvram:
        cpu_nvram["revcpuname"] = cpu_name

    copied_smbios = []
    if copy_smbios:
        core_generic = result.setdefault("PlatformInfo", {}).setdefault("Generic", {})
        source_generic = hardware_config.get("PlatformInfo", {}).get("Generic", {})
        for key in SMBIOS_KEYS:
            if key in source_generic:
                core_generic[key] = copy.deepcopy(source_generic[key])
                copied_smbios.append(key)

    disabled_radios = []
    for entry in result.get("Kernel", {}).get("Add", []):
        bundle = entry.get("BundlePath", "").lower()
        if entry.get("Enabled", False) and any(token in bundle for token in RADIO_TOKENS):
            entry["Enabled"] = False
            disabled_radios.append(entry["BundlePath"])

    normalized = normalize_hex_device_properties(result)
    return result, {
        "copied_gpu_properties": copied_gpu,
        "audio_layout_copied": "layout-id" in source_audio,
        "smbios_copied": copied_smbios,
        "radio_entries_disabled": disabled_radios,
        "normalized_binary_properties": normalized,
        "owner_acpi_copied": False,
        "owner_kernel_add_copied": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hardware_efi", type=Path, help="Owner Sonoma EFI directory")
    parser.add_argument("core_efi", type=Path, help="Modern OCBoot EFI directory")
    parser.add_argument("destination", type=Path, help="New private candidate EFI directory")
    parser.add_argument("--copy-smbios", action="store_true",
                        help="Copy private SMBIOS identity fields from the owner EFI")
    parser.add_argument("--cpu-name", default="Intel(R) Core(TM) i7-8550U CPU @ 1.80GHz")
    parser.add_argument("--kernel", default="24.0.0", help="Darwin kernel target for static audit")
    args = parser.parse_args()

    hardware = args.hardware_efi.resolve()
    core = args.core_efi.resolve()
    destination = args.destination.resolve()
    if (
        destination.exists()
        or destination in hardware.parents
        or destination in core.parents
        or hardware in destination.parents
        or core in destination.parents
    ):
        parser.error("Destination must be new and outside both source EFI trees")
    for root in (hardware, core):
        if not (root / "OC" / "config.plist").is_file():
            parser.error(f"Missing OC/config.plist under {root}")

    hardware_config = plistlib.loads((hardware / "OC" / "config.plist").read_bytes())
    core_config = plistlib.loads((core / "OC" / "config.plist").read_bytes())
    merged, report = merge_configs(
        core_config, hardware_config,
        copy_smbios=args.copy_smbios,
        cpu_name=args.cpu_name,
    )

    shutil.copytree(core, destination)
    (destination / "OC" / "config.plist").write_bytes(
        plistlib.dumps(merged, sort_keys=False)
    )

    print("Selective hardware merge completed.")
    print("Copied iGPU properties:", ", ".join(report["copied_gpu_properties"]))
    print("Copied audio layout:", report["audio_layout_copied"])
    print("Copied SMBIOS identity fields:", ", ".join(report["smbios_copied"]) or "no")
    print("Disabled radio entries:", ", ".join(report["radio_entries_disabled"]) or "none")
    for change in report["normalized_binary_properties"]:
        print(change)
    print("Owner ACPI and Kernel/Add arrays were not copied.")
    print("Candidate remains private and is not boot-tested.")

    errors = audit(destination, tuple(int(x) for x in args.kernel.split(".")))
    for error in errors:
        print(error)
    print(f"Static EFI audit findings: {len(errors)}")
    raise SystemExit(bool(errors))


if __name__ == "__main__":
    main()
