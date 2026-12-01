# Boot image analysis — preserved M30 boot.img

Source: `/home/tejas/Projects/m30lte-ios/m30-boot-original/boot.img` (read-only).
Tool: `scripts/analyze_bootimg.py`; raw JSON: `evidence/boot-image-preserved.json`.
**No device operation was performed.**

## Header

| Field | Value |
| --- | --- |
| File size | 33,554,432 B (32 MiB) |
| SHA256 | `469c12d2d304ff4b2f07ea89ff1bc329a77f8f73037420aa260c9e68db441e78` |
| Magic | `ANDROID!` |
| Kernel size / address | 24,323,976 B / `0x10008000` |
| Ramdisk size / address | 879,476 B / `0x11000000` |
| Page size | 2,048 |
| Tags address | `0x10000100` |
| Cmdline | `androidboot.selinux=permissive androidboot.selinux=permissive` (duplicated) |
| Kernel SHA256 | `66cebf92450d4b90fae15e378be318bfec72d81f09e093e77dcc8be88a5bfec3` |
| Ramdisk SHA256 | `c76b7179c8fc111072969fbf759e10117a84a2b39b0a0282f62a024fca2617b0` |

## Kernel

- Raw ARM64 `Image` (first bytes `10 00 00 14`), **uncompressed**.
- Version string:
  `Linux version 4.4.177-gaebb69d90-dirty (akhilesh@akhilesh-Inspiron-15-5518) (gcc version 4.9.x 20150123 (prerelease) (GCC)) #8 SMP PREEMPT Sun Dec 5 16:49:27 IST 2021`.
- `SELinux` string present; no literal `dm-verity` / `EROFS` string found in the
  first 4 MiB (not a definitive config check — kernel config must be read from
  `proc/config.gz` on device or from kernel source).
- Kernel is **4.4**, not the 4.9 expected for many Android 9-era Exynos devices.

## Ramdisk

- gzip-compressed, 879,476 B → 2,057,216 B CPIO.
- Contains only: `init` (2,054,312 B), `fstab.exynos7904` (1,644 B), and empty
  directories `sys`, `debug_ramdisk`, `mnt`, `apex`, `dev`, `proc`.
- No `SEANDROIDENFORCE` marker → confirms the ramdisk magic complaint in prior
  custom-image logs is a real formatting issue to avoid.
- `fstab.exynos7904` (verbatim relevant lines):

```
# system and vendor partition will be early-mounted by kernel
/dev/block/platform/13500000.dwmmc0/by-name/CACHE     /cache  ext4  ...  wait,check
/dev/block/platform/13500000.dwmmc0/by-name/USERDATA  /data   f2fs  ...  wait,check
/dev/block/platform/13500000.dwmmc0/by-name/EFS       /mnt/vendor/efs   ext4 ...
/dev/block/platform/13500000.dwmmc0/by-name/CPEFS     /mnt/vendor/cpefs ext4 ... nofail
/dev/block/platform/13500000.dwmmc0/by-name/MISC      /misc   emmc ...
/dev/block/platform/13500000.dwmmc0/by-name/HIDDEN    /preload ext4 ...
```

  `SYSTEM` and `VENDOR` are **early-mounted by the kernel** (not listed as
  mountable entries); `system` is `ext4`, `data` is `f2fs`, no `super`/dynamic
  partition.

## Appended DT region

- Offset 25,206,784; size 8,347,648 B; SHA256
  `edc4e7190ce89ff9bf47f6353f35638c7c48e3d700e3f9abe48eec2966790efd`.
- Starts with `DTBD` (Samsung DTB-container magic), not a raw FDT header
  (`d7 37 cd ab`). Any repack must preserve this container format.

## Implications for xUI

1. Boot image must keep the 4.4.177 kernel + real `DTBD` container; a donor DTB
   or an empty DTB will fail (as seen in prior logs).
2. Device uses fixed partitions and kernel-early-mounted `system`/`vendor`;
   a donor Android 15 `fstab` referencing `super` cannot be copied verbatim.
3. `ext4` (system) / `f2fs` (data) support exists in this kernel; EROFS support
   is unconfirmed and must be checked before using an EROFS donor system image.
4. The cmdline's duplicated `androidboot.selinux=permissive` suggests permissive
   SELinux on this build; useful for a first boot attempt, not for a final ROM.
