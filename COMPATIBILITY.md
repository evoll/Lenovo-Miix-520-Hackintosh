# Hardware compatibility — Lenovo Miix 520-12IKB (Sequoia)

**Status:** None of the listed components has yet been confirmed on the owner's hardware. All entries are investigation goals, not working features.

| Component | Hardware | State | Notes |
| --- | --- | --- | --- |
| CPU | Intel Core i7-8550U | Unverified | Kaby Lake Refresh; investigate XCPM. |
| RAM | 16 GB | Inventory | Reported by owner. |
| Graphics | Intel UHD 620 | Unverified | Owner Sonoma source uses `AAPL,ig-platform-id=0000C087` + `device-id=16590000`, matching current Dortania OpenCore Kaby Lake-R UHD 620 guidance. Connector map, DVMT and Metal remain unverified. |
| Display | 12.2-inch 1920×1200 | Unverified | Confirm EDID, connector and backlight. |
| Storage | NVMe, model TBD | Unverified | Check SSD firmware and IONVMeFamily. |
| Audio | Codec TBD (ALC298 candidate) | Unverified | Confirm codec ID and layout before setting AppleALC. |
| Wi-Fi | Intel BE200 | Driver candidate identified; not tested on device | [Eric-AirportItlwm Fix31](https://github.com/Ersiter/Eric-AirportItlwm/releases/tag/FIX31-20261109) has a Sequoia 15 Release package and matches BE200 PCI ID 8086:272B. Upstream BE200 hardware results are reported on Tahoe, not this Miix 520/Sequoia. Verify actual card ID/revision and test from USB. |
| Bluetooth | Intel BE200 | Driver candidate identified; not tested on device | IntelBluetoothFirmware v2.4.0 release notes list BE200/BE202; identify USB function/port and test Apple Bluetooth stack behavior. |
| WWAN | Fibocom L850-GL | Experimental; Sequoia unverified | Upstream [FibocomModem](https://github.com/karnadii/FibocomModem) documents USB ACM/NCM or MBIM+ACM and matching IDs 8087:095A / 2CB7:0007, bcdDevice 0x0333. Must verify actual device IDs and end-to-end LTE. |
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
