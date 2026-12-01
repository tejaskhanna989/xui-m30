# Device safety procedure — Galaxy M30 (personal device)

## Non-negotiable rules

1. **Verify identity every time:** `SM-M305F`, `m30lte`, known serial, bootloader
   `M305FDDU8CVK1`, and current mode (recovery/download) before any operation.
2. **Preserve originals:** keep copies of `boot`, `dtbo`, `vbmeta`, `persist`,
   `modemst1`, `modemst2`, `fsg`, `fsc` and the firmware backup. Never delete them.
3. **No exploratory repartitioning.** No PIT edits, no `sgdisk` writes, no format.
4. **No bootloader-critical overwrite** without a verified recovery plan and
   explicit user authorization for that exact step.
5. **No silent flashes.** Every physical write is announced, authorized, logged,
   and followed by readback verification.
6. **Isolation:** no xUI operation may read/write/delete iOS-M30LTE artifacts or
   its backups. The existing `userdata` HFS+ volume is not to be touched by xUI
   unless the user explicitly says otherwise.

## Recommended test path (least destructive first)

1. **Static analysis** — work entirely on downloaded copies; zero device risk.
2. **Read-only recovery session** — `adb shell` to inspect `getprop`, partition
   sizes and `fstab`; no writes.
3. **Temporary boot** — prefer a boot image that does not permanently replace
   the existing BOOT partition if the bootloader supports it; otherwise:
   - back up BOOT, record SHA256;
   - `heimdall flash --BOOT <image> --no-reboot`;
   - read BOOT back and verify exact SHA256;
   - perform exactly one boot test;
   - restore the original BOOT from backup and verify SHA256.
4. **Never** flash `persist`, `modem*`, `fsg`, `fsc`, `vbmeta`, bootloader or PIT
   for a bring-up experiment.

## Known hazard

Prior custom-image testing produced:
`SEAndroid MAGIC failure`, `Verify_Signature... failed`, `Set invalid sign flag`,
`Warranty Bit Set - Blowing KAP_VIOLATION_FUSE`, then `Starting kernel at ...`.
The device still booted to recovery. Do not treat this as proof that custom boot
is impossible, and do not treat it as proof that it is safe. Re-test with a
correct Android boot image only after explicit authorization.

## Evidence to capture for every physical action

- timestamp, device identity output, current mode
- exact command and image path + SHA256
- readback SHA256 (match/mismatch)
- pmsg / last_kmsg after the boot, framebuffer capture if available
- final device state and restoration proof
