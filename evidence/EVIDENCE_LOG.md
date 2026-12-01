# Evidence log

Format: `timestamp (UTC unless noted) — observation — source`. Observed facts and
hypotheses are separated explicitly. No claim of functionality without a test.

## 2026-12-01 — project start

**Observed**
- Workspace `/home/tejas` inspected. Disk: 116 GB total, 5.1 GB free (96 % used),
  7.7 GiB RAM, 8 GiB swap.
- `~/Projects/m30lte-ios` exists with uncommitted changes and untracked artifacts;
  it is treated as read-only reference.
- `~/Projects/xUI` created as a fresh git repository and published as
  `tejaskhanna989/xui-m30`.
- Stock firmware archive in Trash: `SAMFW.COM_SM-M305F_INS_M305FDDU1ASBA_fac.zip`,
  2,906,734,875 B, SHA256 `b5d4880c…13e`; contains only BL1 (2019, Android 9-era)
  Odin tar files. Installed bootloader is rev 8 (`M305FDDU8CVK1`) → BL1 package is
  reference-only.
- Prior device captures: model `SM-M305F`, codename `m30lte`, serial known
  (kept out of git), bootloader `M305FDDU8CVK1`, BOOT = `mmcblk0p12` (32 MiB).
- Preserved boot image hash `469c12d2…441e78`; later captures show
  `629843b5…8c50` and a `restored.sha256` of `5f2e2aa6…699b5` → current BOOT hash
  must be re-verified on device.
- S-Boot log from prior custom-image test contains, in order:
  `device_locked : 0`, `SEAndroid MAGIC failure (boot.img)`,
  `Verify_Signature_With_Signingtype: failed.(-18022398)`, `Set invalid sign flag`,
  `ERROR: Appended Device Tree Blob not found`, `Warranty Bit Set - Blowing
  KAP_VIOLATION_FUSE`, `Starting kernel at 0x80080000...`.
  Source: `m30lte-ios/validation/physical-boot-test/20261121-ios-v12-boot/last_kmsg-postboot.txt`.

**Hypotheses (not proven)**
- Signature failure does not necessarily prevent kernel handoff (handoff line
  present). The observed reset may be kernel/DTB/ramdisk-side. Needs a correctly
  formed Android boot image to resolve.
- Installed firmware is likely Android 11 / One UI 3.1 based on BL8 and M30's
  update history; no build.prop evidence collected yet.

## 2026-12-01 — boot image static analysis (no device access)

**Observed**
- Parsed preserved `boot.img` (`469c12d2…441e78`) with `scripts/analyze_bootimg.py`.
- Kernel: uncompressed ARM64 `Image`, `Linux version 4.4.177-gaebb69d90-dirty`,
  GCC 4.9.x, built 2021-12-05.
- Ramdisk: gzip CPIO, 879,476 → 2,057,216 B, only `init`, `fstab.exynos7904`,
  empty dirs; no `SEANDROIDENFORCE` marker. Cmdline has duplicated
  `androidboot.selinux=permissive`.
- `fstab.exynos7904`: `SYSTEM`/`VENDOR` kernel-early-mounted; `system` ext4,
  `data` f2fs, `cache` ext4, no dynamic partitions/`super`.
- Appended region (8,347,648 B) starts with Samsung `DTBD` container magic,
  not a raw FDT header.
- Report written to `evidence/BOOT_IMAGE_ANALYSIS.md` +
  `evidence/boot-image-preserved.json`.

## 2026-12-01 — vendor-first VINTF/SELinux investigation (offline)

**Observed**
- Architecture updated: original M30 vendor/kernel/DTBD/bootloader/firmware are
  retained; One UI 7 donor contributes SYSTEM/framework only (`docs/ARCHITECTURE.md`).
- Streamed `vendor.img.lz4` (155,338,349 B, SHA256 `c652f6d8…97c`) from the ASBA
  AP tar inside the Trash firmware zip; decompressed to sparse image, converted
  with `simg2img` to 496 MiB ext4 (SHA256 `56ca6e37…93dfe`). No device involved.
- Extracted `/manifest.xml` (11,402 B, SHA256 `ac8cfe52…451`, type=device, 37
  HIDL HALs), `/compatibility_matrix.xml` (2,389 B, SHA256 `4a11db4c…3be`,
  type=device, 10 HIDL framework requirements, VNDK `0.0.0`) and `/build.prop`
  (SHA256 `813e217d…37a6`).
- `build.prop`: `ro.product.first_api_level=27`, fingerprint
  `samsung/m30ltedd/m30lte:8.1.0/M1AJQ/M305FDDU1ASBA:user/release-keys`;
  legacy labels `universal7885`/`exynos7885` while kernel fstab says
  `exynos7904` — recorded, not adopted as device identity.
- `/etc/selinux/plat_sepolicy_vers.txt` = `27.0` (SHA256 `7b01c549…56a`);
  vendor has `nonplat_sepolicy.cil`, `precompiled_sepolicy`, `nonplat_*` contexts.
  No `ld.config.txt`/`linkerconfig.xml` found; `public.libraries.txt` has 39 libs.
- Fetched AOSP Android 15 framework compatibility matrix level `202404`
  (SHA256 `ce02e4a0…0eb`): 82 AIDL HALs + 1 native mapper 5.0, no HIDL entries,
  no `optional` attributes.
- `scripts/vintf_compare.py` → `evidence/VINTF_COMPARISON.md`: **0 direct matches,
  18 FORMAT-HIDL, 65 MISSING**.
- Findings documented in `docs/VENDOR_COMPATIBILITY.md` and
  `docs/SMALLEST_BOOT_EXPERIMENT.md`.

**Hypotheses (not proven)**
- Installed BL8 vendor may be newer than ASBA/API 27; gap counts could improve.
  Unverified until that firmware is acquired.
- HIDL→AIDL wrappers and a 27→35 sepolicy mapping are theoretically possible but
  large; none prototyped.

**Not done**
- No xUI build, no donor firmware download, no device connection, no flash,
  no boot test. No physical operation authorized or performed.
