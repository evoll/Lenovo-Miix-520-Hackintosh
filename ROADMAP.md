# Roadmap

## 0.1.0 — Discovery and build foundation
- [x] Establish repository and hardware inventory.
- [x] Add source links and unverified compatibility matrix.
- [ ] Obtain actual BIOS version, PCI/USB IDs, SSD model, ACPI dumps.
- [x] Inspect the owner-provided Sonoma EFI archive locally and publish a sanitized audit; retain all unique identifiers privately.
- [x] Add private AML inventory/decompilation utility and documented ACPI review procedure.
- [x] Verify all seven owner SSDTs are byte-identical to the Louniss Ventura EFI; validate ACPI headers, lengths and checksums.
- [x] Successfully decompile the exact same seven AML binaries with iASL 20251212; record wildcard ACPI patch scope and potential duplicate USBX/ALS0 namespace declarations.
- [x] Confirm `AE_ALREADY_EXISTS` collisions for duplicate ALS0/USBX tables in SSDT-only ACPICA loading; add hash-gated candidate-only deduplication.
- [x] Compare owner AML hashes and enabled ACPI profile with OCBoot; identify shared tables and divergent GPRW/USBX/EC/PTS wake profiles.
- [x] Audit the related ThinkPad X1 Tablet Gen 3 reference and document portable diagnostic approaches versus nonportable SSDT/USB/iGPU/audio patches.
- [ ] Complete semantic AML/namespace review and audit existing OpenCore patches against the exact BIOS.
- [x] Build an ephemeral Sequoia Core candidate from the pinned OCBoot baseline; matching OpenCore 1.0.8 ocvalidate passes in CI.
- [x] Inventory active owner kext versions and identify current Sequoia migration candidates without changing the source EFI.
- [ ] Build a private Sequoia kext set from current compatible releases; preserve device-specific input, audio and EC behavior.
- [x] Implement selective owner-to-Core merge and build a private candidate with owner iGPU/boot-args/SMBIOS settings; static audit reports zero findings.
- [ ] Validate the merged candidate with matching OpenCore 1.0.8 `ocvalidate` and then on the physical tablet.
- [ ] Validate config with matching `ocvalidate` and perform cold-boot tests.

## 0.2.0 — Core system
- [ ] Internal 1920×1200 panel and iGPU Metal hardware acceleration.
- [ ] Audio, microphone, backlight controls, battery readout.
- [ ] Exact USB port map, SSD behavior, CPU power management.

## 0.3.0 — Tablet experience
- [ ] Detachable keyboard / trackpad, I2C multi-touch and pen.
- [ ] Power button, lid state, hotplug and sleep/resume.

## 0.4.0 — Radios and connectivity
- [x] Identify current BE200 Sequoia Fix31 package and verify its Info.plist match for PCI ID 8086:272B.
- [ ] Test BE200 Sequoia Wi-Fi and Bluetooth on the actual device; capture PCI and USB IDs first.
- [ ] Research L850-GL interface mode; test LTE without untrusted firmware changes.
- [ ] Investigate GNSS, AirDrop and continuity limitations.

## 1.0.0 — Stable hardware-verified release
- [ ] Multiple full cold boots and sustained operation.
- [ ] Baseline battery/sleep measurements, OTA and recovery tests.
- [ ] Diagnostics, changelog, hashes and reproducible release builds.

Versions mark milestones **after tests**, not assumed functional status.
