# ACPI collection and review procedure

This procedure prepares a private inventory for the Lenovo Miix 520. No owner-specific AML, DSDT, SSDT, IORegistry dump, SMBIOS data or serial number belongs in this public repository.

## Required private inputs

Collect from the exact machine and BIOS revision:
- full ACPI table dump (DSDT and every SSDT) from a native boot environment;
- BIOS version and settings relevant to graphics, USB, virtualization and sleep;
- PCI device inventory and USB topology;
- existing working Sonoma EFI archive, including config.plist, ACPI, kext versions and USB map.

Keep an untouched copy of every original file. Record SHA-256 hashes and the capture date. Do not mix dumps from different BIOS versions.

## AML inventory

On Linux, install ACPICA tools and dump the firmware tables as separate binary files:

```sh
sudo apt install acpica-tools
mkdir -p ~/miix520-acpi-dump
cd ~/miix520-acpi-dump
sudo acpidump -b
```

`acpidump -b` commonly produces `.dat` files such as `dsdt.dat` and `ssdt*.dat`. `acpi_headers.py` checks all standard ACPI tables in `.dat`/`.aml` files and handles FACS separately (FACS has no checksum field). `acpi_inventory.py` selects only DSDT and SSDT signatures for iASL decompilation, ignoring FADT/APIC/HPET/FACS and other table types. Do not rename or modify the original captures.


Before decompilation, the offline header utility can check table signatures, declared lengths, checksums, duplicate table identities and SHA-256 fingerprints without interpreting AML:

```sh
python3 scripts/acpi_headers.py /private/path/ACPI \
  --output /private/path/acpi-headers.json
```

The report is private machine evidence. Keep it out of public issues if it includes unredacted paths or identifiers.


Install ACPICA tools (package `acpica-tools` on Ubuntu), then run:

```sh
python3 scripts/acpi_inventory.py /private/path/ACPI \
  --output /private/path/acpi-inventory.json \
  --dsl-dir /private/path/decompiled
```

Without `--dsl-dir`, the DSL files are temporary and removed when the command exits; provide it to retain a private decompilation. The script does not modify input AML.

Review:
1. DefinitionBlock signature, OEM ID/table ID and revision.
2. Namespace scopes and duplicate device paths.
3. External declarations and unresolved references.
4. Existing `_STA`, `_CRS`, `_DSM`, `_PRW`, `_PTS`, `_WAK`, `_OSI` methods.
5. EC, I2C, GPIO, USB, battery, backlight, touch digitizer and power resources.
6. Existing patches and SSDTs before considering any new override.

## Merge policy

- Do not copy all SSDTs from OCBoot and Sonoma into one EFI.
- Do not apply generic renames until the actual namespace and references are inspected.
- Prefer the minimum number of device-specific SSDTs.
- Compile every changed DSL with the same ACPICA toolchain and inspect warnings.
- Compare the resulting namespace and patch effects with the unmodified firmware tables.
- Validate OpenCore config with the exact matching `ocvalidate`.
- Test from external USB with a known-good recovery EFI available.

## Current limitation

The repository currently has no owner-specific ACPI dump or working Sonoma EFI archive available in its tracked files. The inventory tool and CI are ready, but no hardware-specific ACPI merge has been performed or claimed.
