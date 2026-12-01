# Artifact inventory (paths + checksums, no binaries in git)

Disk constraint at project start: `df -h /home/tejas` → 116 GB total, **5.1 GB free (96 % used)**.
Full firmware payloads are therefore catalogued, not copied.

## Stock firmware — reference (read-only)

| Item | Path | Size | SHA256 |
| --- | --- | --- | --- |
| Full stock package, SM-M305F, INS, `M305FDDU1ASBA` (BL1, 2019-02-28) | `/home/tejas/.local/share/Trash/files/SAMFW.COM_SM-M305F_INS_M305FDDU1ASBA_fac.zip` | 2,906,734,875 B | `b5d4880cd8ea783521f1eba52cf5563cdea822abdc1b37c557642f4c15bc213e` |

Archive contents (from `unzip -l`, 5 entries, 3,443,600,297 B uncompressed):

| Entry | Size |
| --- | --- |
| `BL_M305FDDU1ASBA_CL15397994_QB22303761_REV00_user_low_ship.tar.md5` | 2,396,337 |
| `AP_M305FDDU1ASBA_CL15397994_QB22303761_REV00_user_low_ship_meta_RKEY.tar.md5` | 3,148,206,270 |
| `CP_M305FDDU1ASBA_CP11967790_CL15397994_QB22303761_REV00_user_low_ship.tar.md5` | 24,463,549 |
| `HOME_CSC_OMC_ODM_M305FODM1ASBA_...tar.md5` | 134,256,833 |
| `CSC_OMC_ODM_M305FODM1ASBA_...tar.md5` | 134,277,308 |

**Not flashable on this device** (BL1 vs installed BL8). Reference only.

## Device captures in iOS-M30LTE (read-only, never modify)

| Item | Path | SHA256 |
| --- | --- | --- |
| Preserved stock boot image (Oct 2026 capture) | `/home/tejas/Projects/m30lte-ios/m30-boot-original/boot.img` | `469c12d2d304ff4b2f07ea89ff1bc329a77f8f73037420aa260c9e68db441e78` |
| BOOT hash captured 2026-11-30 20:26 | `opencode-work/v102-exec/boot-pre.sha256` | `629843b597fd665b7de6b6578a1605455ef5786ae9e06101b591d13a80bf8c50` |
| BOOT hash after 2026-11-30 session | `opencode-work/v102-exec/boot-post.sha256` | `629843b597fd665b7de6b6578a1605455ef5786ae9e06101b591d13a80bf8c50` |
| "restored" hash from same session | `opencode-work/v102-exec/restored.sha256` | `5f2e2aa6a80aea489946287d8cc32ef0ff6a1905a0d2923e8d4324163bb699b5` |

Multiple BOOT hashes exist → **verify on device before any flash**.

## Analysis products (text only, safe to commit)

- `evidence/boot-image-preserved.json` — machine-readable header/ramdisk/DTB report
- `evidence/BOOT_IMAGE_ANALYSIS.md` — human-readable findings (kernel 4.4.177,
  fstab, DTBD container)
- `/tmp/xui-ramdisk.cpio` — temporary extracted ramdisk (2,057,216 B, outside git)

## Still to acquire

- [ ] Current firmware `M305FDDU8CVK1` (full or at least AP/boot/vendor metadata)
- [ ] One UI 7 donor firmware for `SM-A556B` (Galaxy A55 5G)
- [ ] Kernel source matching `M305FDDU8CVK1` from Samsung Open Source
- [ ] Boot-image analysis report (kernel version, DTB, ramdisk, config)

## Tooling present

`git`, `gh` (authenticated as `tejaskhanna989`), `python3`, `adb`, `fastboot`,
`heimdall`, `tar`, `unzip`, `java`, `javac`, `clang`, `gcc`, `curl`, `sha256sum`.
`repo`, `ccache`, `magiskboot`, `unpackbootimg`, `wget` are **not** installed.

## Rules

- Do not commit any binary, device dump, serial number or vendor blob to this repo.
- Update this inventory whenever a new artifact is acquired; always include SHA256.
