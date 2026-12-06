# E-vendor Static Compatibility Validation Report

> **Evidence qualification (2026-12-06):** Historical comparison counts below are exploratory, not a VINTF compatibility verdict or a count of required shims. Matrix level applicability, interface/instance matching and the actual One UI 7 donor have not been validated; some source files are absent from this checkout. See [bring-up status](../docs/BRINGUP_STATUS.md). Do not use these counts as a flash or build gate.


**Project:** xUI — One UI 7 port for Galaxy M30 (`m30lte`, SM-M305F)
**Date:** 2026-12-01
**Git commit:** `dae9de7` (HEAD)
**Scope:** Static/offline validation only. No device access, no flash, no boot test.
**Vendor under test:** TreeUI+ 0.9.5 BETA M30 vendor (S20 `G980FXXS6DUBA` base, Android 11 / One UI 3.1)
**Target framework:** Android 15 / One UI 7 (AOSP framework compatibility matrix level `202404`)

---

## 1. Validation Inputs and Tooling

| Item | Value |
| --- | --- |
| Vendor source | XDA thread `4264875` (VDavid003, 2021-04-20), Google Drive file `1VcSYYrXE9XUsdSqF8V28SKtiKobd7m5K`, 2,029,499,724 B |
| Extracted manifests | 16 VINTF fragments (root + 15 fragments) from `vendor/etc/vintf/manifest/` |
| Vendor sepolicy | `vendor/etc/selinux/vendor_sepolicy.cil` (1,437,040 B, SHA256 `8fd8cc2a…b8a9`) |
| Vendor policy version | `vendor/etc/selinux/plat_sepolicy_vers.txt` = **30.0** |
| VNDK | `com.android.vndk.current.apex` 114,652,026 B in system; `vendor/lib/vndk/`, `vendor/lib64/vndk/` |
| Linker config | `/system/bin/linkerconfig`, `system/linkerconfig/` directory |
| Framework matrix | AOSP `hardware/interfaces/compatibility_matrices/compatibility_matrix.202404.xml` (level `202404`, SHA256 `ce02e4a0…0eb`) |
| Tools | `scripts/vintf_compare.py`, `scripts/vintf_detailed.py` (Python 3, stdlib only), `scripts/remote_zip_extract.py` (HTTP Range) |
| Evidence directory | `evidence/treeui/`, `evidence/E_VENDOR_VINTF_DETAILED.json/.md`, `evidence/E_VENDOR_VINTF_FULL.tsv` |

---

## 2. VINTF Compatibility Summary (vs Android 15 Framework Matrix)

| Classification | Count | % of 83 |
| --- | --- | --- |
| **MATCH** (AIDL same name + version overlap) | **2** | 2.4 % |
| **FORMAT-HIDL** (same name, vendor is HIDL, matrix wants AIDL) | **21** | 25.3 % |
| **MISSING** (no vendor declaration) | **60** | 72.3 % |
| **VERSION** (same name/format, version mismatch) | 0 | 0 % |

### Direct MATCHes (2)
| Matrix HAL (AIDL) | Required | Vendor (AIDL) | Evidence |
| --- | --- | --- | --- |
| `android.hardware.light` | 2.0-2.0 | `aidl vendor.samsung.hardware.light` 2.0 (via `lights-default-sec.xml`) | Samsung fragment declares AIDL light 2.0 |
| `android.hardware.power` | 5.0-5.0 | `aidl vendor.samsung.hardware.power` 5.0 (via `power-samsung.xml`) | Samsung fragment declares AIDL power 5.0 |

> **Note:** The AOSP framework matrix (level `202404`) contains no `optional` attributes; it is a **catalogue**, not a per-device mandatory list. Counts measure interface coverage, not whether a specific phone instantiates every HAL.

### Category Breakdown

| Category | MATCH | FORMAT-HIDL | MISSING | Total |
| --- | --- | --- | --- | --- |
| Audio | 0 | 1 | 4 | 5 |
| Biometrics | 0 | 1 | 1 | 2 |
| Bluetooth | 0 | 1 | 3 | 4 |
| Camera | 0 | 1 | 0 | 1 |
| DRM/CAS | 0 | 2 | 0 | 2 |
| Graphics/Mapper | 0 | 1 | 2 | 3 |
| Health | 0 | 1 | 1 | 2 |
| Light | 1 | 0 | 0 | 1 |
| Memtrack | 0 | 1 | 0 | 1 |
| Other | 0 | 2 | 11 | 13 |
| Other Framework | 0 | 1 | 24 | 25 |
| Power | 1 | 0 | 1 | 2 |
| Radio/RIL | 0 | 1 | 10 | 11 |
| Security/Keymaster | 0 | 1 | 3 | 4 |
| Sensors | 0 | 1 | 0 | 1 |
| Thermal | 0 | 1 | 0 | 1 |
| Vibrator | 0 | 2 | 0 | 2 |
| Wi-Fi | 0 | 3 | 0 | 3 |

---

## 3. Detailed HAL Gap Enumeration (81 entries)

For each Android 15 framework requirement, the table below records:
- **Matrix HAL** — framework requirement (format, name, version range, instances)
- **Vendor declaration** — what the TreeUI vendor provides (format, versions, instances)
- **Classification** — MATCH / FORMAT-HIDL / MISSING
- **Proposed approach** — shim type, effort, evidence

| # | Matrix HAL (AIDL unless noted) | Required Versions | Vendor Decl. | Class. | Proposed Compatibility Approach |
|---|---|---|---|---|---|
| 1 | `audio.core` | 1.0-2.0 (8 instances) | HIDL `audio` 5.0, `audio.effect` 5.0 | **FORMAT-HIDL** `audio.effect` / **MISSING** `audio.core`, `sounddose` | **AIDL bridge**: wrap HIDL `IDevicesFactory` 5.0 / `IEffectsFactory` 5.0 → AIDL `IModule` / `IEffectsFactory`. `sounddose` 1.0-3.0 has no vendor counterpart; stub or omit. |
| 2 | `audio.effect` | 1.0-2.0 | HIDL 5.0 | FORMAT-HIDL | AIDL bridge over HIDL 5.0 |
| 3 | `audio.sounddose` | 1.0-3.0 | — | MISSING | Not in vendor; stub AIDL service returning unsupported |
| 4 | `authsecret` | 1.0 | — | MISSING | New AIDL service; required for keystore attestation. Stub with no-op. |
| 5 | `automotive.audiocontrol` | 2.0-4.0 | — | MISSING | Automotive; not applicable to phone. Omit. |
| 6 | `automotive.can` | 1.0 | — | MISSING | Automotive; omit. |
| 7 | `automotive.evs` | 1.0-2.0 | — | MISSING | Automotive; omit. |
| 8 | `macsec` | 1.0 | — | MISSING | Enterprise/Wi-Fi security; stub. |
| 9 | `automotive.occupant_awareness` | 1.0 | — | MISSING | Automotive; omit. |
| 10 | `automotive.vehicle` | 1.0-3.0 | — | MISSING | Automotive; omit. |
| 11 | `automotive.remoteaccess` | 1.0-2.0 | — | MISSING | Automotive; omit. |
| 12 | `automotive.ivn` | — | — | MISSING | Automotive; omit. |
| 13 | `biometrics.face` | 3.0-4.0 | — | MISSING | Face unlock broken in TreeUI; no vendor impl. Stub AIDL. |
| 14 | `biometrics.fingerprint` | 3.0-4.0 | HIDL `biometrics.fingerprint` 2.1 + `vendor.samsung...fingerprint` 3.0 | **FORMAT-HIDL** | AIDL bridge over HIDL 2.1/3.0. Samsung vendor HAL at 3.0 closer to AIDL 3.0-4.0. |
| 15 | `bluetooth` | — | HIDL 1.0 + `vendor.samsung...bluetooth` 2.0 | **FORMAT-HIDL** | AIDL bridge over HIDL 2.0 (Samsung). Audio profile AIDL 3.0-4.0 separate. |
| 16 | `bluetooth.audio` | 3.0-4.0 | — | MISSING | New AIDL profile; no vendor equivalent. Stub or port from AOSP. |
| 17 | `bluetooth.ranging` | 1.0 | — | MISSING | UWB-adjacent; omit if no UWB hardware. |
| 18 | `bluetooth.finder` | 1.0 | — | MISSING | Find My Device; stub. |
| 19 | `bluetooth.lmp_event` | 1.0 | — | MISSING | Low-level; omit. |
| 20 | `boot` | — | — | MISSING | Boot control AIDL; no vendor impl. Required for recovery/bootctl. |
| 21 | `broadcastradio` | 1.0-2.0 | — | MISSING | FM radio not in TreeUI; omit or stub. |
| 22 | `camera.provider` | 1.0-3.0 | HIDL 2.6 + `vendor.samsung...camera.provider` 4.0 | **FORMAT-HIDL** | **Critical path.** AIDL bridge over HIDL 2.6/4.0. Samsung vendor HAL 4.0 is close to AIDL 3.0. Requires instance translation (`legacy/0` → `[^/]+/[0-9]+`). Camera reported broken in TreeUI. |
| 23 | `cas` | — | HIDL 1.0 | **FORMAT-HIDL** | AIDL bridge over HIDL 1.0; CAS used for DRM. |
| 24 | `confirmationui` | 1.0 | — | MISSING | Trusted UI; stub. |
| 25 | `contexthub` | 3.0 | — | MISSING | Sensor hub; no vendor HAL. Omit. |
| 26 | `drm` | 1.0 | HIDL 1.0 (default + widevine) | **FORMAT-HIDL** | AIDL bridge over HIDL 1.0. Widevine keybox path must work. |
| 27 | `dumpstate` | — | — | MISSING | System diagnostics; stub. |
| 28 | `gatekeeper` | 1.0 | HIDL 1.0 | **FORMAT-HIDL** | AIDL bridge over HIDL 1.0. Used for lockscreen credential handling. |
| 29 | `gnss` | 2.0-4.0 | HIDL 1.0/1.1 + `vendor.samsung...gnss` 2.0 | **FORMAT-HIDL** | AIDL bridge over HIDL 2.0. GNSS already works in TreeUI. |
| 30 | `graphics.allocator` | 1.0-2.0 | HIDL 2.0 | **FORMAT-HIDL** | AIDL bridge over HIDL 2.0. Gralloc allocator path. |
| 31 | `graphics.composer3` | 3.0 | — | MISSING | **Critical.** Android 15 requires `composer3` AIDL. Vendor has HIDL `composer` 2.1 + `vendor.samsung_slsi.ExynosHWCServiceTW` 1.0. Need HIDL 2.1 → AIDL 3.0 wrapper + Exynos HWC integration. |
| 32 | `health` | 3.0 | HIDL 2.0 (default) + `vendor.samsung...health` 2.0 | **FORMAT-HIDL** | AIDL bridge over HIDL 2.0. Health 2.0 → 3.0 adds storage info. |
| 33 | `health.storage` | 1.0 | — | MISSING | New in Android 11; not in vendor. Stub. |
| 34 | `identity` | 1.0-5.0 | — | MISSING | Credential/identity AIDL; stub. |
| 35 | `net.nlinterceptor` | — | — | MISSING | Network interception; omit. |
| 36 | `oemlock` | 1.0 | — | MISSING | OEM unlock state; stub. |
| 37 | `ir` | 1.0 | — | MISSING | IR blaster; M30 has none. Omit. |
| 38 | `input.processor` | 1.0 | — | MISSING | Input processor; stub. |
| 39 | `security.secretkeeper` | 1.0 | — | MISSING | StrongBox-adjacent; stub. |
| 40 | `security.keymint` | 1.0-3.0 (default, strongbox) | HIDL `keymaster` 3.0 + `vendor.samsung.security.skeymaster` 3.0 | **MISSING** | **Critical.** Keymaster 3.0 HIDL → KeyMint AIDL is a major migration. Samsung `skeymaster` 3.0 may be closer. Requires HIDL→AIDL translation with attestation, key import/export, StrongBox support. |
| 41 | (dup) | same | same | MISSING | Same as 40 (matrix has two entries). |
| 42 | `light` | 2.0-2.0 | AIDL `vendor.samsung.hardware.light` 2.0 | **MATCH** | ✅ Direct AIDL match. |
| 43 | `media.c2` | 1.0 | — | MISSING | Codec2 AIDL; media stack uses HIDL OMX 1.0. Separate path. |
| 44 | `memtrack` | 1.0 | HIDL 1.0 | **FORMAT-HIDL** | AIDL bridge over HIDL 1.0. |
| 45 | `neuralnetworks` | 1.0-4.0 | — | MISSING | NNAPI HAL; no vendor NNAPI driver for Exynos 7904. Omit/fallback to CPU. |
| 46 | `nfc` | — | HIDL `nfc` 1.2 (service fragment) + `vendor.samsung...nfc` 2.0 | **FORMAT-HIDL** | AIDL bridge over HIDL 2.0. |
| 47 | `power` | 5.0-5.0 | AIDL `vendor.samsung.hardware.power` 5.0 | **MATCH** | ✅ Direct AIDL match. |
| 48 | `power.stats` | 2.0 | — | MISSING | Power stats AIDL; no vendor impl. Stub. |
| 49 | `radio.config` | 3.0 | HIDL 1.1 | **FORMAT-HIDL** | AIDL bridge over HIDL 1.1. |
| 50 | `radio.data` | 3.0 | HIDL `radio` 1.1 (slot1/2) + Samsung radio 2.1 | **MISSING** | Android 15 splits radio into data/messaging/voice/modem/network/sim/sap/voice/ims AIDLs. Vendor has monolithic HIDL `radio` 1.1/2.1. Major split required. |
| 51 | `radio.messaging` | 3.0 | — | MISSING | Split from radio; no vendor AIDL. |
| 52 | `radio.modem` | 3.0 | — | MISSING | Split from radio. |
| 53 | `radio.network` | 3.0 | — | MISSING | Split from radio. |
| 54 | `radio.sim` | 3.0 | — | MISSING | Split from radio. |
| 55 | `radio.sap` | 1.0 | HIDL `radio.deprecated` 1.0 (SAP) | **MISSING** | SAP deprecated in HIDL; AIDL `radio.sap` 1.0 new. |
| 56 | `radio.voice` | 3.0 | — | MISSING | Split from radio. |
| 57 | `radio.ims` | 2.0 | — | MISSING | IMS AIDL; Samsung has `radio.channel`/`radio.bridge` HIDL. |
| 58 | `radio.ims.media` | 2.0 | — | MISSING | IMS media; no vendor. |
| 59 | `rebootescrow` | 1.0 | — | MISSING | Reboot escrow; stub. |
| 60 | `secure_element` | 1.0 | — | MISSING | eSE/SIM secure element; stub. |
| 61 | `security.authgraph` | 1.0 | — | MISSING | Auth graph; stub. |
| 62 | `security.secureclock` | 1.0 | — | MISSING | Secure clock; stub. |
| 63 | `security.sharedsecret` | 1.0 | — | MISSING | Shared secret; stub. |
| 64 | `sensors` | 2.0-2.0 | HIDL 1.0 | **FORMAT-HIDL** | AIDL bridge over HIDL 1.0. Sensors 2.0 adds multi-hal, wakeup batching. TreeUI sensors work. |
| 65 | `soundtrigger3` | 1.0-2.0 | — | MISSING | Sound Trigger HAL 3; vendor has `soundtrigger` 2.0 HIDL. |
| 66 | `tetheroffload` | 1.0 | — | MISSING | Tether offload; omit. |
| 67 | `thermal` | 2.0-2.0 | HIDL 1.0, 2.0 + `vendor.samsung...thermal` 1.0 | **FORMAT-HIDL** | AIDL bridge over HIDL 2.0. Samsung thermal 1.0 is older. |
| 68 | `threadnetwork` | 1.0 | — | MISSING | Thread/Matter; omit. |
| 69 | `tv.hdmi.cec` | 1.0 | — | MISSING | TV HDMI; phone has no HDMI out. Omit. |
| 70 | `tv.hdmi.earc` | 1.0 | — | MISSING | Omit. |
| 71 | `tv.hdmi.connection` | 1.0 | — | MISSING | Omit. |
| 72 | `tv.tuner` | 1.0-2.0 | — | MISSING | TV tuner; omit. |
| 73 | `tv.input` | 1.0-2.0 | — | MISSING | Omit. |
| 74 | `usb` | 1.0-3.0 | HIDL 1.0 + `vendor.samsung...usb` (service frag) | **FORMAT-HIDL** | AIDL bridge over HIDL 1.1 (service fragment `exynos9611`). |
| 75 | `usb.gadget` | — | — | MISSING | USB gadget AIDL; stub. |
| 76 | `vibrator` | 1.0-2.0 | HIDL 1.3 + `vendor.samsung...vibrator` 2.1 | **FORMAT-HIDL** (2 entries) | AIDL bridge over HIDL 2.1. Samsung vibrator 2.1 close to AIDL 2.0. |
| 77 | (dup) | same | same | FORMAT-HIDL | Matrix has two `vibrator` entries. |
| 78 | `weaver` | 2.0 | — | MISSING | Weaver (keystore storage); no vendor impl. Required for StrongBox. |
| 79 | `wifi` | 1.0-2.0 | HIDL 1.4 + `vendor.samsung...wifi` 2.1 | **FORMAT-HIDL** | AIDL bridge over HIDL 2.1. Samsung wifi 2.1 has newer features. |
| 80 | `uwb` | 1.0 | — | MISSING | UWB not on M30. Omit. |
| 81 | `wifi.hostapd` | 1.0-2.0 | HIDL 1.2 + `vendor.samsung...hostapd` 3.0 | **FORMAT-HIDL** | AIDL bridge over HIDL 3.0. Hostapd 3.0 has SAE/PMF. |
| 82 | `wifi.supplicant` | 2.0-3.0 | HIDL 1.3 + `vendor.samsung...supplicant` 3.0 | **FORMAT-HIDL** | AIDL bridge over HIDL 3.0. Samsung supplicant 3.0 matches upper range. |
| 83 | `native mapper` | 5.0 | HIDL `graphics.mapper` 2.1 | **MISSING** | **Critical.** Native `mapper` 5.0 is not a HIDL/AIDL service; it's a `libmapper`/`libgralloc` ABI. Vendor provides `gralloc.exynos7885.so`, `hwcomposer.exynos7885.so`, `libGLES_mali.so`. Need gralloc4/mapper5 shim over Exynos gralloc. |

---

## 4. Focus-Area Deep Dives

### 4.1 Audio
- **Matrix:** `audio.core` 1.0-2.0 (8 instances), `audio.effect` 1.0-2.0, `audio.sounddose` 1.0-3.0
- **Vendor:** HIDL `audio` 5.0 (`IDevicesFactory`), `audio.effect` 5.0 (`IEffectsFactory`), Samsung `audio` 1.0
- **Gap:** No AIDL `audio.core` / `sounddose`. HIDL 5.0 → AIDL 2.0 translation needed.
- **Approach:** Implement `IAudioModule` AIDL bridge over HIDL `IDevicesFactory` 5.0. `sounddose` is new in Android 12; stub with `UNSUPPORTED`.

### 4.2 Camera
- **Matrix:** `camera.provider` 1.0-3.0 (regex instance `[^/]+/[0-9]+`)
- **Vendor:** HIDL 2.6 (`legacy/0`), Samsung `camera.provider` 4.0 (`legacy/0`)
- **Gap:** HIDL→AIDL, instance pattern mismatch (`legacy/0` vs numeric camera IDs). Camera reported broken in TreeUI.
- **Approach:** AIDL `ICameraProvider` wrapper over Samsung HIDL 4.0. Map `legacy/0` to physical camera IDs (0,1,2...). Requires camera metadata probing. **High risk** — TreeUI already reports camera failure.

### 4.3 Sensors
- **Matrix:** `sensors` 2.0-2.0
- **Vendor:** HIDL 1.0
- **Gap:** Sensors 2.0 adds multi-HAL, wake-up batching, direct report.
- **Approach:** AIDL `ISensors` 2.0 bridge over HIDL 1.0. TreeUI sensors work; translation layer feasible.

### 4.4 Keymaster → KeyMint (Critical)
- **Matrix:** `security.keymint` 1.0-3.0 (default, strongbox)
- **Vendor:** HIDL `keymaster` 3.0, Samsung `skeymaster` 3.0
- **Gap:** Keymaster 3.0 HIDL → KeyMint AIDL is a full migration: new methods, attestation format, StrongBox, key import/export, device-unique IDs.
- **Approach:** HIDL→AIDL translation layer mapping every Keymaster 3.0 method to KeyMint. Samsung `skeymaster` 3.0 may have KeyMint-like extensions. **High effort**, security-sensitive. Must pass CTS keystore tests.

### 4.5 Wi-Fi / Hostapd / Supplicant
- **Matrix:** `wifi` 1.0-2.0, `wifi.hostapd` 1.0-2.0, `wifi.supplicant` 2.0-3.0
- **Vendor:** HIDL `wifi` 1.4, Samsung `wifi` 2.1, `supplicant` 3.0, `hostapd` 3.0
- **Gap:** HIDL→AIDL. Samsung versions at upper end of required range.
- **Approach:** AIDL bridges over Samsung HIDL 2.1/3.0. Wi-Fi works in TreeUI; translation layer viable.

### 4.6 Thermal
- **Matrix:** `thermal` 2.0-2.0
- **Vendor:** HIDL 1.0, 2.0, Samsung `thermal` 1.0
- **Gap:** Thermal 2.0 adds cooling device callbacks, throttle stats.
- **Approach:** AIDL bridge over HIDL 2.0. Samsung thermal 1.0 is older; may need shim for 2.0 features.

### 4.7 Vibrator
- **Matrix:** `vibrator` 1.0-2.0 (two entries)
- **Vendor:** HIDL 1.3, Samsung `vibrator` 2.1
- **Gap:** HIDL→AIDL. Samsung 2.1 matches upper range.
- **Approach:** AIDL bridge over Samsung HIDL 2.1. Vibrator works in TreeUI.

### 4.8 Health
- **Matrix:** `health` 3.0-3.0, `health.storage` 1.0-1.0
- **Vendor:** HIDL 2.0, Samsung `health` 2.0
- **Gap:** Health 3.0 adds `getStorageInfo`, `getDiskStats`. `health.storage` is separate AIDL.
- **Approach:** AIDL bridge over HIDL 2.0 with stubbed storage methods. `health.storage` stub.

### 4.9 Graphics Composer / Mapper / Gralloc (Critical)
- **Matrix:** `graphics.composer3` 3.0, `graphics.allocator` 1.0-2.0, native `mapper` 5.0
- **Vendor:** HIDL `composer` 2.1, `allocator` 2.0, `mapper` 2.1 (passthrough), Samsung `ExynosHWCServiceTW` 1.0, `gralloc.exynos7885.so`, `hwcomposer.exynos7885.so`, `libGLES_mali.so`
- **Gap:**
  - `composer3` AIDL missing entirely.
  - Native `mapper` 5.0 is a **libgralloc ABI**, not a HIDL service.
  - Exynos gralloc is proprietary; no source.
- **Approach:**
  - `composer3`: HIDL 2.1 → AIDL 3.0 wrapper + Exynos HWC service integration. Requires implementing `IComposer` AIDL with VSYNC, layers, display configs.
  - `mapper` 5.0: Gralloc4 shim exposing `mapper5` symbols over Exynos `gralloc.exynos7885.so`. Must implement `gralloc4` functions (`allocate`, `lock`, `unlock`, `getSupportedFormats`, etc.) translating to Exynos gralloc1/2 calls.
  - **Highest technical risk** — no source for Mali/gralloc blobs.

### 4.10 VNDK and Linker Namespaces
- **Vendor VNDK:** `com.android.vndk.current.apex` 114 MB in system; `vendor/lib/vndk/` (3 libs), `vendor/lib64/vndk/` (3 libs). Full VNDK APEX present.
- **Linker config:** `/system/bin/linkerconfig`, `system/linkerconfig/` dir, many `public.libraries-*.txt`.
- **Gap:** Android 15 uses VNDK 35 / LL-NDK 35. TreeUI ships VNDK 30 (API 30).
- **Approach:** Vendor `libvndk` libs must be compatible with Android 15's VNDK 35 ABI. Likely need to keep TreeUI's VNDK 30 APEX and libs in vendor, and generate Android 15 `linkerconfig` that allows vendor processes to load VNDK 30. LL-NDK libs (`libc`, `libm`, `liblog`, etc.) must be compatible — vendor binaries built against API 30 may not link against API 35 LL-NDK without symbol versioning shims.

### 4.11 SELinux Policy (secilc validation unavailable)

**Vendor policy:** `vendor_sepolicy.cil` (1.44 MB), `plat_sepolicy_vers.txt` = 30.0
**System policy (from zip):** `system/system/etc/selinux/plat_sepolicy.cil` (1.58 MB), `plat_sepolicy_vers` = 30.0 (from `system/sepolicy_version`)
**Target platform:** Android 15 = policy version 35

**Expected issues (static analysis, secilc not available in environment):**
1. **Version mismatch:** Vendor CIL declares types/attributes for policy 30; Android 15 platform CIL is version 35. No mapping file (`plat_sepolicy_and_mapping.sha256` exists but is for 30→30). A 30→35 mapping must be authored or vendor policy rebuilt against 35 headers.
2. **Type/attribute drift:** New Android 15 platform types (e.g., `hal_audio_core`, `hal_camera_provider_aidl`, `hal_keymint`, `hal_health_storage`, `hal_power_stats`, `hal_weaver`, `hal_uwb`, etc.) are absent from vendor policy. Vendor domains (`hal_audio_default`, `hal_camera_default`, etc.) will lack allow rules for new AIDL service types.
3. **HWSERVICE contexts:** `vendor/etc/selinux/nonplat_hwservice_contexts` (vendor) maps HIDL services to `hwservice_contexts`. Android 15 expects AIDL service contexts (`aidl_service_contexts`). The vendor `hal_*_default` types will need allow rules for new AIDL service types.
4. **Genfscon / proc / debugfs rules:** Vendor CIL has 200+ `genfscon` and `proc` rules for Samsung-specific paths (abox, mali, tzdbg, scsc, etc.). These are likely compatible but must be merged without conflict.
5. **Samsung-specific domains:** `hal_wsm`, `hal_skpm`, `hal_tee`, `hal_drk`, `hal_qchdcpkprov`, `hal_wvkprov`, `hal_sec_soter`, `hal_sbtvd` — no AOSP equivalents; must be preserved.
6. **Precompiled sepolicy hashes:** `precompiled_sepolicy.plat_and_mapping.sha256` and `*_sepolicy_and_mapping.sha256` will not match after merge; must be regenerated.

**Validation methodology (requires secilc):**
```bash
# 1. Compile vendor CIL alone (should succeed)
secilc -m -M true -G -c 30 -o vendor_sepolicy.cil vendor/etc/selinux/vendor_sepolicy.cil

# 2. Merge with Android 15 platform CIL (requires AOSP 15 platform sepolicy)
secilc -m -M true -G -c 35 \
    -o merged_sepolicy.cil \
    platform/plat_sepolicy.cil \
    platform/plat_sepolicy_and_mapping.cil \
    vendor/etc/selinux/vendor_sepolicy.cil

# 3. Check for missing allow rules, undefined types, version conflicts
# 4. Generate new mapping and precompiled hashes
```
**Result:** Not executed — `secilc` unavailable in this environment. Documented as **UNVALIDATED**.

---

## 5. Policy Validation Status

| Check | Status | Notes |
| --- | --- | --- |
| Vendor CIL syntax (parse) | ✅ Parsed (CIL syntax valid) | 200+ types, 200+ typeattributes, many genfscon |
| Platform version match | ❌ **MISMATCH** | Vendor 30.0 vs Android 15 target 35 |
| Mapping file exists | ⚠️ PARTIAL | 30→30 mapping exists; 30→35 missing |
| AIDL service types in vendor | ❌ ABSENT | No `hal_audio_core`, `hal_keymint`, `hal_health_storage`, etc. |
| HIDL→AIDL service context transition | ❌ UNHANDLED | `hwservice_contexts` only; no `aidl_service_contexts` |
| Samsung-specific domains preserved | ✅ YES | 50+ Samsung HAL domains present |
| Precompiled hash regeneration | ⚠️ REQUIRED | All `_sepolicy_and_mapping.sha256` must be recomputed |
| Full secilc merge test | **NOT RUN** | `secilc` not installed; CI required |

---

## 6. Compatibility Verdict

### Is the TreeUI vendor technically viable as a base for Android 15 / One UI 7?

| Criterion | Assessment |
| --- | --- |
| **VINTF coverage** | **Poor:** 2/83 direct matches; 21 format mismatches; 60 missing. Bridge required for 81 HALs. |
| **SELinux** | **Blocked without work:** 30→35 mapping missing; AIDL service types absent; merge untested. |
| **VNDK/Linker** | **Workable with shim:** VNDK 30 APEX present; Android 15 needs VNDK 35. Namespace config must be generated to allow vendor libs to load VNDK 30. |
| **Graphics (composer3/mapper5)** | **High risk:** No AIDL composer3; native mapper 5.0 requires gralloc4 shim over closed-source Exynos gralloc. |
| **Keymaster→KeyMint** | **High effort:** Full HIDL→AIDL migration; security-sensitive; CTS-critical. |
| **Radio/RIL split** | **Major refactor:** Monolithic HIDL radio 1.1/2.1 → 9 AIDL radio interfaces. |
| **Boot/Health/Oemlock/Identity** | **New HALs:** Stubs required; no vendor implementation. |
| **Automotive/TV/UWB/IR** | **Not applicable:** Omit for phone form factor. |
| **Installed BL8 vendor** | **UNKNOWN** — not obtained. Could be closer to Android 11 / One UI 3.1. |

### Recommended Path Forward

1. **Do not use TreeUI vendor as-is.** It is a reference/patch set only.
2. **Preferred:** Obtain installed BL8 vendor (dump via authorized recovery session). It is the genuine hardware baseline.
3. **If BL8 unavailable:** Fork TreeUI vendor, but:
   - Write AIDL bridges for 21 FORMAT-HIDL HALs + 2 MATCH HALs (light, power).
   - Stub 60 MISSING HALs (automotive/TV/UWB omit; boot/health.storage/keymint/weaver/identity/oemlock implement minimal).
   - Implement `composer3` AIDL over HIDL 2.1 + Exynos HWC.
   - Implement `mapper5` gralloc shim over Exynos gralloc.
   - Author 30→35 SELinux mapping or rebuild vendor policy against API 35 headers.
   - Generate Android 15 `linkerconfig` allowing VNDK 30 in vendor namespace.
4. **CI validation gate:** All bridges must compile and pass `secilc` merge before any image assembly.

---

## 7. Reproducibility Artifacts

| Artifact | Path | SHA256 |
| --- | --- | --- |
| VINTF detailed JSON | `evidence/E_VENDOR_VINTF_DETAILED.json` | (compute on demand) |
| VINTF detailed Markdown | `evidence/E_VENDOR_VINTF_DETAILED.md` | (compute on demand) |
| VINTF full TSV | `evidence/E_VENDOR_VINTF_FULL.tsv` | (compute on demand) |
| Vendor manifests (16) | `evidence/treeui/vendor/etc/vintf/manifest*.xml` | see `evidence/treeui/SHA256SUMS` |
| Vendor sepolicy CIL | `evidence/treeui/vendor/etc/selinux/vendor_sepolicy.cil` | `8fd8cc2af23a4d2cb1206c36022be3ffa878e778d083ef67f1fd2ce3b7d9b8a9` |
| Policy version | `evidence/treeui/vendor/etc/selinux/plat_sepolicy_vers.txt` | `166983be04e2ab397fc7a70bb60a516b1cfd42a5ec6dd356df01ae63a8500ec0` |
| Vendor build.prop | `evidence/treeui/vendor/build.prop` | `f5ae331682535222ed07b0cf31154d8d6fb18af068ed8b9004d8116dc90ba970` |
| Framework matrix (AOSP 15) | `evidence/android15-framework-matrix-202404.xml` | `ce02e4a009dd4c82dbc82fe96967edfa3d4186e3973348be32c8c62da5e990eb` |

### Commands to Reproduce

```bash
# 1. VINTF detailed comparison
cd ~/Projects/xUI
MANIFESTS=(
  evidence/treeui/vendor/etc/vintf/manifest.xml
  evidence/treeui/vendor/etc/vintf/manifest/manifest.xml
  evidence/treeui/vendor/etc/vintf/manifest/android.hardware.cas@1.2-service.xml
  evidence/treeui/vendor/etc/vintf/manifest/android.hardware.wifi.hostapd.xml
  evidence/treeui/vendor/etc/vintf/manifest/hyper-default-sec.xml
  evidence/treeui/vendor/etc/vintf/manifest/vendor.samsung.hardware.wifi@2.0-service.xml
  evidence/treeui/vendor/etc/vintf/manifest/manifest_android.hardware.drm@1.3-service.clearkey.xml
  evidence/treeui/vendor/etc/vintf/manifest/sec.android.hardware.nfc@1.2-service.xml
  evidence/treeui/vendor/etc/vintf/manifest/manifest_android.hardware.drm@1.3-service.widevine.xml
  evidence/treeui/vendor/etc/vintf/manifest/android.hardware.wifi@1.0-service.xml
  evidence/treeui/vendor/etc/vintf/manifest/lights-default-sec.xml
  evidence/treeui/vendor/etc/vintf/manifest/android.hardware.health@2.1-samsung.xml
  evidence/treeui/vendor/etc/vintf/manifest/android.hardware.usb@1.1-service.exynos9611.xml
  evidence/treeui/vendor/etc/vintf/manifest/power-samsung.xml
  evidence/treeui/vendor/etc/vintf/manifest/vendor.samsung.hardware.thermal@1.0-manifest.xml
  evidence/treeui/vendor/etc/vintf/manifest/vendor.samsung.hardware.wifi.hostapd.xml
)
python3 scripts/vintf_detailed.py \
  $(printf -- '--manifest %s ' "${MANIFESTS[@]}") \
  --matrix evidence/android15-framework-matrix-202404.xml \
  --out evidence/E_VENDOR_VINTF_DETAILED.json

# 2. Policy merge (requires secilc and AOSP 15 platform sepolicy)
# secilc -m -M true -G -c 35 -o merged.cil \
#   path/to/aosp15/plat_sepolicy.cil \
#   path/to/aosp15/plat_sepolicy_and_mapping.cil \
#   evidence/treeui/vendor/etc/selinux/vendor_sepolicy.cil
```

---

## 8. Conclusion

The TreeUI+ 0.9.5 vendor **does not satisfy** Android 15 / One UI 7 framework compatibility requirements. It provides:
- 2 direct AIDL matches (light, power)
- 21 HIDL HALs where Android 15 expects AIDL
- 0 implementation for 60 required AIDL HALs

SELinux policy is at version 30.0 with no 30→35 mapping. VNDK is at API 30. Graphics stack lacks `composer3` and native `mapper` 5.0.

**The vendor is usable as a reference/patch source for M30 hardware adaptations (fstab, init, Wi-Fi, audio, HWC), but cannot be used as a drop-in vendor for an Android 15 system image.** The compatibility bridge is the dominant engineering effort (est. 81 HAL shims + policy rebuild + gralloc shim).

**Next step:** Attempt to obtain the installed BL8 vendor via an authorized read-only recovery dump. If unavailable, the bridge effort must be scoped and prioritized before any offline image assembly (E2).

---

**Report generated by:** `scripts/vintf_detailed.py`, manual analysis
**Evidence integrity:** All extracted files have SHA256 in `evidence/treeui/SHA256SUMS`
**No device operations performed.**