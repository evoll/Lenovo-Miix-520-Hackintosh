# Sequoia Core merge plan and candidate status

**Reference date:** 2026-12-14  
**Base:** pinned public OCBoot Lenovo Miix 520 EFI with OpenCore 1.0.8  
**Hardware source:** private owner Sonoma 14.4 EFI archive

## Merge policy

The OCBoot EFI is the modern Core base. The owner Sonoma EFI is used only as a source of narrowly selected hardware settings.

Copied from the owner EFI:
- iGPU properties at `PciRoot(0x0)/Pci(0x2,0x0)`: platform ID, device ID, framebuffer memory settings, and connector 1/2 data and enable properties;
- audio layout is not present in the owner DeviceProperties entry, so OCBoot's existing `layout-id=3` is retained;
- owner boot-argument tokens are merged into the OCBoot boot arguments, with source values taking precedence when the same key exists;
- CPU display-name spoof is changed from the OCBoot i5-8250U label to `Intel(R) Core(TM) i7-8550U CPU @ 1.80GHz`;
- private SMBIOS identity fields are copied only when the explicit `--copy-smbios` flag is used.

Kept from OCBoot:
- ACPI/Add and ACPI/Patch arrays;
- Kernel/Add, Kernel/Patch, Kernel/Quirks and all kext binaries;
- Booter, UEFI, Misc and other OpenCore schema settings;
- its modular EC/USBX, battery, I2C, wake, brightness and USB profile.

The source's broad ACPI patch set, Olarila AML, Kernel/Add array and old kext binaries are **not** copied. Experimental radio entries in the OCBoot config are disabled in this offline Core candidate; BE200 Wi-Fi/Bluetooth is a separate profile step.

## Reproducible builder

`scripts/merge_miix_hardware.py` performs this selective merge. It:
- requires both configs to use the same SMBIOS model (`MacBookPro15,2`);
- copies only the allowlisted iGPU/framebuffer keys and audio `layout-id`;
- merges boot-argument tokens without duplicate keys;
- updates the CPU name to i7-8550U;
- keeps SMBIOS identity private unless `--copy-smbios` is explicitly supplied;
- leaves the owner ACPI and Kernel/Add arrays untouched;
- disables radio kext entries for the offline Core profile;
- normalizes the source connector-2 hex string to plist Data;
- runs the static EFI audit against Darwin 24.0.0.

Example (run locally; both input trees should remain private):

```sh
python3 scripts/merge_miix_hardware.py \
  /path/to/owner/EFI \
  /path/to/ocboot/EFI \
  /path/to/private-sequoia-candidate/EFI \
  --copy-smbios
```

Omit `--copy-smbios` to leave the Core baseline's blank SMBIOS fields untouched. Never publish a candidate containing the owner's serial, MLB, ROM or UUID.

## Current local candidate result

A private candidate was built from the actual owner Sonoma archive and the pinned OCBoot EFI artifact. The result:
- passed the project's static audit with **0 findings**;
- preserved the OCBoot ACPI, Kernel/Patch, UEFI, Booter and Kernel/Add structures;
- used the owner iGPU profile `0000C087 + 16590000`;
- preserved the owner's connector bytes and normalized connector 2 to Data;
- retained OCBoot audio `layout-id=3` and merged owner `alcid=3`/I2C/graphics boot arguments;
- updated the CPU display name to i7-8550U;
- disabled all AirportItlwm and Intel Bluetooth entries pending the dedicated BE200 profile;
- left both source trees unchanged.

This is a **private static candidate only**. It has not yet been validated by matching `ocvalidate` against the merged config or booted on the physical tablet. The GitHub workflow ran the same merge against a synthetic owner fixture and validated the result with matching OpenCore 1.0.8 `ocvalidate` successfully (run `49265632099`). This validates the merge logic and schema shape; it does not substitute for validating the private candidate itself.

## Remaining blockers before a hardware boot test

1. Confirm the tablet's exact BIOS version and collect a fresh full DSDT/SSDT dump.
2. Run the full OCBoot DSDT+SSDT namespace test against that dump; review EC, I2C, GPRW, PTSWAK, battery and USB paths.
3. Confirm actual PCI IDs for the UHD 620 and wireless card, plus the Bluetooth USB ID.
4. Verify the USB port map; OCBoot's USBPorts.kext belongs to its documented i5-8250U test unit and must not be assumed correct for this i7-8550U unit.
5. Add the verified BE200 Fix31 Sequoia kext in a separate test profile and test Wi-Fi/Bluetooth independently.
6. Test display/eDP, touch, stylus, type-cover keyboard/trackpad, audio, battery, brightness, SD reader, sleep and wake.

Do not install this candidate over the working EFI until the full firmware ACPI review and physical validation are complete.
