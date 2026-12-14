# Research sources and provenance

The following sources are **leads**, not proof of compatibility with this device or macOS build.

- Original Miix 520 OpenCore work and historical hardware notes: https://github.com/acai66/lenovo-miix-520-hackintosh
- Ventura-era Miix 520 derivative and 2023 hardware notes (AML comparison pinned to commit `c4b4fa2c8604656404bf2dc5f80705397f4269d0`): https://github.com/louniss/lenovo-miix-520-ventura
- Current Dortania OpenCore Kaby Lake/Kaby Lake-R laptop guide, including UHD 620 `AAPL,ig-platform-id` and `device-id` values: https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/kaby-lake.html
- Additional UHD 620 framebuffer reference from the Clover laptop guide (not the primary OpenCore reference): https://github.com/dortania/clover-laptop-guide/blob/master/prepare-install-macos/display-configuration.md
- Archived legacy Dortania Kaby Lake OpenCore guide: https://github.com/dortania/vanilla-laptop-guide-legacy/blob/master/OpenCore/config-laptop.plist/kaby-lake.md
- Related ThinkPad X1 Tablet Gen 3 comparison (methodology only, hardware-specific AML not portable): [docs/THINKPAD-X1-TABLET-GEN3-COMPARISON.md](THINKPAD-X1-TABLET-GEN3-COMPARISON.md) ; https://github.com/Baio1977/Lenovo-ThinkPad-X1-Tablet-Gen3
- OCBoot Miix 520 baseline profile and hardware limitations: https://ocboot.com/lenovo-miix-520-12ikb-hackintosh-efi/
- OpenCore documentation and releases: https://dortania.github.io/OpenCore-Install-Guide/ ; https://github.com/acidanthera/OpenCorePkg/releases
- BE200 driver investigation: https://github.com/Ersiter/Eric-AirportItlwm
- BE200 Sequoia Fix31 release (tag `FIX31-20261109`): https://github.com/Ersiter/Eric-AirportItlwm/releases/tag/FIX31-20261109
- Intel Bluetooth driver (BE200/BE202 support in v2.4.0): https://github.com/OpenIntelWireless/IntelBluetoothFirmware
- WWAN experimental macOS driver: https://github.com/karnadii/FibocomModem
- AppleALC: https://github.com/acidanthera/AppleALC
- VoodooI2C: https://github.com/VoodooI2C/VoodooI2C

Before reusing code or binaries, verify upstream version, hash, signing requirements, license, dependency list, and exact OS version. Keep experimental WWAN/AWDL additions isolated from a stable EFI.
