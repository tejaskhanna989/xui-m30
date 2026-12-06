# Exynos 7904 / One UI 7 compatibility assessment

> **Evidence qualification (2026-12-06):** Historical comparison counts below are exploratory, not a VINTF compatibility verdict or a count of required shims. Matrix level applicability, interface/instance matching and the actual One UI 7 donor have not been validated; some source files are absent from this checkout. See [bring-up status](../docs/BRINGUP_STATUS.md). Do not use these counts as a flash or build gate.


Status: **static analysis only. No build or device test has been run for xUI.**
Items marked UNVERIFIED need evidence before they can be promoted to facts.

## Executive verdict

| Question | Assessment |
| --- | --- |
| Can One UI 7 run on Exynos 7904 with full hardware function in 48 h? | **No.** No same-platform donor exists and the system/vendor gap is structural. |
| Can a *bootable* One UI 7-based image be attempted in 48 h? | **Maybe.** Boot-chain + kernel layer look testable; vendor compatibility is the dominant risk. |
| Is a "One UI 7-themed AOSP" build equivalent to this port? | **No.** Cosmetic reskinning is explicitly out of scope before boot compatibility is proven. |

The honest 48-hour target is therefore: *complete layers 1–3, document the exact
layer-4 blockers, and produce an initial xUI image if static checks permit.*

## Gap register

| # | Gap | Severity | Evidence / status |
| --- | --- | --- | --- |
| 1 | No One UI 7 firmware for Exynos 7904 / M30 | **BLOCKER** for full port | M30's official line ended at One UI 3.1 generation (UNVERIFIED exact build); donor must be from a different SoC. |
| 2 | Android 15 system vs Android 9/11 vendor | **HIGH** | Donor is Android 15; the previously observed M30 firmware is BL8 and catalogued as Android 10; the current installed ROM is unverified. Treble allows some backward vendor compatibility, but Samsung system images use vendor-specific extensions. Needs VINTF manifest diff. |
| 3 | Static vs dynamic partitions | **HIGH** | **Verified from `fstab.exynos7904`:** fixed partitions; `SYSTEM`/`VENDOR` are kernel-early-mounted, `system` ext4, `data` f2fs, `/cache` ext4, no `super`. Modern One UI 7 devices commonly use dynamic partitions; donor `fstab` cannot be copied verbatim. |
| 4 | Kernel generation | **HIGH** | **Verified:** current boot image carries Linux **4.4.177** (built 2021-12-05, GCC 4.9), uncompressed ARM64 `Image`. Android 15-era vendor expectations (GKI 2.0, newer DMABUF/ION, SELinux hooks) are absent. See `evidence/BOOT_IMAGE_ANALYSIS.md`. |
| 5 | SELinux / sepolicy | **HIGH** | Donor `sepolicy` references classes/permissions absent from M30 vendor; mixing often fails `system_server` early. No policy merge attempted. |
| 6 | Boot-chain trust | **MEDIUM** | S-Boot logged signature failure + warranty fuse on a non-Android image **but still jumped to the kernel**. Correctly formatted Android image not yet tested. See DEVICE_PROFILE.md. |
| 7 | Appended DTB / ramdisk magic | **MEDIUM** | Prior image had empty DTB (16 B) and ramdisk lacking SEAndroid magic. Must use the real M30 DTB and a valid Android ramdisk. |
| 8 | Vendor blob vintage | **MEDIUM** | The local full package is ASBA / BL1 (2019). Device is BL8. Do not reuse ASBA vendor on a boot attempt. |
| 9 | System partition size | **UNKNOWN** | One UI 7 system images are typically larger than the M30's fixed `system`. Must measure on device (read-only) before assembling. |
| 10 | Filesystem support | **UNKNOWN** | Donor may use EROFS; M30 kernel may only support ext4/f2fs for system. Check `CONFIG_EROFS_FS` in kernel config. |
| 11 | Display / panel | **LOW** | Exact 1080×2340 match with primary donor; keep M30 DTB/dtbo, never donor panel driver. |
| 12 | RAM | **LOW-MEDIUM** | ~4 GiB total is enough for Android 15 in principle; One UI 7 memory pressure may be severe. Unmeasured. |
| 13 | AVB / vbmeta | **UNKNOWN** | Need to determine whether this BL8 device enforces AVB on `system`/`vendor` and whether OrangeFox disables it. Do not modify `vbmeta` without a verified plan. |

## What is *not* a blocker

- **arm64 ISA:** Exynos 7904 is 64-bit; donor images are arm64. Instruction set is compatible.
- **Panel geometry:** exact match with the recommended donor.
- **Bootloader unlock state:** prior logs show `device_locked : 0`; custom recovery is present on the device.

## Required static checks before any build

1. ~~Parse current M30 `boot.img`~~ **DONE** — see `evidence/BOOT_IMAGE_ANALYSIS.md`.
2. Read on-device `build.prop` / `ro.build.*` to settle Android/One UI base (read-only).
3. Read on-device partition sizes and `fstab` (read-only).
4. Download donor firmware metadata (build ID, Android version, partition map); **do not** extract the full payload locally.
5. Diff donor vs device VINTF manifests (`manifest.xml` / `compatibility-matrix.xml`).
6. Check kernel config for `EROFS`, `DM_VERITY`, `F2FS`, binder and SELinux options.

Items 1 and 4–6 can be done without touching the device. Items 2–3 require a
read-only recovery session and user confirmation.
