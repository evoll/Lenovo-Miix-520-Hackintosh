# Baseline audit

## Owner baseline (primary hardware reference)
Archive: `EFI_Miix520_Sonoma144_Work_26102024.rar`. Owner reports successful Sonoma boot. Archive inspected; config.plist parsed. No independent boot test. Do not publish original archive or SMBIOS identifiers.

Enabled ACPI: SSDT-OLARILA-MOBILE, MIIX520_FPNT, SSDT-ALS0, SSDT-EXT4-WakeScreen, SSDT-GPRW, SSDT-USBX, SSDT-I2C1_TPL1. Preserve as candidates pending AML review.

SMBIOS: MacBookPro15,2. iGPU properties: platform ID 0000C087, device ID 16590000, stolenmem 00003001, fbmem 00009000. Connector 1 data 010509000008000087010000; connector 2 data is a string `<02040a00 00080000 87010000>` rather than Data: investigate before migration.

Enabled kexts include Lilu, VirtualSMC, AirportItlwm, AppleALC, BlueToolFixup, BrightnessKeys, ECEnabler, IntelBluetoothFirmware, IntelBTPatcher, IntelMausi, NoTouchID, NullEthernet, NVMeFix, RealtekRTL8111, RestrictEvents, Sinetek-rtsx, SMCBatteryManager, SMCLightSensor, SMCProcessor, SMCSuperIO, USBInjectAll, VoodooI2C and GPIO/Services plugins, VoodooI2CHID, VoodooInput, VoodooPS2Controller and keyboard/mouse/trackpad plugins, WhateverGreen, YogaSMC. Disabled: AtherosE2200Ethernet, CellPhoneHelperEM7455, CPUFriend, XHCI-unsupported. Audit unnecessary Ethernet drivers, USB mapping, dependencies and Sequoia compatibility; enabled does not imply functional.

## OCBoot baseline (modernization reference)
https://ocboot.com/lenovo-miix-520-12ikb-hackintosh-efi/
Page reports OpenCore 1.0.8, updated 2026-10-09, i5-8250U, BIOS 6NCN39WW, 8 GB, WDC SN520, ALC298, Broadcom BCM94352HMB. Sequoia listed, but page does not specify which OS versions were physically tested. Touchscreen unverified due to damaged display cable. Download: https://github.com/ocboot/Lenovo-MIIX-Hackintosh-EFI/releases/download/latest/Lenovo-Miix-520-12IKB-EFI.7z — binary not yet retrieved or inspected.

## Migration policy
Use owner's known-booting Sonoma configuration as hardware reference; compare OCBoot for modern OpenCore settings, not as a blind replacement. Retain BE200 and L860-GL as target hardware; do not copy Broadcom-specific patches or assume old AirportItlwm supports BE200. Rebuild config against matching OpenCore Sample.plist and ocvalidate; review ACPI and USB map; test minimal boot before enabling experimental radio drivers. No EFI release yet.
