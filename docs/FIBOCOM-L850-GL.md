# Fibocom L850-GL — target WWAN audit

Owner corrected hardware identification: **L850**, not L860. Exact GL variant and USB revision remain to be confirmed from device inventory.

Upstream: https://github.com/karnadii/FibocomModem . Its README reports Big Sur testing only and missing WWAN configuration UI on Ventura/Sonoma. Sequoia support is unverified.

Use only FibocomModemL850.kext and FibocomModemSupport.kext for experiments; do not enable L860 simultaneously. L850 supports USB ACM/NCM or MBIM+ACM according to upstream. Its Info.plist contains two matching personalities:
- USB 8087:095A, bcdDevice 819 (0x0333), interface mapping 0 modem, 1 wwan, 3 wwan1, 5 wwan2; AppleUSBCDCACMData.
- USB 2CB7:0007, bcdDevice 819 (0x0333), interface mapping 0 mbim, 3 wwan, 5 wwan1, 7 wwan2; AppleUSBACMData.

Source: https://github.com/karnadii/FibocomModem/blob/main/FibocomModemL850.kext/Contents/Info.plist

These are upstream matching values, not measured hardware IDs. Verify actual USB/PCIe mode, firmware revision, USB map and FCC lock. Check native ACM/NCM and MBIM availability on Sequoia before enabling property injection. Keep experimental WWAN isolated. No firmware changes or upstream code redistribution performed. Native WWAN UI, LTE and GNSS are not confirmed.
