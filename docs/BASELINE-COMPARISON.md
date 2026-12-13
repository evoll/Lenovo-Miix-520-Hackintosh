# Baseline comparison

Both owner-provided archives were read with libarchive and config.plist parsed locally. OCBoot 7z: 735 entries, config 84161 bytes. Working Sonoma RAR: 383 entries, config 101436 bytes. Neither archive nor unique identifiers are published.

| Item | OCBoot | Working Sonoma |
|---|---|---|
| SMBIOS | MacBookPro15,2 | MacBookPro15,2 |
| iGPU platform bytes | 00001659 | 0000C087 |
| iGPU device bytes | 16590000 | 16590000 |
| USB | USBPorts | USBInjectAll |
| Enabled ACPI entries | 13 | 7 |
| Enabled UEFI entries | 5 | 20 |
| Wi-Fi | seven OS-specific AirportItlwm entries including Sequoia | AirportItlwm |
| Touch | VoodooI2C/HID, nested VoodooInput | VoodooI2C/HID, standalone VoodooInput |

Common enabled SSDTs: ALS0, I2C1_TPL1, EXT4-WakeScreen, GPRW. OCBoot adds EC-USBX-LAPTOP, BAT0_acidanthera, PNLF, MCHC, SBUS, RMNE, DMAC, PTSWAK, XOSI. Sonoma instead includes OLARILA-MOBILE, MIIX520_FPNT, USBX. Do not combine without AML namespace and patch review.

OCBoot UEFI: OpenCanopy, OpenRuntime, HfsPlus, ResetNvramEntry, ToggleSipEntry. OCBoot boot args include -no_compat_check, npci=0x2000 and audio options; do not copy wholesale. Sonoma uses -vi2c-force-polling and explicit framebuffer connector overrides; connector 2 is a string rather than Data. Preserve working graphics baseline initially, investigate connector typing separately.

Decision: use OCBoot as modern component/layout reference, Sonoma as hardware behavior reference. Validate OS-specific kext bounds, USB map against actual device, ACPI dependencies and graphics before merging. Presence of AirportItlwm-Sequoia does not establish BE200 support. L850 remains separate experimental work. No physical boot or ocvalidate test performed.
