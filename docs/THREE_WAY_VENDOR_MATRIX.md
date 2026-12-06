# Three-way vendor compatibility matrix — BL1 vs installed BL8 vs TreeUI+

> **Evidence qualification (2026-12-06):** Historical comparison counts below are exploratory, not a VINTF compatibility verdict or a count of required shims. Matrix level applicability, interface/instance matching and the actual One UI 7 donor have not been validated; some source files are absent from this checkout. See [bring-up status](../docs/BRINGUP_STATUS.md). Do not use these counts as a flash or build gate.


**Date:** 2026-12-01. **Method:** static/offline analysis; remote ZIP range reads.
**No device access, no flash, no reboot, no repartition, no erase.**
All comparison products are in `evidence/`; every extracted file has a SHA256 in
`evidence/treeui/SHA256SUMS`.

## 0. Sources

| # | Source | Status | Provenance |
| --- | --- | --- | --- |
| A | Original M30 BL1 vendor | **Obtained** | `vendor.img` from `M305FDDU1ASBA` (2019-02-28), ext4 raw SHA256 `56ca6e37…93dfe`; inventory in `evidence/vendor-inventory/` |
| B | Exact installed M30 BL8 vendor | **NOT OBTAINED** | Device reports `M305FDDU8CVK1` / BL8; no firmware package or dump available locally. No claim about its contents is made. |
| C | TreeUI+ 0.9.5 BETA M30 vendor | **Obtained (static)** | XDA M30 thread `4264875`, released 2021-04-20 by VDavid003; ROM+VENDOR zip, Google Drive file `1VcSYYrXE9XUsdSqF8V28SKtiKobd7m5K`, `Content-Length: 2,029,499,724`, `Accept-Ranges: bytes`. Only VINTF/policy/config files extracted via `scripts/remote_zip_extract.py` (10,523 ZIP entries enumerated; 1,005+ relevant entries inventoried in `evidence/treeui/central-directory-inventory.txt`). Full-archive SHA256 **not computed** (streaming hash attempt timed out) — file is identified by Drive ID + length, not by an invented hash. |

TreeUI release facts (from the XDA thread, quoted in `evidence/EVIDENCE_LOG.md`):
One UI 3.1, Android 11, direct port of Galaxy S20 `G980FXXS6DUBA`, TreeUI kernel
4.4.185, "Includes Android 11 vendor (Full vndk, works with vndklite too)",
supports `M305*`; known non-working: Samsung camera, face unlock, torch
intensity, VoLTE. The zip's own `vendor/build.prop` confirms:

- `ro.vendor.build.version.release=11`, `ro.vendor.build.version.sdk=30`,
  `ro.product.first_api_level=29`
- `ro.vendor.build.fingerprint=samsung/x1sxx/x1s:11/RP1A.200720.012/G980FXXS6DUBA`
  → **the vendor is S20-derived**, not a stock M30 vendor
- `ro.product.board=exynos7885`, `ro.board.platform=universal7885`
  (legacy naming; M30's own fstab in the same release says `exynos7904`)

## 1. Compatibility matrix

Baseline for column "AOSP 15": framework compatibility matrix level `202404`,
SHA256 `ce02e4a0…0eb` (82 AIDL HALs + native mapper 5.0). VINTF manifest
fragments are merged for C (16 manifests: root + 15 fragments); A has no
fragments; B is unknown. Counts come from `scripts/vintf_compare.py`.

| Attribute | A: BL1 stock | B: installed BL8 | C: TreeUI+ 0.9.5 |
| --- | --- | --- | --- |
| Android base | **8.1 (API 27)**, fingerprint `8.1.0/M1AJQ` | Unknown (device is BL8; likely One UI 3.1/Android 11 — **hypothesis only**) | **11 (SDK 30, first API 29)**, S20 `G980FXXS6DUBA` |
| VINTF manifest | version 1.0, 37 HIDL HALs, no fragments | Unknown | version **2.0**, `target-level=3`, 39 root HALs + 15 fragments |
| Direct matches vs AOSP 15 | **0 / 83** | Unknown | **2 / 83** (`android.hardware.light` AIDL 2.0, `android.hardware.power` AIDL 5.0 — via Samsung fragments) |
| Same-name but HIDL where AOSP 15 wants AIDL | 18 | Unknown | **21** |
| Absent HALs | 65 | Unknown | **60** |
| Representative HAL versions | audio 2.0, camera.provider 2.4, keymaster 3.0, sensors 1.0, vibrator 1.0, thermal 1.0, no health | Unknown | audio 5.0, camera.provider 2.6, fingerprint 2.1, keymaster 3.0, sensors 1.0, vibrator 1.3, thermal 1.0+2.0, health 2.0 |
| SELinux platform version | **27.0** | Unknown | **30.0** (`vendor/etc/selinux/plat_sepolicy_vers.txt`, SHA256 `166983be…00ec0`) |
| SELinux policy material | `nonplat_sepolicy.cil` 1.43 MB, `precompiled_sepolicy` 550 KB, `nonplat_*` contexts | Unknown | `vendor_sepolicy.cil` 1.437 MB, plus system `plat_sepolicy.cil` 1.58 MB and hash files |
| VNDK | **0.0.0** declared, no VNDK libs | Unknown | `com.android.vndk.current.apex` **114,652,026 B** in system; `vendor/lib/vndk/`, `vendor/lib64/vndk/`; XDA states full VNDK + vndklite support |
| Linker namespaces | `public.libraries.txt` (39 libs), no Linkerconfig | Unknown | `/system/bin/linkerconfig` present, `system/linkerconfig/` dir, many `public.libraries-*.txt`; vendor `public.libraries.txt` only 4 entries |
| Init services (`vendor/etc/init`) | 32 | Unknown | **50** |
| Libraries | 156 `.so` in `/lib64`, 187 `/lib` entries | Unknown | **295** `/lib64`, **310** `/lib` entries |
| Firmware blobs | 16 under `/firmware` | Unknown | 0 under `vendor/firmware`; M30 Wi-Fi blobs (`mx140*.bin`, configs) under `device/m30/vendor/etc/wifi` |
| M30-specific hardware adaptation | Native stock, but 2019 generation | Genuine installed hardware baseline | **110 `device/m30/*` files** (fstab `exynos7904`, `init.exynos7885.rc`, audio mixer paths, Dolby, GNSS, Wi-Fi) **plus** `device/newhwc/vendor` (Mali GPU, gralloc, HWC, OMX) applied for M305 by the updater |
| Authenticity | Genuine M30 vendor, wrong generation | Genuine M30 vendor, right generation | **S20 vendor ported with M30 overlays** — not a genuine stock M30 vendor |
| Licensing/provenance | Samsung stock | Samsung stock | Third-party ROM; redistribution must be checked before reuse |

Comparison caveat: the AOSP matrix is a **catalogue**, not a per-device mandatory
list (upstream file encodes no `optional` attributes). Counts measure interface
coverage, not whether a given phone actually instantiates every HAL. TreeUI's own
One UI 3.1 framework matrix gives **43 matches / 30 missing / 2 version** against
its vendor (`evidence/TREEUI_SELF_VINTF.md`) — the residual is largely
Samsung/vendor-specific fragments and confirms the comparator is conservative.

## 2. Recommendation

**Best available static foundation: TreeUI+ 0.9.5 vendor — but as a reference and
patch source, not a blind copy.** Reasons:

1. It is four Android generations closer to Android 15 than BL1 (API 29/30 vs 27),
   with sepolicy 30.0 vs 27.0 and a real VNDK implementation vs `0.0.0`.
2. It has 2 direct AIDL matches vs 0, and its same-name HIDL HALs are newer.
3. It already carries M30 hardware adaptations (fstab, init, Wi-Fi, audio, HWC)
   that took a ROM developer effort to produce; these are reusable as a patch set.
4. BL1's vendor is too old to be a serious Android 15 baseline.

**However:**

- TreeUI's vendor is **S20-derived**, so its blob provenance, SELinux labels and
  calibration are not identical to a stock M30 vendor; hardware functions already
  reported broken upstream (Samsung camera, face unlock, VoLTE) must not be
  assumed fixed.
- The **installed BL8 vendor remains the authoritative hardware baseline** and is
  the only source that is guaranteed to match the physical device. It is
  unavailable offline; a read-only dump (future, explicitly authorized) could
  change this ranking.
- Therefore: **preferred end state = installed BL8 vendor + TreeUI's M30 adaptation
  patches**; **fallback = TreeUI vendor as base**, with every imported blob
  hash-recorded and validated, never copied blindly.

No source currently satisfies the Android 15 framework matrix: even TreeUI has
only 2/83 direct matches. The vendor choice reduces bridge work; it does not
remove the need for an AIDL bridge.

## 3. Required compatibility bridges (prioritized)

1. **AIDL HAL bridge** for 81/83 matrix entries: write AIDL services that
   translate to the vendor's HIDL implementations (audio, camera, sensors,
   gatekeeper, keymaster→KeyMint, Wi-Fi, thermal, vibrator, health, etc.).
2. **Native `mapper` 5.0** adapter over HIDL `graphics.mapper` 2.0 / Exynos
   gralloc (`libGLES_mali.so`, `gralloc.exynos7885.so`).
3. **SELinux**: platform 30.0 → 35 policy mapping (or vendor policy rebuild);
   merge `vendor_sepolicy.cil` with Android 15 `plat_sepolicy.cil`, regenerate
   `*_sepolicy_and_mapping.sha256`, validate with `secilc`.
4. **VNDK**: bridge AOSP-11 VNDK APEX / `vendor/lib/vndk` to Android 15
   VNDK 35 / LL-NDK; no VNDK-27/30 libs ship in Android 15 system.
5. **Linker namespaces**: generate Android 15 `linkerconfig.xml` covering all
   vendor libs and Samsung `public.libraries-*.txt` sets.
6. **Partition/fstab**: keep M30 static partitions and kernel-early-mounted
   `system`/`vendor`; don't use a donor `super`/dynamic fstab.
7. **Kernel**: retain Samsung DTBD and M30 DTB; evaluate TreeUI's 4.4.185 kernel
   (CI build only) vs original 4.4.177; do not assume either satisfies Android 15
   kernel requirements.
8. **Boot chain**: S-Boot invalid-sign/warranty-fuse behaviour remains unresolved
   (see `docs/DEVICE_PROFILE.md`).
9. **Samsung framework services** from the device compatibility matrix
   (`displayservice`, `schedulerservice`, `sensorservice`, `android.hidl.*@1.0`)
   — Android 15 may not provide them in the same form.

## 4. Smallest next experiment (no device)

**E-vendor (static, safe):** run `scripts/vintf_compare.py` and a `secilc`
policy-merge check in CI against the extracted TreeUI files; verify all hashes
from `evidence/treeui/SHA256SUMS`; enumerate the 81 bridging HALs. This refines
the bridge list without downloading the whole 2 GB zip or touching the device.

**E1 (temporary boot probe, needs explicit user authorization):** unchanged —
original kernel + original DTBD + diagnostic ramdisk, defined in
`docs/SMALLEST_BOOT_EXPERIMENT.md`. It tests boot-chain handoff only and does not
use any TreeUI component.

**Explicitly not proposed now:** flashing TreeUI vendor, replacing the installed
vendor, or any physical boot with a third-party vendor image.

## 5. Honesty notes

- TreeUI's VINTF comparison was corrected after discovering VINTF fragments:
  earlier root-only numbers (0 matches) are superseded by 2 matches / 21 format /
  60 missing.
- No functional test was performed. "Matches" means XML interface declarations,
  not working hardware.
- The installed BL8 row is intentionally blank: inventing values there would
  violate the project's evidence rule.
