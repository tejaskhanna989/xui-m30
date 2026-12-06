# Vendor-first compatibility: can the original M30 vendor support Android 15?

> **Evidence qualification (2026-12-06):** Historical comparison counts below are exploratory, not a VINTF compatibility verdict or a count of required shims. Matrix level applicability, interface/instance matching and the actual One UI 7 donor have not been validated; some source files are absent from this checkout. See [bring-up status](../docs/BRINGUP_STATUS.md). Do not use these counts as a flash or build gate.


**Date:** 2026-12-01. **Method:** static analysis of a downloaded stock image and
AOSP matrices. **No device access, no flash, no boot.**

## 0. Scope and provenance (read this first)

| Item | Value |
| --- | --- |
| Vendor analysed | `vendor.img` from `AP_M305FDDU1ASBA_...tar.md5` inside `SAMFW.COM_SM-M305F_INS_M305FDDU1ASBA_fac.zip` |
| Firmware generation | **ASBA / BL1 / 2019-02-28**; `ro.vendor.build.fingerprint=...:8.1.0/M1AJQ/M305FDDU1ASBA...` → **Android 8.1, API 27** |
| Installed device firmware | `M305FDDU8CVK1`, bootloader rev 8 — **not locally available** |
| Consequence | All HAL/SELinux/linker findings below are from the **BL1 reference vendor**, not the installed BL8 vendor. The installed vendor may be newer, but is unobtained; no claim is made about it. |
| Device identity note | ASBA `build.prop` says `ro.board.platform=exynos5`, `ro.arch=exynos7885`, `ro.product.board=universal7885`; the kernel `fstab` says `exynos7904`. This project follows the authoritative **Exynos 7904 / Universal7904 / SM-M305F** identity; the legacy labels are recorded as evidence, not adopted. |
| Reference raw image | `/tmp/xui-vendor.raw` (496 MiB ext4), SHA256 `56ca6e37ab5b5c2a9c5b3e771e35b78945423db9853992de4a7d029776e93dfe`; source `vendor.img.lz4` SHA256 `c652f6d8b5c90fe7b9124dcf99ed0fdba5c8d3a23a8c8067f177f23948bce97c` |

Text extractions are committed under `evidence/vendor-inventory/` (manifest,
compatibility matrix, build.prop, directory listings, SELinux contexts).

## 1. VINTF manifests and compatibility matrices (extracted)

| File | Source path in vendor | SHA256 | Notes |
| --- | --- | --- | --- |
| `manifest.xml` | `/manifest.xml`, 11,402 B | `ac8cfe52628dfb33f215077a6dd7459f5fda1a6a94d336d9fbed0e4307648451` | **type=device**, version 1.0, 37 HAL declarations |
| `compatibility_matrix.xml` | `/compatibility_matrix.xml`, 2,389 B | `4a11db4c973ee4bdc57acd88c1fcc2f86e1ae2684beb6e73de2180b4f7e053be` | **type=device**: what the device requires from the framework |
| `build.prop` | `/build.prop`, 2,666 B | `813e217dbf446e284b14f01db8c86420b006824c3514e238226642cd3edf37a6` | first API level 27, fingerprint Android 8.1 |
| `plat_sepolicy_vers.txt` | `/etc/selinux/plat_sepolicy_vers.txt`, 5 B | `7b01c549928398a045692f24bcac7803b348524cdd76f21265b02984b2ba556a` | value `27.0` |

The device compatibility matrix requires 10 framework HIDL interfaces
(`android.frameworks.displayservice@1.0`, `schedulerservice@1.0`,
`sensorservice@1.0`, `graphics.composer@2.1` instance `vr`, `android.hidl.*@1.0`,
`android.system.wifi.keystore@1.0`) and declares `<vndk><version>0.0.0</version></vndk>`.

Android 15 side: AOSP `hardware/interfaces/compatibility_matrices/compatibility_matrix.202404.xml`
(level `202404`, the matrix in the `android-15.0.0_r1` tree), SHA256
`ce02e4a009dd4c82dbc82fe96967edfa3d4186e3973348be32c8c62da5e990eb`.
It contains **83 entries: 82 `format="aidl"` + 1 `format="native"` (`mapper` 5.0)**,
and encodes no `optional` attributes. It is used here as the framework HAL
catalogue for the API level; a phone does not instantiate every automotive entry,
so the comparison below is a **coverage catalogue**, not a per-device mandatory list.

## 2. Vendor HAL / library / dependency inventory

37 HIDL HAL declarations in `/manifest.xml` (all `transport=hwbinder` except
`graphics.mapper@2.0` and `renderscript@1.0`, which are `passthrough`):

| Subsystem | HAL (format HIDL) | Versions | Instances |
| --- | --- | --- | --- |
| Audio | `android.hardware.audio` / `.effect` | 2.0 / 2.0 | default |
| Biometrics | `android.hardware.biometrics.fingerprint` | 2.1 | default |
| Bluetooth | `android.hardware.bluetooth` | 1.0 | default |
| Camera | `android.hardware.camera.provider` | 2.4 | legacy/0 |
| CAS / DRM | `android.hardware.cas`, `android.hardware.drm` | 1.0 / 1.0 | default, widevine |
| Gatekeeper | `android.hardware.gatekeeper` | 1.0 | default |
| GNSS | `android.hardware.gnss` | 1.0 | default |
| Graphics | `allocator` 2.0, `composer` 2.1, `mapper` 2.0 (passthrough) | — | default |
| Keymaster | `android.hardware.keymaster` | 3.0 | default |
| Light / Vibrator / Power / Thermal | 2.0 / 1.0 / 1.0 / 1.0 | — | default |
| Media | `media.omx` 1.0, `memtrack` 1.0, `renderscript` 1.0 | — | default |
| Radio | `radio` 1.1, `radio.deprecated` 1.0 | — | slot1, slot2 |
| Sensors / Soundtrigger | 1.0 / 2.0 | — | default |
| Wi-Fi | `wifi` 1.0, `wifi.supplicant` 1.0 | — | default |
| Samsung vendor | 11 `vendor.samsung.*` / `vendor.samsung_slsi.*` HALs (fingerprint 2.1, camera.provider 2.4, gnss, radio.channel, secoemhook, vibrator, sec_hostapd, skeymaster 3.0, ExynosHWCServiceTW) | — | default/slot*/legacy/0 |

Libraries and services:
- `/lib64`: 156 `.so` files; `/lib`: 187 entries (32-bit).
- `/bin`: 170 entries; `/etc/init`: 32 `*.rc` files including one per HIDL HAL
  service plus `rild.rc`, `vndservicemanager.rc`, Exynos HWC service.
- `/etc/public.libraries.txt`: 39 vendor-public libs (Samsung camera, vision,
  Keystore, OpenCL, etc.) — full list in
  `evidence/vendor-inventory/public_libraries.txt`.
- `/firmware`: 16 binary blobs; `/framework`: 4 entries; `/app`: 4 entries.
- No `linkerconfig.xml` / `ld.config.txt` found in any extracted vendor listing.

## 3. Android 15 framework vs M30 vendor — comparison

Generated with `scripts/vintf_compare.py` → `evidence/VINTF_COMPARISON.md`.

| Result | Count | Meaning |
| --- | --- | --- |
| Direct match (same format + name + version) | **0** | No vendor HAL directly satisfies an Android 15 AIDL matrix entry |
| `FORMAT-HIDL` | **18** | Same HAL name exists in vendor but as HIDL; matrix wants AIDL (or newer major) |
| `MISSING` | **65** | No vendor declaration at all |

Notable format/version gaps (vendor value → Android 15 expectation):

| HAL | M30 vendor | Android 15 matrix |
| --- | --- | --- |
| audio | HIDL `IDevicesFactory` 2.0 | AIDL `audio.core` 1-2, `audio.effect` 1-2, `sounddose` 1-3 |
| camera.provider | HIDL 2.4 (`legacy/0`) | AIDL 1-3 (`[^/]+/[0-9]+`) |
| graphics.composer | HIDL 2.1 `default` | AIDL `composer3` + HIDL `composer` 2.1 `vr` removed from matrix |
| graphics.allocator | HIDL 2.0 | AIDL 1-2 |
| keymaster / gatekeeper | HIDL 3.0 / 1.0 | AIDL `security.keymint`, `gatekeeper` 1.0 AIDL |
| sensors / power / thermal / vibrator | HIDL 1.0 / 1.0 / 1.0 / 1.0 | AIDL 2 / 5 / 2 / 1-2 |
| Wi-Fi / supplicant | HIDL 1.0 / 1.0 | AIDL 1-2 / 2-3 |
| boot / health / oemlock / identity / authsecret | **absent** | AIDL required by matrix |
| native `mapper` | HIDL `graphics.mapper` 2.0 | native `mapper` 5.0 |

The vendor's own device compatibility matrix is Android-8.1-generation and
requires HIDL framework services that Android 15 no longer ships in the same
form (`android.frameworks.sensorservice`, `android.frameworks.displayservice`,
`android.frameworks.schedulerservice`, `android.hidl.*@1.0`, `graphics.composer`
instance `vr`). So the mismatch is **bidirectional**.

## 4. Missing HALs and possible compatibility shims

No shim is present today; the following are candidates, all **unproven**:

| Gap class | Candidate shim | Feasibility / limitation |
| --- | --- | --- |
| HIDL→AIDL for same-name HALs (audio, camera, sensors, light, vibrator, power, thermal, gatekeeper, wifi, DRM/CAS, memtrack) | AOSP `hidl2aidl`-style wrapper or hand-written AIDL service translating to HIDL | Large surface; each HAL needs method-level adaptation. Camera/audio are the hardest. Not viable in 48 h. |
| `graphics.composer` 2.1 → `composer3` | Wrapper around Exynos HWC service (`vendor.samsung_slsi...ExynosHWCServiceTW`) | Possible in principle; needs layer/VSYNC/LSE semantics on a 4.4 kernel. Unproven. |
| Native `mapper` 5.0 | Map HIDL `graphics.mapper` 2.0 through a native shim | Requires gralloc ABI conversion; risky. |
| `boot`, `health`, `oemlock`, `identity`, `authsecret` | Stub AIDL implementations (no-op / synthetic state) | Would affect verified boot, keyguard, DRM and attestation; may boot but hardware/security functions would be fake. |
| Vendor `android.hidl.*@1.0`, `android.frameworks.*` requirements | Keep Android 8.1-era HIDL framework libs alongside Android 15 system | Both sets must coexist in `system`; ABI conflicts likely. |
| VNDK 0.0.0 | Ship VNDK 27-equivalent libs in vendor or use vendor-local static copies | Android 15 system no longer contains VNDK 27; vendor libs would fail to resolve. |
| Static partitions / early-mounted vendor | Adapted `fstab` + init mount logic in ramdisk | Feasible but does not fix VINTF. |

## 5. SELinux and linker namespace compatibility

**SELinux**
- Vendor contains Android-8.1-era `nonplat_*` policy files:
  `nonplat_sepolicy.cil` (1,431,044 B), `nonplat_file_contexts`,
  `nonplat_property_contexts`, `nonplat_seapp_contexts`,
  `nonplat_mac_permissions.xml`, `nonplat_hwservice_contexts`,
  `precompiled_sepolicy` (550,021 B) and
  `precompiled_sepolicy.plat_and_mapping.sha256`.
- `plat_sepolicy_vers.txt` = **`27.0`**; Android 15 platform policy is level 35.
- Android 15 supports policy mapping files only for a limited window of prior
  platform versions; a 27.0 vendor policy with 35.0 platform policy has **no
  supplied mapping in this tree**. Expected result: `init` cannot load/combine
  split policy, or policy denials at first service start. This is a hard blocker
  unless a 27→35 mapping is authored (large, security-sensitive work).
- Vendor `precompiled_sepolicy` hash is tied to a 27 platform+mapping combination;
  it cannot be reused with Android 15.

**Linker namespaces**
- Vendor exposes libraries through `/etc/public.libraries.txt` (39 entries) and
  has no `linkerconfig.xml`/`ld.config.txt` — the pre-Android-10 namespace model.
- Android 15 uses generated `/system/etc/linkerconfig/*.xml` with namespaces
  (`default`, `system`, `vendor`, `sphal`, `product`) and explicit
  `accessible-libs` rules; vendor libs are expected to be VNDK-35-linked.
- With VNDK declared `0.0.0`, vendor `.so` dependencies on old VNDK/LL-NDK
  symbols are unlikely to resolve against Android 15's system libs. A generated
  linker config plus bundled old VNDK libs would be needed.

## 6. Feasibility verdict — framework-only One UI 7 on retained M30 vendor

**Not feasible in the 48-hour window, and not feasible as a faithful port without
substantial bridge work.** Evidence:

1. 0/83 direct VINTF matches; 65 required HALs absent, 18 same-name HALs are
   HIDL where Android 15 wants AIDL.
2. Bidirectional matrix mismatch (device matrix also asks for HIDL framework
   services Android 15 no longer provides).
3. SELinux policy level 27 vs platform 35 with no mapping.
4. VNDK 0.0.0 and pre-linkerconfig namespace model.
5. Kernel 4.4.177 and static/f2fs/ext4 partitions (see
   `evidence/BOOT_IMAGE_ANALYSIS.md`).
6. Scope caveat: only BL1/API-27 vendor is available locally; the installed BL8
   vendor could be somewhat newer but is unobtained — until it is examined this
   verdict is conservative and may overstate the gap.

What *is* feasible: the boot-chain/kernel experiment in
`docs/SMALLEST_BOOT_EXPERIMENT.md`, which tests handoff and preserves the device.
A "booting Android 15" result, if obtained later, would still not prove One UI 7
hardware functionality.

## 7. Immediate follow-ups (all safe/offline)

1. Acquire `M305FDDU8CVK1` AP/vendor; re-run this analysis against the **installed**
   vendor — this could materially change the gap counts.
2. Record donor A55 One UI 7 build ID and extract its VINTF compatibility matrix
   for a donor-specific comparison (Samsung's matrix may differ from AOSP's).
3. Attempt a static policy merge check (`secilc` with vendor CIL + AOSP 35 policy)
   in a container — no device involvement.
4. Prototype one HIDL→AIDL wrapper (light or vibrator) as a feasibility probe.
