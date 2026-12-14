# Sequoia Core CI verification

Updated 2026-12-14 after inspecting GitHub Actions job logs.

## Verified in GitHub Actions

Workflow run: https://github.com/evoll/Lenovo-Miix-520-Hackintosh/actions/runs/49244925143

- Runner: Ubuntu 24.04.
- Downloaded OCBoot baseline archive from its upstream `latest` release URL.
- SHA-256 observed and enforced by the workflow: `62f47c82db4c9a510b3320843a7ca96f2bc7e8b7a81f5549d624f6c58dd9cc88`.
- `7z t` archive integrity test passed; extraction passed.
- Exactly one `EFI/OC/config.plist` found; required OpenCore and BOOT EFI binaries present.
- Baseline `OpenCore.efi` compared byte-for-byte with the official OpenCore 1.0.8 release binary.
- `scripts/build_core.py` created an isolated temporary candidate and disabled the configured experimental radio kext entries.
- `scripts/audit_efi.py` passed.
- Matching OpenCore 1.0.8 `ocvalidate.linux` passed against the candidate config.
- Temporary baseline and candidate were deleted at job completion. No EFI artifact was uploaded.

## Project unit tests

Workflow run: https://github.com/evoll/Lenovo-Miix-520-Hackintosh/actions/runs/49244969765

Three tests passed:
- inclusive Darwin kernel bounds;
- disabled kext entries are excluded;
- Core builder disables experimental radio entries without modifying the source config.

## Important scope limitations

This CI verifies archive extraction, OpenCore binary version matching, static file/dependency checks, the builder's tested behavior, and config schema validation. It does **not** prove that the EFI boots on a Lenovo Miix 520.

The temporary candidate is copied from the public OCBoot baseline, not yet merged with the owner's private Sonoma EFI. Its SMBIOS identifiers are retained inside the ephemeral runner candidate; the candidate is not uploaded or published. The workflow removes it after validation.

Still outstanding:
- merge and review owner Sonoma ACPI, UHD 620 framebuffer, USB map and touch configuration;
- decompile and compare ACPI tables using `iasl`;
- obtain actual Miix 520 PCI/USB IDs and USB topology;
- test BE200 Wi-Fi and Bluetooth on the actual device;
- test Fibocom L850 USB mode, LTE data path and GNSS separately;
- physical boot, sleep/wake, audio, battery, touch and recovery tests.

No stable or alpha EFI release is claimed by this report.
