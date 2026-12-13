# Fibocom L860-GL — upstream driver audit (2026-12-14)

**Source:** https://github.com/karnadii/FibocomModem (README and both L860/Support Info.plist examined directly). Upstream repository last pushed 2024-05-28; documentation explicitly reports tests on **macOS Big Sur only**. **Sequoia 15 compatibility is unverified.** This is an experimental candidate, **not enabled in shipping EFI**.

## What upstream actually does

- Uses macOS native USB ACM/NCM transports for L860 (L850 additionally permits MBIM+ACM). The project does **not** implement a new USB or PCIe modem transport.
- The author's claim is that the kexts change classification from dial-up to **WWAN** so macOS can display WWAN metadata. Even in the original environment, upstream reports signal strength retrieval did not work.
- The modem **must be in USB mode**, with **NCM/ACM** interfaces exposed and the corresponding internal USB port mapped. The author's own T440p automatically switched to USB; do not assume the Miix 520 does so.
- An **FCC unlock** may be necessary. Neither mode switching nor FCC unlock should be automated without hardware evidence and rollback.
- Upstream states **Ventura and Sonoma removed the WWAN/dial-up configuration UI** despite devices appearing in Network. Thus a native Sequoia WWAN settings panel must **not** be claimed.
- To test upstream kexts, the README requires **two distinct bundles**: `FibocomModemSupport.kext` and **`FibocomModemL860.kext`**, not the L850 variant (the two model-specific bundles share matching USB IDs).
- The L860 Info.plist matches USB vendor **0x8087** and product **0x095A** (decimal 32903 / 2394), requiring **bcdDevice=848** (0x0350). The USB interface mapping points to modem/wwan/wwan1/wwan2. A different hardware revision may require a *verified* bcdDevice update.
- The Support bundle refers to `com.apple.driver.AppleWWANSupport`; ascertain availability on macOS 15 before attempting any load. Its Info.plist also uses a wildcard product match; avoid injecting without verified target matching.
- Both bundles in the GitHub repository contain only a `Contents/Info.plist` file, no Mach-O binary. They are IOKit personality/driver property declarations that reference Apple's classes; not standalone replacement WWAN transport drivers.
- `FibocomModemSupport.kext` has `com.apple.kpi.unsupported` in OSBundleLibraries; this and the WWAN classes need careful Sequoia compatibility validation.

## Experiment plan (separate EFI profile)

1. Record actual Fibocom L860-GL PCI and USB IDs, bcdDevice, BIOS revision and existing driver mode on the owner's Miix 520.
2. Inventory USB mapping, obtain and inspect ACPI (do **not** blindly apply another laptop's USB-mode SSDT).
3. Test the modem in an OS with working WWAN stack first; record whether USB ACM/NCM appears and whether firmware is FCC-locked.
4. Investigate macOS 15 USB-serial, NCM, and WWAN class availability with logs; **first test without upstream property kexts**.
5. If it is compatible, evaluate the L860 + Support plist-only bundles in an **experimental-only** profile, with SIP/security trade-offs explicitly recorded.
6. If macOS lacks a native WWAN UI, consider a userspace/network-service integration as a **separate research task**; never promise native cellular controls, GNSS or signal readings.

## References

- https://github.com/karnadii/FibocomModem/blob/main/README.md
- https://github.com/karnadii/FibocomModem/blob/main/FibocomModemL860.kext/Contents/Info.plist
- https://github.com/karnadii/FibocomModem/blob/main/FibocomModemSupport.kext/Contents/Info.plist
- USB modeswitch and FCC unlock cited upstream: https://github.com/xmm7360/xmm7360-usb-modeswitch
- USB mode SSDT cited upstream: https://gist.github.com/HeySora/d720554aa5564a7800de8eca45403ef7

**No upstream files copied, altered, or activated at this stage.** Original machine-specific device data and test logs are required.
