# Kext migration audit

**Reference date:** 2026-12-14  
**Source:** owner-provided Sonoma EFI archive, inspected locally. No kext binary or SMBIOS value from the private archive has been published.

This is a version and migration review, not an instruction to replace every kext blindly. The current source archive is a Sonoma-era baseline from October 2024; the Sequoia candidate must use mutually compatible releases and retain device-specific patches.

## Active kext inventory from the supplied EFI

| Kext | Bundle version | Migration note |
|---|---:|---|
| Lilu | 1.6.9 | Update candidate: 1.7.2 |
| WhateverGreen | 1.6.8 | Update candidate: 1.7.1 |
| AppleALC | 1.9.2 | Update candidate: 1.9.8; keep `alcid=3` until audio codec/codec path is tested |
| VirtualSMC | 1.3.4 | Update candidate: 1.3.8; release includes a battery-percentage fix |
| NVMeFix | 1.1.1 | Update candidate: 1.1.3; 1.1.2 added macOS 15 support |
| RestrictEvents | 1.1.4 | Update candidate: 1.1.6 |
| VoodooI2C | 2.8 | Update candidate: 2.9.1; test touch, pen and type-cover together |
| VoodooI2CHID | 1 | Part of the VoodooI2C stack; keep matched to the chosen VoodooI2C release |
| VoodooGPIO | 1.1 | Nested VoodooI2C plugin; keep matched |
| VoodooI2CServices | 1 | Nested VoodooI2C plugin; keep matched |
| VoodooInput | 1.1.4 | Keep matched with the chosen VoodooI2C/PS2 stack |
| VoodooPS2Controller | 2.3.6 | Test type-cover keyboard/trackpad and wake before changing |
| AirportItlwm | 2.3.0 | Replace only in the BE200 test profile with the Sequoia Fix31 package documented in [RADIO-RESEARCH.md](RADIO-RESEARCH.md) |
| IntelBluetoothFirmware | 2.5.0 | `com.zxystd` fork; do not compare numerically with the separate OpenIntelWireless release without checking source provenance |
| IntelBTPatcher | 2.5.0 | Keep paired with the matching Bluetooth firmware package |
| BlueToolFixup | 2.6.9 | Keep paired with the matching Bluetooth stack |
| RealtekRTL8111 | 2.4.2 | Update candidate 3.0.0 only if the actual system has a matching Realtek PCI NIC |
| IntelMausi | 1.0.8 | Latest published release found; hardware match still unverified |
| USBInjectAll | 0.8 | Legacy USB discovery helper; replace with a verified USB port map for the final EFI |
| Sinetek-rtsx | 1 | Optional SD reader driver; upstream Miix documentation warns it can be unstable |
| NoTouchID | 1.0.4 | Legacy kext; determine why it is needed with MacBookPro15,2 SMBIOS before carrying forward |
| YogaSMC | 1.5.3 | Device-specific controller; retain only after confirming Miix 520 sensor/EC compatibility |
| ECEnabler | 1.0.5 | Verify against the actual EC methods and battery implementation |
| SMCBatteryManager | 1.3.4 | Comes from the bundled VirtualSMC family; update as a matched family |
| SMCProcessor | 1.3.4 | Comes from the bundled VirtualSMC family; update as a matched family |
| SMCLightSensor | 1.3.4 | Device-specific sensor integration; verify the ALS path |
| SMCSuperIO | 1.3.4 | Check whether the target hardware exposes supported Super I/O sensors |
| BrightnessKeys | 1.0.4 | Test keyboard brightness hotkeys; keep only if needed |
| NullEthernet | 1.0.6 | Legacy virtual Ethernet helper; establish why it is enabled before removal |

The source config also includes other inactive kext entries; this table lists the active entries and their nested plugins.

### Custom VirtualSMC plugin provenance

The supplied EFI's `SMCBatteryManager.kext`, `SMCLightSensor.kext` and `SMCSuperIO.kext` do **not** use the standard Acidanthera bundle identifiers:
- `ru.usrsse2.SMCBatteryManager`;
- `ru.usrsse2.SMCLightSensor`;
- `ru.joedm.SMCSuperIO`.

These are custom/forked plugin identities bundled alongside the standard `as.vit9696.VirtualSMC`. The pinned OCBoot Miix 520 baseline uses the same three custom bundle IDs at version 1.3.8, alongside `VirtualSMC` and `SMCProcessor` 1.3.8. The owner's versions are 1.3.4. This makes the OCBoot 1.3.8 SMC family the best-matched update candidate; do not replace these custom plugins with differently identified copies from an unrelated VirtualSMC archive. Compare their dependencies and EC/ALS behavior, then migrate the complete SMC family as one tested unit.

## Current official release candidates

The following stable releases were checked through the upstream GitHub Releases APIs:

| Component | Source version | Latest stable checked | Published | Release note relevant to this target |
|---|---:|---:|---|---|
| [Lilu](https://github.com/acidanthera/Lilu) | 1.6.9 | 1.7.2 | 2026-03-20 | Fixes AMDSupport lockups/panics on macOS 26; no Miix-specific change |
| [WhateverGreen](https://github.com/acidanthera/WhateverGreen) | 1.6.8 | 1.7.1 | 2026-09-27 | Adds IOReg getProperty routing in other kexts |
| [AppleALC](https://github.com/acidanthera/AppleALC) | 1.9.2 | 1.9.8 | 2026-09-27 | Adds ALC298 layout 98 for Lenovo Yoga 9 15IMH5; not evidence that layout 98 fits Miix 520 |
| [VirtualSMC](https://github.com/acidanthera/VirtualSMC) | 1.3.4 | 1.3.8 | 2026-09-27 | Fixes battery percentage freezing when initially full on an underpowered adapter |
| [NVMeFix](https://github.com/acidanthera/NVMeFix) | 1.1.1 | 1.1.3 | 2025-07-07 | 1.1.2 introduced macOS 15 support; 1.1.3 adds macOS 26 constants |
| [RestrictEvents](https://github.com/acidanthera/RestrictEvents) | 1.1.4 | 1.1.6 | 2025-07-07 | Adds macOS 26 constants |
| [VoodooI2C](https://github.com/VoodooI2C/VoodooI2C) | 2.8 | 2.9.1 | 2024-11-06 | Latest stable published release found; release notes only bump the version |
| [RealtekRTL8111](https://github.com/Mieze/RTL8111_driver_for_OS_X) | 2.4.2 | 3.0.0 | 2025-12-24 | Newer driver; only relevant if a supported Realtek NIC is actually present |
| [IntelMausi](https://github.com/acidanthera/IntelMausi) | 1.0.8 | 1.0.8 | 2024-12-03 | Source version already current |

## Cross-check against the pinned OCBoot Miix 520 Core

The pinned OCBoot Miix 520 baseline already carries the same current stable core releases found in the official release APIs:
- Lilu 1.7.2;
- WhateverGreen 1.7.1;
- AppleALC 1.9.8;
- VirtualSMC 1.3.8;
- NVMeFix 1.1.3;
- RestrictEvents 1.1.6;
- VoodooI2C 2.9.1.

This supports using OCBoot as the modern Core starting point rather than independently assembling those core kexts. It does **not** make its device-specific ACPI, graphics, USB map or radio configuration transferable.

Two important differences were verified directly in OCBoot's files:
- Its `AirportItlwm-Sequoia.kext` is version 2.4.0 with `LSMinimumSystemVersion=15.2`, but its `IOPCIMatch` list does **not** contain BE200 ID `0x272b8086`. Do not mistake it for the BE200-specific Fix31 package. The separate Fix31 archive audited in [RADIO-RESEARCH.md](RADIO-RESEARCH.md) does contain that ID.
- OCBoot includes `USBPorts.kext`, `USBToolBox.kext` and `UTBMap.kext`. These maps belong to its own tested unit and must not be copied to the i7-8550U target without confirming the actual USB controller and port layout.

### OCBoot's Sequoia-specific Kernel/Add profile

The OCBoot config also provides a useful version-gated example:
- `AirportItlwm-Sequoia.kext`: enabled for Darwin `24.0.0–24.99.99`; its Info.plist has `LSMinimumSystemVersion=15.2`. It still lacks PCI ID `0x272b8086`, so it is not suitable for this BE200.
- `IntelBluetoothInjector.kext`: `MaxKernel=20.99.9`, so it is not loaded on Sequoia.
- `IntelBluetoothFirmware.kext` and `BlueToolFixup.kext`: enabled for the newer OS profile; actual Bluetooth USB ID and behavior on the target remain unverified.
- `VoodooI2C`, its nested Services/GPIO/Input plugins and `VoodooI2CHID`: enabled. Optional `VoodooI2CELAN`, AtmelMXT, FTE, Synaptics and VoodooRMI stacks are disabled in this profile.
- `USBPorts.kext`: enabled; `USBToolBox.kext` disabled. This is a fixed map for the OCBoot unit, not a generic Miix 520 map.
- `SimpleHDA.kext`: gated to Darwin `25.0.0+` (Tahoe); AppleALC remains the Sequoia audio path.

This confirms that OS-specific Kernel/Add bounds matter: do not copy all entries with `Enabled=true` into a Sequoia config without applying `MinKernel`/`MaxKernel` and checking `LSMinimumSystemVersion`.

## Migration policy

1. Update the Acidanthera core kexts as a matched, reproducible set in a new private candidate; do not modify the source EFI.
2. Keep the existing ALC298 layout ID `3` until the codec node map, speakers, headphone jack, microphone and sleep/resume are tested. AppleALC's new Yoga 9 layout is not automatically suitable.
3. Keep VoodooI2C, VoodooI2CHID, VoodooGPIO, VoodooI2CServices and VoodooInput versions mutually compatible. Validate touch and stylus before changing the stack.
4. Keep USBInjectAll out of the final production profile once a verified Miix 520 USB map is available; do not guess the port map from another laptop.
5. Keep RealtekRTL8111 and IntelMausi only if PCI inventory confirms both network controllers. The Miix 520's exact wired NIC/adapter is not yet documented.
6. Treat NoTouchID, YogaSMC, NullEthernet, Sinetek-rtsx, and Fibocom/L850-GL support as separate, evidence-driven decisions.
7. Do not enable the BE200 Wi-Fi and Bluetooth stack in the stable core profile until PCI and USB IDs are captured from this unit and the Sequoia package is tested.

No kexts were replaced in the owner's archive or the public Core baseline as part of this audit.
