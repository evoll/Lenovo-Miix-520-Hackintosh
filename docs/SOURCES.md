# Research sources and provenance

The following sources are **leads**, not proof of compatibility with this device or macOS build.

- Original Miix 520 OpenCore work and historical hardware notes: https://github.com/acai66/lenovo-miix-520-hackintosh
- Ventura-era Miix 520 derivative and 2023 hardware notes: https://github.com/louniss/lenovo-miix-520-ventura
- Ventura-era derivative: https://github.com/louniss/lenovo-miix-520-ventura
- OpenCore documentation: https://dortania.github.io/OpenCore-Install-Guide/
- OpenCore releases: https://github.com/acidanthera/OpenCorePkg/releases
- BE200 driver investigation: https://github.com/Ersiter/Eric-AirportItlwm (choose a release specifically compiled for macOS 15.2–15.3 versus 15.4+ as applicable).
- WWAN experimental macOS driver: https://github.com/karnadii/FibocomModem
- Intel Bluetooth driver: https://github.com/OpenIntelWireless/IntelBluetoothFirmware
- AppleALC: https://github.com/acidanthera/AppleALC
- VoodooI2C: https://github.com/VoodooI2C/VoodooI2C

Before reusing code or binaries, verify upstream version, hash, signing requirements, license, dependency list, and exact OS version. Keep experimental WWAN/AWDL additions isolated from a stable EFI.
