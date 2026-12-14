# Sonoma EFI baseline audit

## Source handling

The owner-provided archive `EFI_Miix520_Sonoma144_Work_26102024.zip` was inspected locally. ZIP integrity testing passed. The archive contains an EFI tree only (245 file entries); no original archive, `config.plist`, AML binary, serial number, UUID, MLB, ROM, or other SMBIOS identifier has been copied into this repository.

The archive name identifies it as the owner's Sonoma 14.4 work EFI, but the precise OpenCore build number cannot be established reliably from the supplied `OpenCore.efi` binary alone. Do not infer the OpenCore version from kext versions or the archive name.

## Inventory

- `EFI/OC/config.plist`: 101,436 bytes.
- ACPI: seven enabled AML tables: `MIIX520_FPNT.aml`, `SSDT-ALS0.aml`, `SSDT-EXT4-WakeScreen.aml`, `SSDT-GPRW.aml`, `SSDT-I2C1_TPL1.aml`, `SSDT-OLARILA-MOBILE.aml`, `SSDT-USBX.aml`.
- ACPI patches: 10 total, six enabled; ACPI table deletion entries are disabled.
- Kernel/Add: 36 entries, 32 enabled in the source config.
- UEFI/Drivers: 21 entries, 20 enabled.
- Kernel/Patch: seven entries, all disabled.
- SMBIOS: `MacBookPro15,2`; unique identity fields are populated in the source and intentionally omitted from this report.

The archive contains no DSDT or raw firmware ACPI dump, and no matching DSL source for the seven AML tables. Table headers were inspected, but AML semantics and namespace interactions have not yet been decompiled or validated.

## Hardware-specific settings found

The source config has an Intel iGPU DeviceProperties entry at `PciRoot(0x0)/Pci(0x2,0x0)`, including:
- `AAPL,ig-platform-id`: `0000C087` (Data).
- `device-id`: `16590000` (Data).
- Connector 1 framebuffer data and enable flag.
- Connector 2 framebuffer data and enable flag.
- `framebuffer-fbmem`, `framebuffer-stolenmem`, and `framebuffer-patch-enable`.

The source boot arguments include verbose/debug flags, `alcid=3`, `-vi2c-force-polling`, `igfxonln=1`, `igfxagdc=0`, and `-wegnoegpu`. These values are recorded as source observations, not endorsed settings for Sequoia.

## Findings requiring action

### 1. Kext dependency order

In the source `Kernel/Add`, `VoodooI2C.kext` is listed before its declared non-Apple dependencies:
- `org.coolstar.VoodooGPIO`;
- `com.alexandred.VoodooI2CServices`.

The local dependency audit reproduces this as a load-order finding. The candidate builder now offers `--sort-kexts`, which performs a stable topological ordering of enabled kexts and rejects missing dependencies or cycles. It is opt-in so the validated OCBoot baseline's existing order is preserved. Use it for this Sonoma source candidate; the original EFI remains untouched.

### 2. Framebuffer connector 2 property type

The source stores `framebuffer-con2-alldata` as a plist String containing a hex-looking byte sequence, while the corresponding connector 1 property and the other binary framebuffer properties are plist Data. The candidate builder converts only unambiguous hex strings for a small allowlist of known binary iGPU properties into plist Data. Malformed strings fail closed. The source config is not modified.

### 3. ACPI provenance and scope

`SSDT-OLARILA-MOBILE.aml` carries an Olarila OEM table ID. The table name/header alone does not establish what it patches or whether it is appropriate for this exact BIOS. It must be decompiled and reviewed alongside the other six SSDTs and a fresh firmware ACPI dump before carrying it into a new EFI.

### 4. Experimental radios

The initial Sequoia core profile must not assume the source's AirportItlwm or Intel Bluetooth stack works with the installed BE200. The candidate builder disables AirportItlwm, IntelBluetoothFirmware, IntelBTPatcher, and BlueToolFixup in its isolated core profile. The source remains unchanged; Wi-Fi and Bluetooth require a separate driver/OS-version compatibility investigation and device test.

### 5. Driver and patch review

The source enables both `Ext4Dxe.efi` and `ext4_x64.efi`; their provenance and whether both are needed should be checked. Legacy or experimental items such as `USBInjectAll.kext`, `XHCI-unsupported.kext`, and the custom RTC/HPET/GPRW patches must not be blindly carried forward. The disabled source entries remain disabled unless device evidence justifies otherwise.

The project static audit of the unmodified archive found exactly three findings:
1. `framebuffer-con2-alldata` is a plist String instead of Data.
2. `VoodooI2C.kext` is ordered before `com.alexandred.VoodooI2CServices`.
3. `VoodooI2C.kext` is ordered before `org.coolstar.VoodooGPIO`.

All enabled ACPI and UEFI driver paths, active kext Info.plists, and active kext executables referenced by the config were present. No duplicate active kext bundle identifiers were found. After applying the candidate-only Data normalization and dependency ordering, the equivalent local static audit returned zero findings. This does not substitute for matching `ocvalidate` against the migrated owner config.

### Private local candidate reproduction

The candidate builder was rerun against the materialized owner ZIP (not the public OCBoot archive) with `--sort-kexts`. The output candidate passed the project's static audit with **0 findings**. The source archive remained unchanged.

The candidate diff was limited to:
- four experimental radio entries disabled: `AirportItlwm.kext`, `IntelBluetoothFirmware.kext`, `IntelBTPatcher.kext`, `BlueToolFixup.kext`;
- `framebuffer-con2-alldata` converted from the original hex string to plist Data, preserving the exact 12 bytes `02040a000008000087010000`;
- enabled `Kernel/Add` entries reordered dependency-first, including the two nested VoodooI2C plugins before `VoodooI2C.kext`.

The candidate's OpenCore binaries, ACPI entries, UEFI entries, graphics platform/device IDs, other framebuffer bytes and PlatformInfo/SMBIOS values were preserved byte-for-byte/value-for-value. Because the candidate retains the owner's SMBIOS identity and original OpenCore binaries, it remains private and is **not** a Sequoia-ready or boot-tested EFI. No EFI was installed on hardware.

## Comparison with upstream Miix 520 work

Two upstream references were checked against this archive:

- [acai66/lenovo-miix-520-hackintosh](https://github.com/acai66/lenovo-miix-520-hackintosh) documents an i5-8250U / UHD 620 / 16 GB / ALC298 configuration and BIOS 6NCN35WW. Its README reports touchscreen and active stylus support, but no I2C pressure sensitivity, camera, or fingerprint support. It documents historical touchscreen/touchpad coexistence and detachable-keyboard wake issues. Its OpenCore config has `MIIX520_FPNT.aml` disabled and describes it as a Windows fingerprint fix after BIOS updates.
- [louniss/lenovo-miix-520-ventura](https://github.com/louniss/lenovo-miix-520-ventura) documents an i5-8250U / UHD 620 / 8 GB / ALC298 / Intel 8265 configuration and BIOS 6NCN39WW. Its v3.0 README reports macOS 13.5 Beta 2; says the touchscreen/touchpad and type-cover wake issues were resolved by 31 May 2023; and still lists lid-close sleep, I2C pressure sensitivity, camera, and fingerprint as not working. Its config uses the same seven AML filenames found in the supplied archive and enables `MIIX520_FPNT.aml`.

These upstream machines are not identical to the project inventory's i7-8550U target. The BIOS revisions also differ. This is evidence that the supplied archive descends from the louniss configuration family, not proof that every SSDT or patch matches the owner's firmware.

The two upstream configs disagree on whether `MIIX520_FPNT.aml` should be enabled. Do not toggle it solely from its filename or the older README comment; decompile the AML and compare the actual BIOS/DSDT before deciding. Likewise, the supplied `VoodooI2CHID.kext` contains the Multitouch HID Event Driver personality. The 2020 upstream README advised removing it for a touchpad/touchscreen conflict, while the 2023 derivative reports that conflict fixed. Preserve the current kext unchanged until testing the actual digitizer and type-cover trackpad together.

### Graphics profile and OCBoot baseline divergence

The supplied config sets `AAPL,ig-platform-id` to `0000C087` and `device-id` to `16590000`. The current Dortania Clover laptop guide lists `0000C087` for UHD 620 and recommends `87C00000` as its device-id value, while the older legacy laptop guide lists `16590000` as a recommended UHD 620 device-id with the same platform-id. The supplied profile therefore matches the legacy device-id choice, not the current guide's device-id recommendation. Do not silently change this pair: retain both values in the private candidate until the actual iGPU PCI ID, BIOS DVMT allocation, connector mapping and boot behavior are checked.

The pinned OCBoot Miix 520 baseline uses `AAPL,ig-platform-id=00001659` and `device-id=16590000`. Its published hardware is i5-8250U, 8 GB, BIOS 6NCN39WW, WDC SN520 and Broadcom BCM94352HMB; its touchscreen could not be verified because the test unit had a damaged display flex cable. That differs from this project's recorded i7-8550U / 16 GB / Intel BE200 target. The OCBoot profile is useful as a clean Sequoia/OpenCore 1.0.8 core, but its graphics, USB map, Wi-Fi and ACPI must not replace the owner's device-specific settings without evidence.

### OpenCore ACPI patch scope — important risk found

The owner config's active patch entries were rechecked against the official OpenCore 1.0.8 configuration schema. OpenCore processes ACPI patches before it adds the configured SSDTs. Zero-filled `TableSignature` and `OemTableId` fields are wildcard matches; `Count=0` means patch every occurrence found. The empty `Base` field supplies no namespace-path restriction. See the official [OpenCore Configuration reference](https://github.com/acidanthera/OpenCorePkg/blob/master/Docs/Configuration.tex).

Consequently, the active Sonoma patches are not as narrowly scoped as their comments suggest:

| Patch | Actual configured scope | Review required |
|---|---|---|
| Battery method byte replacement | No table signature/OEM/path restriction; all matching occurrences in firmware tables | Identify exact target method and number of matches in the actual DSDT/SSDT set |
| TIMR IRQ 0 | Zero signature/OEM wildcards; `Count=0` | Confirm exact table and resource descriptor before applying |
| RTC IRQ 8 | Zero signature/OEM wildcards; `Count=0` | Confirm exact table and resource descriptor before applying |
| HPET `_CRS` → `XCRS` | Zero signature/OEM wildcards; `Count=0`; not restricted to HPET by config | High priority: could rename matching resource methods outside HPET |
| `_OSI` → `XOSI` | Global wildcard rename over firmware tables; `Count=0` | Intentional OSI proxy pattern, but inspect all firmware references and the XOSI SSDT together |
| GPRW → XPRW | Zero signature/OEM wildcards; `Count=1` | Confirm which firmware table's first matching method is changed |

OpenCore applies these patches to the firmware ACPI tables before loading the seven added SSDTs. This ordering is important: the GPRW patch can rename the firmware method that `SSDT-GPRW.aml` then calls, while the added `SSDT-GPRW.aml` itself is not the patch target. Likewise, the `XOSI` SSDT is added after the firmware `_OSI` rename, avoiding an assumption that its own `XOSI` method body is also rewritten.

**Do not carry these six patches into the Sequoia EFI unchanged.** Obtain a fresh DSDT and all firmware SSDTs from the exact BIOS, map each byte pattern to its table and namespace path, then narrow the patch fields (TableSignature/OemTableId/Base/Count) or replace the patch with a targeted SSDT where possible. The known-booting Sonoma result does not prove that the same broad patches are safe on a different BIOS or OpenCore version.

## Exact AML provenance comparison

The seven AML binaries from the owner's ZIP were compared byte-for-byte with the seven same-named AML files in the public `louniss/lenovo-miix-520-ventura` repository. The comparison used Git's canonical blob SHA-1 calculation (`SHA1("blob " + byte_length + NUL + file_bytes)`), not filenames or ACPI header fields alone. **All seven Git blob IDs match exactly**:

| File | Git blob SHA-1 | ACPI OEM ID / table ID |
|---|---|---|
| `MIIX520_FPNT.aml` | `5d6c12c532455e6a6d68efc0862c86d86d18f167` | `hack / FPNT` |
| `SSDT-ALS0.aml` | `02eb963c2eefe07d86cebf216eda7b3bc4844a67` | `ACDT / ALS0` |
| `SSDT-EXT4-WakeScreen.aml` | `633a49c78cab35eb14cd2aca170f146567e73351` | `hack / EXT4` |
| `SSDT-GPRW.aml` | `2d6caa9490ff9c50e09d212e9cc1fc8f104a8c77` | `hack / _GPRW` |
| `SSDT-I2C1_TPL1.aml` | `28374f3234443e6a8cb27f50f083031c27bae37e` | `hack / OCWork` |
| `SSDT-OLARILA-MOBILE.aml` | `7446513819de3985212955bd341a269945c7cf0b` | `Apple / Olarila` |
| `SSDT-USBX.aml` | `5e4a33536660711867034e13fb741f71b765c3bf` | `APPLE / SsdtEC` |

Every table has the expected `SSDT` signature, its declared length equals the file length, and its ACPI checksum is valid (sum modulo 256 equals zero). The table header reports ACPICA creator `INTL`; compiler revision differs for the GPRW, Olarila, and other tables as shown by the binary headers. These results establish exact AML provenance from the Louniss Ventura EFI, not correctness for this device's BIOS or Sequoia.

A printable string scan (not a substitute for AML decompilation) exposed useful review targets:
- `MIIX520_FPNT.aml` references `_SB.PCI0.SPI1`, GPIO and a `SYNA8005` Synaptics fingerprint sensor.
- `SSDT-I2C1_TPL1.aml` references I2C1/GPIO, HID digitizer paths, Wacom identifiers `WCOM513B`–`WCOM513F`, and `OCOC513F`.
- `SSDT-EXT4-WakeScreen.aml` references the embedded controller's `LID0` and `PWRB` paths.
- `SSDT-GPRW.aml` contains GPRW/XPRW symbols; the source config also enables a GPRW-to-XPRW rename patch.
- `SSDT-OLARILA-MOBILE.aml` references CPU, GFX0, LPCB, SBUS, PNLF, MCHC and several Olarila helper symbols.
- `SSDT-USBX.aml` declares a USBX device and USB sleep/wake power properties.
- `SSDT-ALS0.aml` declares an ACPI0008 ambient-light sensor device.

Do not infer that the fingerprint sensor, touch pressure, camera, or sleep works from these names. The AMLs still require full `iasl` decompilation and namespace review against a fresh dump from the owner's actual BIOS.

### ACPI configuration delta versus the exact AML source repository

The Louniss public config enables the same seven AML tables, in the same order, but its `ACPI/Patch` array is empty. The owner's Sonoma config enables six of ten binary ACPI patches:
1. battery method byte-pattern patch;
2. TIMR IRQ 0 patch;
3. RTC IRQ 8 patch;
4. HPET `_CRS` to `XCRS` rename;
5. global `_OSI` to `XOSI` rename;
6. GPRW method rename to XPRW (one match).

The other four owner patches (`_DSM`, SAT0, LPC, and EC `_REG`) are disabled. The enabled patches are therefore not part of the public Louniss AML/config baseline even though all seven AML binaries are identical. Treat these six patches as owner-Sonoma-specific deltas; do not copy them into the Sequoia candidate until the actual firmware DSDT and SSDTs confirm each find pattern, target method and intended effect. In particular, global `_OSI` renaming changes OS detection throughout the namespace and must be checked against every loaded SSDT. The GPRW rename also needs to be evaluated together with the custom `SSDT-GPRW.aml`.

### Decompiled AML findings (CI, 2026-12-14)

The pinned public Louniss AML set (byte-identical to the owner's seven tables) was decompiled in GitHub Actions with ACPICA iASL **20251212**. All **7/7** table headers passed length/checksum checks and all **7/7** AML files decompiled with exit code zero. The toolchain run also passed all **22** Python tests (including the hash-gated deduplication tests). This is a successful disassembly, not a compile test or a namespace-load test.

The decompiled source confirms:
- `MIIX520_FPNT.aml` declares `_SB.PCI0.SPI1.FPNU`, `_HID="SYNA8005"`, the Synaptics fingerprint sensor description, `_STA` and `_CRS`.
- `SSDT-I2C1_TPL1.aml` declares `_SB.PCI0.I2C1.TPS1`, HID-compatible I2C devices `WCOM513B` through `WCOM513F`, and an `OCOC513F` device with `_CID="PNP0C50"`, `_DSM`, `_STA` and `_CRS`.
- `SSDT-GPRW.aml` declares a `GPRW` method and a `GLAN._PRW` method which calls `XPRW`; this explains the dependency on a matching firmware GPRW rename.
- `SSDT-EXT4-WakeScreen.aml` references the firmware `LID0` and `PWRB` objects.
- `SSDT-OLARILA-MOBILE.aml` defines a broad set of mobile-laptop objects, including PNLF, MCHC, DMAC, PMCR, SBUS, EC, USBX and ALS0.
- The dedicated `SSDT-USBX.aml` and `SSDT-ALS0.aml` also define USBX and ALS0 respectively. The two Olarila device blocks are **identical after whitespace normalization** to the blocks in the dedicated USBX and ALS0 tables (same `_ADR`, `_DSM`, `_STA`, `_HID`, `_CID`, `_ALI` and `_ALR` values). Thus the enabled set loads the same `\\_SB.USBX` and `\\_SB.ALS0` definitions twice: Olarila is first in `ACPI/Add`, followed later by the dedicated tables. This is redundant and may cause namespace duplicate-load errors; confirm with ACPICA `acpiexec` and the real firmware DSDT before disabling either entry.
- `SSDT-ALS0.aml` declares an `ACPI0008` ambient-light sensor device.

The toolchain workflow has now been updated to retain the decompiled DSL as a short-lived CI artifact from the public upstream repository for detailed review. No owner-specific AML, DSDT, SMBIOS or private archive is uploaded to GitHub.

### ACPICA namespace-load result

The CI diagnostic loaded the seven public SSDTs together with ACPICA `acpiexec` in namespace-only mode, without the owner's OEM DSDT. It reported:
- `AE_ALREADY_EXISTS` for `\\_SB.ALS0`;
- `AE_ALREADY_EXISTS` for `\\_SB.USBX`.

The other `AE_NOT_FOUND` messages are expected in this incomplete test because the OEM DSDT and firmware namespace objects are absent. They cannot be used to judge I2C, EC, GPIO or wake compatibility. The follow-up ACPICA run with only those two standalone tables omitted exited successfully and contained **no `AE_ALREADY_EXISTS`** errors. This isolates the duplicate namespace errors to the standalone ALS0/USBX tables in the exact reviewed set. `AE_NOT_FOUND` references remain in the reduced test because it has no OEM DSDT; the complete DSDT+SSDT load test remains pending.

The candidate builder now has an explicit `--deduplicate-olarila-acpi` option. It checks SHA-256 against the three reviewed AML binaries before disabling only the standalone ALS0 and USBX entries; it fails closed if any file differs. This is opt-in and does not alter the source EFI. Do not enable the option for a different Olarila/SSDT revision without repeating the binary and namespace review.

## Reproducing the private candidate check

On a local machine with Python 3:

```sh
unzip EFI_Miix520_Sonoma144_Work_26102024.zip -d ~/miix520-private/source
python3 scripts/build_core.py \
  ~/miix520-private/source/EFI_Miix520_Sonoma144_Work_26102024/EFI \
  ~/miix520-private/candidate --sort-kexts
python3 scripts/audit_efi.py ~/miix520-private/candidate --kernel 24.0.0
```

Keep both directories private: the candidate retains the source SMBIOS identity values. This command makes a static candidate only; it does not replace the old OpenCore binaries, migrate the plist to the 1.0.8 schema, compile/review the AML, or establish that the candidate boots Sequoia. Do not copy it to the device EFI partition.

For a separate candidate variant that also disables the two hash-verified duplicate ACPI entries, add `--deduplicate-olarila-acpi`:

```sh
python3 scripts/build_core.py \
  ~/miix520-private/source/EFI_Miix520_Sonoma144_Work_26102024/EFI \
  ~/miix520-private/candidate-acpi-deduplicated \
  --sort-kexts --deduplicate-olarila-acpi
```

This variant is for comparison and namespace diagnostics only. It is not a recommendation to replace the owner's current Sonoma EFI until the exact firmware DSDT has been collected and the full table set tested.

## Current reproducible checks

The updated candidate tooling:
- checks referenced ACPI and UEFI driver files;
- checks active kext bundle paths, executable paths, duplicate identifiers and dependency order;
- checks known binary iGPU property types;
- optionally reorders enabled kexts by declared dependencies with `--sort-kexts`;
- normalizes only unambiguous hex-string values for known binary framebuffer properties in the candidate.

This is static inventory and configuration hygiene only. It is not a matching `ocvalidate` result for the supplied config, an ACPI compile result, or a hardware boot test. The next required inputs are the device's exact BIOS version, a fresh ACPI dump, PCI/USB inventory, SSD model, and confirmation of which Sonoma functions were actually working.
