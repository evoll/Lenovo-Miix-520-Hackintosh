# Sequoia kext audit

Directly parsed Info.plist and Kernel/Add from the uploaded OCBoot 7z. Versions are archive values, not verified latest releases.

| Bundle | Version | Darwin 24 decision |
|---|---|---|
| Lilu | 1.7.2 | baseline candidate |
| VirtualSMC and SMC plugins | 1.3.8 | baseline candidate |
| WhateverGreen | 1.7.1 | baseline candidate |
| AppleALC | 1.9.8 | baseline candidate |
| NVMeFix | 1.1.3 | baseline candidate |
| VoodooI2C | 2.9.1 | test against working Sonoma |
| VoodooPS2Controller | 2.3.7 | test |
| VoodooInput | 1.1.6 | only I2C nested copy enabled; PS2 and RMI copies disabled |
| AirportItlwm-Sequoia | 2.4.0 | Darwin 24.0.0–24.99.99; BE200 not verified |
| IntelBluetoothFirmware / IntelBTPatcher | 2.5.1 | BE200 not verified |
| BlueToolFixup | 2.7.2 | experimental Bluetooth |
| PC711Probe | 1.8.1 | enabled for Darwin 20–24, hardware applicability unknown |
| SimpleHDA | 1.0.1 | Darwin 25 minimum; excluded on Sequoia |
| AMFIPass | 1.4.1 | disabled in source; keep disabled |

IntelBluetoothInjector is enabled in config but capped at 20.99.9, so excluded on Darwin 24. AirportItlwm variants share the same bundle identifier; their configured Darwin ranges separate them. Do not enable all variants without bounds. CPUFriend and CPUFriendDataProvider are enabled but hardware-specific tuning must be reviewed before adoption. OCBoot has battery _BIF/_BST renames and _PTS/_WAK renames paired with SSDTs; do not merge these blindly with Sonoma. No iasl executable available in current runtime; AML decompilation remains pending. No boot or ocvalidate test performed.
