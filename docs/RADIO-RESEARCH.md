# Radio hardware research — BE200 and Fibocom L850

Research snapshot: 2026-12-14. This is a source review, not a claim that either radio has been tested in the Miix 520.

## Intel BE200 Wi-Fi

The OCBoot archive's generic `AirportItlwm-Sequoia` is not accepted as a BE200 driver merely because its filename includes Sequoia. The current upstream lead is [Ersiter/Eric-AirportItlwm](https://github.com/Ersiter/Eric-AirportItlwm), which explicitly lists BE200 (PCI ID `8086:272B`) and macOS Sequoia x86_64 packages for 15.2+.

The upstream release notes identify Sequoia package splits:
- Sequoia 15.2–15.3: Darwin `24.2.0`–`24.3.99`
- Sequoia 15.4+: Darwin `24.4.0`–`24.99.99`

Only one Intel Wi-Fi kext should be active per boot. Do not combine with OCLP Modern Wireless root patches or replacement IO80211/Skywalk components. Preserve a fallback EFI and test from USB.

**Important limitations:** AirDrop/AWDL and Instant Hotspot remain experimental. The upstream BE200 hardware throughput result is reported on macOS 26, not proof of those features on this Miix 520 or Sequoia. The installed card's actual PCI ID, subsystem ID, revision and antenna configuration must be captured before selecting a package.

## Intel BE200 Bluetooth

[OpenIntelWireless/IntelBluetoothFirmware](https://github.com/OpenIntelWireless/IntelBluetoothFirmware) release v2.4.0 explicitly adds BE200/BE202 support. The project documentation clarifies that IntelBluetoothFirmware uploads firmware and prepares the device; it does not implement the Bluetooth stack. Apple's Bluetooth stack handles pairing and services, with known limitations.

Before enabling:
1. Identify the Bluetooth USB device ID and internal USB port.
2. Confirm it enumerates consistently after cold boot and sleep/wake.
3. Select a matching firmware release and compatible IntelBTPatcher; do not assume Wi-Fi PCI ID identifies the USB Bluetooth function.
4. Test discovery, pairing, audio and wake separately.

## Fibocom L850

Upstream candidate: [karnadii/FibocomModem](https://github.com/karnadii/FibocomModem). It contains separate L850 and L860 personalities plus a shared support personality. Use L850 only for this machine.

Upstream's L850 Info.plist contains personalities for USB IDs `8087:095A` and `2CB7:0007`, bcdDevice `0x0333`. These are upstream matching entries, **not measured IDs from the owner's Miix 520**. Do not force-match if the actual hardware differs.

Upstream documents USB ACM/NCM and MBIM+ACM interface modes. It reports Big Sur testing and warns that the WWAN configuration UI was removed in Ventura/Sonoma. Sequoia support and actual LTE connectivity remain unverified. The plist-only kexts do not implement a replacement modem transport.

Required before integration:
- actual PCI and USB IDs, bcdDevice and interface descriptors;
- determine whether firmware exposes USB NCM/ACM or MBIM+ACM;
- USB port map and power behavior;
- verify native Sequoia network interfaces and traffic;
- treat FCC unlock and mode switching as separate reversible operations; do not flash firmware as part of EFI setup.

GNSS is a separate investigation: identify whether NMEA/location data is exposed over a serial interface and whether a macOS client can consume it. Do not claim CoreLocation integration without an end-to-end test.

## Integration policy

Radio kexts stay out of Sequoia Core until the baseline EFI is stable. Add BE200 Wi-Fi, Bluetooth, and L850 WWAN in separate experimental branches/profiles so a failure in one cannot prevent core boot. Never publish owner SMBIOS, IMEI, serial numbers, or unredacted diagnostics.
