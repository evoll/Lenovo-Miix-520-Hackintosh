# Hardware compatibility — Lenovo Miix 520-12IKB (Sequoia)

**Status:** None of the listed components has yet been confirmed on the owner's hardware. All entries are investigation goals, not working features.

| Component | Hardware | State | Notes |
| --- | --- | --- | --- |
| CPU | Intel Core i7-8550U | Unverified | Kaby Lake Refresh; investigate XCPM. |
| RAM | 16 GB | Inventory | Reported by owner. |
| Graphics | Intel UHD 620 | Unverified | Validate framebuffer, internal eDP and Metal. |
| Display | 12.2-inch 1920×1200 | Unverified | Confirm EDID, connector and backlight. |
| Storage | NVMe, model TBD | Unverified | Check SSD firmware and IONVMeFamily. |
| Audio | Codec TBD (ALC298 candidate) | Unverified | Confirm codec ID and layout before setting AppleALC. |
| Wi-Fi | Intel BE200 | Experimental | Research [Eric-AirportItlwm](https://github.com/Ersiter/Eric-AirportItlwm); match Sequoia version exactly. |
| Bluetooth | Intel BE200 | Experimental | Verify chipset USB ID and compatible IntelBluetoothFirmware/BlueToolFixup versions. |
| WWAN | Fibocom L850-GL | Experimental | Investigate [FibocomModem](https://github.com/karnadii/FibocomModem), interface mode and FCC unlock; do not flash firmware casually. |
| GNSS | Via L850-GL | Unknown | Requires functional modem transport and location service integration. |
| Touch | HID/I2C variant TBD | Unverified | Original ACPI and controller IDs required. |
| Pen | Active pen digitizer | Unverified | Pressure and buttons require separate tests. |
| Keyboard & trackpad | Detachable cover | Unverified | Confirm bus/interface and hot plugging. |
| Battery / sleep | EC / ACPI | Unverified | Requires measured idle and wake tests. |
| Rotation & sensors | Sensor controller TBD | Unknown | Not necessarily supported by macOS. |
| Cameras | Front and rear | Unknown | Check USB vs MIPI/ISP architecture. |
| microSD | Controller TBD | Unknown | Need controller ID. |
| USB-C video | USB-C / DP mode | Unknown | Needs external display testing. |
| AirDrop / Continuity | BE200 / AWDL | Experimental | Do not assume full Apple Continuity support. |

**Never add a speculative SSDT, USB map, framebuffer property or AppleALC layout to a shipping EFI without checking device-specific evidence.**
