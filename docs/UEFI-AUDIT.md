# Original Sonoma UEFI audit

The owner RAR was reopened using libarchive; EFI/OC/config.plist was extracted and parsed successfully (101436 bytes). No private identifiers are published.

## Enabled UEFI drivers (20)
HfsPlus.efi, OpenCanopy.efi, OpenRuntime.efi, ExFatDxe.efi, Ext4Dxe.efi, ext4_x64.efi, ResetNvramEntry.efi, FirmwareSettingsEntry.efi, AudioDxe.efi, CrScreenshotDxe.efi, HiiDatabase.efi, NvmExpressDxe.efi, PartitionDxe.efi, OpenNtfsDxe.efi, OpenLinuxBoot.efi, OpenPartitionDxe.efi, Ps2KeyboardDxe.efi, Ps2MouseDxe.efi, UsbMouseDxe.efi, XhciDxe.efi. OpenUsbKbDxe.efi is disabled.

## Migration candidates (not yet applied)
- Keep matching OpenRuntime and a single HFS+ driver for initial recovery tests.
- OpenCanopy is optional and requires matching resources.
- Review duplicate EXT4 and partition drivers; do not assume both are necessary. Defer Linux/NTFS/ExFAT, screenshot and audio drivers unless required.
- Verify firmware keyboard/input, NVMe and USB support before removing PS/2, NVMe or XHCI fallback drivers. Preserve original EFI as rollback.
- Original Security: SecureBootModel=Default, DmgLoading=Signed, Vault=Optional, ScanPolicy=0, ExposeSensitiveData=15. Review debug exposure and scan policy separately; do not assume these values establish SIP or AMFI status.

No configuration changes or boot tests yet. The official OpenCore 1.0.8 Sample.plist was retrieved previously; migration and matching ocvalidate remain pending.
