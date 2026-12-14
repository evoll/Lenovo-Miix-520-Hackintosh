# Lenovo Miix 520 Hackintosh — macOS 15 Sequoia

> **Status: research / pre-alpha. No bootable EFI has been validated or released.**

OpenCore-based macOS Sequoia research and reproducible EFI build project for the **Lenovo Miix 520-12IKB** (Core i7-8550U, Intel UHD Graphics 620, 16 GB RAM) with aftermarket **Intel BE200** Wi-Fi/Bluetooth and **Fibocom L850-GL** LTE. Aim: use native macOS services where feasible, with minimal documented hardware patches.

## Priorities

1. Safe boot and hardware-specific ACPI / graphics / audio / power management.
2. Touchscreen, detachable keyboard, trackpad, active pen and sleep/wake.
3. Native macOS Wi-Fi UI using a compatible Intel BE200 driver, and Bluetooth integration.
4. Investigate L850-GL USB/PCIe mode, LTE connectivity and GNSS; avoid promising unverified functionality.
5. Maintain bilingual documentation, independently validated EFI artifacts and reproducible builds.

## Compatibility

All device functionality is **unverified on this particular machine**. See [COMPATIBILITY.md](COMPATIBILITY.md) and the [sanitized audit of the supplied Sonoma EFI](docs/SONOMA-BASELINE-AUDIT.md) and [kext migration audit](docs/KEXT-MIGRATION-AUDIT.md) and [Sequoia Core merge plan](docs/SEQUOIA-CORE-MERGE-PLAN.md). Installation requires original ACPI dumps, an inventory of PCI/USB devices, BIOS version, SSD model and empirical tests. Wi-Fi 7, AirDrop, LTE and GNSS are research topics, not guaranteed features.

## Sources and acknowledgements

- [acai66 Lenovo Miix 520](https://github.com/acai66/lenovo-miix-520-hackintosh)
- [louniss Lenovo Miix 520 Ventura](https://github.com/louniss/lenovo-miix-520-ventura)
- [Dortania OpenCore Install Guide](https://dortania.github.io/OpenCore-Install-Guide/)
- [Eric-AirportItlwm (Intel BE200)](https://github.com/Ersiter/Eric-AirportItlwm)
- [FibocomModem (experimental macOS L850/L860)](https://github.com/karnadii/FibocomModem)

**Do not install third-party EFI bundles blindly.** Review provenance, license and compatibility for each component. Generate unique SMBIOS values locally; never commit identifiers or serial numbers. Back up your Windows installation, recovery media and EFI partition before testing. macOS licensing may restrict installation on non-Apple hardware.

Русская документация: [README_RU.md](README_RU.md).
