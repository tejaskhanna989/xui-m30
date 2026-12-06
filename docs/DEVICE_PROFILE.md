# Device profile — Galaxy M30 (`m30lte`)

## Authoritative identity (from user + on-device evidence)

| Field | Value | Evidence |
| --- | --- | --- |
| Vendor / model | Samsung Galaxy M30 | `identity.txt` in prior device captures |
| Model number | `SM-M305F` | prior on-device identity gate, TWRP/recovery |
| Codename | `m30lte` | `identity.txt`, recovery USB `device:m30lte` |
| Board | `Universal7904` | project brief |
| SoC | Exynos 7904 / S5E7904 | project brief |
| CPU | 6× Cortex-A53 + 2× Cortex-A73, ARM64 | project brief |
| Display | 1080 × 2340 | project brief; prior framebuffer console @ 0xec000000 |
| Serial | known, stored out of git | prior captures |
| Installed firmware | `M305FDDU8CVK1` (bootloader rev **8**) | prior on-device capture |
| Recovery | OrangeFox Recovery UNNOFFICIAL | project brief; prior work used TWRP |
| BOOT partition | `/dev/block/mmcblk0p12`, 33,554,432 B (32 MiB) | prior flash/readback logs |
| RAM | ~4 GiB DDR; base `0x80000000` | prior ADT: dram-base 0x80000000, size 0x3d900000 for upper bank |
| USB id (recovery) | `320081735bb166a3`, `product:omni_m30lte`, `model:Samsung_Galaxy_M30` | `recovery-devices.txt` |

**Do not confuse with:** Galaxy A30 (related but different model), Exynos 7885
devices, Galaxy M30s (Exynos 9611). One prior reference repo misidentifies this
board as Exynos 7885 / SM7150; that label is **not** used here.

## Firmware / Android base

| Item | Status |
| --- | --- |
| Current firmware Android/One UI base | **Not verified on the current device.** A [firmware catalog](https://samfw.com/firmware/SM-M305F/INS/M305FDDU8CVK1) identifies the previously captured M305FDDU8CVK1 stock build as Android 10; a custom installed ROM could differ. TreeUI+ 0.9.5 is an Android 11-based port, not proof of stock Android 11. |
| Local full stock package | `SAMFW.COM_SM-M305F_INS_M305FDDU1ASBA_fac.zip` — India (INS), **ASBA, BL v1, 2019-02-28**, Android 9 generation. SHA256 `b5d4880cd8ea783521f1eba52cf5563cdea822abdc1b37c557642f4c15bc213e`. |
| BL version constraint | BL1 firmware cannot be flashed on a BL8 device (Samsung anti-rollback). Package is a **reference only** (partition layout, DTB, vendor layout), not a flashable base. |
| Boot image hashes | Several distinct BOOT images exist in prior captures (`469c12d2…`, `629843b5…`, `5f2e2aa6…`). **Do not assume the currently flashed image** — verify on device before any operation. |

## Prior device-work facts relevant to xUI

- BOOT-only flashes via Heimdall with `--no-reboot` and exact SHA256 readback have
  been performed successfully on this device.
- S-Boot log from a custom (non-Android) boot image shows:
  `device_locked : 0`, `SEAndroid MAGIC failure (boot.img)`,
  `Verify_Signature_With_Signingtype: failed.(-18022398)`,
  `Set invalid sign flag`, `ERROR: Appended Device Tree Blob not found`,
  `Warranty Bit Set - Blowing KAP_VIOLATION_FUSE`,
  then **`Starting kernel at 0x80080000...`**.
  Interpretation: the loader flags the image invalid and blows a fuse, but still
  performs kernel handoff. The earlier conclusion "custom boot is impossible"
  is **not proven**; the failure could be kernel/DTB/ramdisk-side. Re-test with a
  correctly formed Android boot image (real DTB, valid ramdisk) before concluding.
- No serial console: debug UART is wired as SPI. Logs were recovered from
  `pmsg`/ramoops via recovery.
- Device state at project start: last captures show recovery/OrangeFox; no
  guarantee of current USB state. Re-identify before any operation.
