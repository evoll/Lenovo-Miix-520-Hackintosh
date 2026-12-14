# Research sources and provenance

The following sources are **leads**, not proof of compatibility with this device or macOS build.

- Original Miix 520 OpenCore work and historical hardware notes: https://github.com/acai66/lenovo-miix-520-hackintosh
- Ventura-era Miix 520 derivative and 2023 hardware notes (AML comparison pinned to commit `c4b4fa2c8604656404bf2dc5f80705397f4269d0`): https://github.com/louniss/lenovo-miix-520-ventura
- Ventura-era derivative: https://github.com/louniss/lenovo-miix-520-ventura
- OpenCore documentation: https://dortania.github.io/OpenCore-Install-Guide/
- UHD 620 framebuffer/property reference (current Dortania laptop guide): https://github.com/dortania/clover-laptop-guide/blob/master/prepare-install-macos/display-configuration.md
- UHD 620 reference (legacy Dortania laptop guide): https://github.com/dortania/vanilla-laptop-guide-legacy/blob/master/OpenCore/config-laptop.plist/kaby-lake.md
- OCBoot Miix 520 baseline profile and hardware limitations: https://ocboot.com/lenovo-miix-520-12ikb-hackintosh-efi/
- OpenCore releases: https://github.com/acidanthera/OpenCorePkg/releases
- BE200 driver investigation: https://github.com/Ersiter/Eric-AirportItlwm (choose a release specifically compiled for macOS 15.2–15.3 versus 15.4+ as applicable).\n- BE200 Sequoia Fix31 release (tag `FIX31-20261109`): https://github.com/Ersiter/Eric-AirportItlwm/releases/tag/FIX31-20261109
- WWAN experimental macOS driver: https://github.com/karnadii/FibocomModem
- Intel Bluetooth driver: https://github.com/OpenIntelWireless/IntelBluetoothFirmware
- AppleALC: https://github.com/acidanthera/AppleALC
- VoodooI2C: https://github.com/VoodooI2C/VoodooI2C

Before reusing code or binaries, verify upstream version, hash, signing requirements, license, dependency list, and exact OS version. Keep experimental WWAN/AWDL additions isolated from a stable EFI.
