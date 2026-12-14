# ThinkPad X1 Tablet Gen 3 — transferable findings and limitations

Research reference: [Baio1977/Lenovo-ThinkPad-X1-Tablet-Gen3](https://github.com/Baio1977/Lenovo-ThinkPad-X1-Tablet-Gen3), inspected at commit `e6ef224fdbe0e5ceacde404f021f28cdcc49c36c` (2026-10-18).

## Relevant overlap

| Hardware / function | X1 Tablet Gen 3 (source) | Target Miix 520 | Decision |
| --- | --- | --- | --- |
| CPU | i5-8250U, Kaby Lake Refresh | i7-8550U, Kaby Lake Refresh | Compare CPU power-management patterns; **do not** copy CPU-specific SSDT or MSR patches. |
| GPU | Intel UHD 620, PCI 8086:5917 in source SysReport | Intel UHD 620; exact PCI ID pending | Study framebuffer/backlight approaches; preserve the Miix's working Sonoma iGPU values for the first boot. |
| Touch / pen | README reports touchscreen + pen gestures working | I2C tablet digitizer, unverified on Sequoia | Investigate VoodooI2C and GPIO techniques, not binary ACPI transplantation. |
| Battery / EC | README reports battery indicator working | Different embedded controller | Review ECEnabler/YogaSMC and ACPI strategies; never copy battery field mapping blindly. |
| Keyboard / trackpad | Detachable **USB** keyboard and trackpad | Detachable Miix cover, bus identification pending | X1 USB fix is only a diagnostic lead, not proof the Miix cover uses the same transport. |
| Wi-Fi / Bluetooth | Intel 8265 (source, PCI 8086:24FD) | Intel BE200 | Different hardware; source AirportItlwm cannot substitute for the separately verified BE200 Fix31 driver candidate. |
| Audio | ALC295, PCI codec 10EC0295 | ALC298 candidate, exact ID pending | **Do not copy** the X1 `layout-id=69` or pin configuration. |
| Display | 3000×2000 | 1920×1200 | Do not copy display connector routing, DVMT/brightness tuning or EDID. |
| USB / Thunderbolt | Two Thunderbolt 3 controllers/USB-C ports; source PCI inventory includes Intel 8086:15D3 bridges | Miix USB topology unverified | USB port map and Thunderbolt SSDT are **not portable**. |
| NVMe | Source PCI SysReport reports 15B7:5002; README cautions about SSD incompatibility | Actual NVMe model pending | Inspect controller/vendor and firmware before applying NVMeFix or assuming compatibility. |

## Upstream observations

The README reports working Sequoia-era keyboard (USB), touchscreen/pen gestures, battery indicator, internal audio, GPU acceleration, camera, Intel wireless/Bluetooth, CPU power management, MicroSD, HDMI, Thunderbolt hotplug, sleep/wake and USB trackpad. It explicitly lists the **internal microphone as not working**. It also says **Tahoe is not currently used** because booting there loses the USB touchpad and I2C touchscreen, with additional audio work needed. These are upstream's claims about its **own** machine, not independently verified Miix 520 test results.

The X1 configuration uses a monolithic `SSDT-Thinkpad_X1Tablet_3Gen.aml` and five enabled ACPI patches for its own firmware namespace (battery PM profile, PNLF rename, GPRW rename, XHC wake and Thunderbolt XHC). Its BIOS 1.51 ACPI dump and `DSDT.dsl` are valuable for *comparing methodology*, but the exact device paths and DSDT namespace are from ThinkPad Type 20KK and must not be used as Miix ACPI tables.

In particular, the X1 source documents `SSDT Full Hack`, a **different approach** from the Miix's seven owner SSDTs and OCBoot's thirteen SSDTs. There is no evidence that importing the X1's monolithic SSDT, broad renames or Thunderbolt DeviceProperties would fix the Miix. The X1 ACPI patch for GPRW scopes its match to the DSDT table, which is an example of a narrower approach than the wildcard patterns in the owner Sonoma config; even so, the target GPRW method must be checked against the Miix firmware before applying a similar patch.

## Kext and graphics details

- Upstream's `VoodooI2C.kext` reports `2.9.1` and `YogaSMC.kext` reports `2.0.0`.
- Its `AirportItlwm_Sequoia.kext` reports `2.4.0` but targets the source machine's Intel wireless; driver match and BE200 compatibility require inspecting the actual personality and package, not just version.
- Its source GPU DeviceProperties use `AAPL,ig-platform-id` = `0500C087` (decoded from `BQDAhw==`) and `device-id` = `C0870000` (decoded from `wIcAAA==`), unlike the owner's Sonoma Miix pair `0000C087` / `16590000`. It also uses `framebuffer-stolenmem=0000A001` rather than the owner's `00003001`. Therefore the X1 iGPU patch is **not** a drop-in replacement.

## Actionable work before next hardware test

1. Keep the existing Miix test EFI unchanged while the first boot result is pending.
2. On the next physical test, capture the boot phase, internal LCD and external output, touch, stylus, detachable cover and sleep/wake separately.
3. Obtain the actual Miix BIOS version, GPU PCI device ID, SSD model, I2C HID and USB topology. Compare with its own DSDT/SSDT set before adding patches.
4. Use the X1's detailed firmware dump and SSDT as a source of examples for *isolated* touchscreen, sleep, YogaSMC and audio diagnostics, never copy its hardware-specific namespace wholesale.

## Source files inspected

- [README.md](https://github.com/Baio1977/Lenovo-ThinkPad-X1-Tablet-Gen3/blob/e6ef224fdbe0e5ceacde404f021f28cdcc49c36c/README.md)
- [OC/Config.plist](https://github.com/Baio1977/Lenovo-ThinkPad-X1-Tablet-Gen3/blob/e6ef224fdbe0e5ceacde404f021f28cdcc49c36c/OC/Config.plist)
- [CPUInfo.txt](https://github.com/Baio1977/Lenovo-ThinkPad-X1-Tablet-Gen3/blob/e6ef224fdbe0e5ceacde404f021f28cdcc49c36c/Bios%20%20V%201.51%20SysReport/CPU/CPUInfo.txt)
- [PCIInfo.txt](https://github.com/Baio1977/Lenovo-ThinkPad-X1-Tablet-Gen3/blob/e6ef224fdbe0e5ceacde404f021f28cdcc49c36c/Bios%20%20V%201.51%20SysReport/PCI/PCIInfo.txt)
- [Codec0.txt](https://github.com/Baio1977/Lenovo-ThinkPad-X1-Tablet-Gen3/blob/e6ef224fdbe0e5ceacde404f021f28cdcc49c36c/Bios%20%20V%201.51%20SysReport/Audio/Codec0.txt)
