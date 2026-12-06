# VINTF comparison — device manifest vs framework compatibility matrix

> **Evidence qualification (2026-12-06):** Historical comparison counts below are exploratory, not a VINTF compatibility verdict or a count of required shims. Matrix level applicability, interface/instance matching and the actual One UI 7 donor have not been validated; some source files are absent from this checkout. See [bring-up status](../docs/BRINGUP_STATUS.md). Do not use these counts as a flash or build gate.


- Device manifests: 16 file(s): `evidence/treeui/vendor/etc/vintf/manifest.xml`, `evidence/treeui/vendor/etc/vintf/manifest/android.hardware.cas@1.2-service.xml`, `evidence/treeui/vendor/etc/vintf/manifest/android.hardware.health@2.1-samsung.xml`, `evidence/treeui/vendor/etc/vintf/manifest/android.hardware.usb@1.1-service.exynos9611.xml`, `evidence/treeui/vendor/etc/vintf/manifest/android.hardware.wifi@1.0-service.xml`, `evidence/treeui/vendor/etc/vintf/manifest/android.hardware.wifi.hostapd.xml`, `evidence/treeui/vendor/etc/vintf/manifest/hyper-default-sec.xml`, `evidence/treeui/vendor/etc/vintf/manifest/lights-default-sec.xml`, `evidence/treeui/vendor/etc/vintf/manifest/manifest_android.hardware.drm@1.3-service.clearkey.xml`, `evidence/treeui/vendor/etc/vintf/manifest/manifest_android.hardware.drm@1.3-service.widevine.xml`, `evidence/treeui/vendor/etc/vintf/manifest/manifest.xml`, `evidence/treeui/vendor/etc/vintf/manifest/power-samsung.xml`, `evidence/treeui/vendor/etc/vintf/manifest/sec.android.hardware.nfc@1.2-service.xml`, `evidence/treeui/vendor/etc/vintf/manifest/vendor.samsung.hardware.thermal@1.0-manifest.xml`, `evidence/treeui/vendor/etc/vintf/manifest/vendor.samsung.hardware.wifi@2.0-service.xml`, `evidence/treeui/vendor/etc/vintf/manifest/vendor.samsung.hardware.wifi.hostapd.xml` (root type=device, version=2.0)
- Framework matrix: `evidence/treeui/system/system/etc/vintf/compatibility_matrix.device.xml` (type=framework, level=None)
- Device HAL declarations: **53**; matrix HAL entries: **75**

> The AOSP matrix lists the framework HAL catalogue for this API level. Optionality is not encoded in the upstream file as distributed; entries are therefore a **coverage catalogue**, not a per-device mandatory list. Items marked MISSING/FORMAT/VERSION are hard incompatibilities where the framework expects that interface.

| Status | Matrix HAL | Required versions | Provided versions | Instances (matrix) |
| --- | --- | --- | --- | --- |
| MATCH | `hidl android.hardware.audio` | 5.0-5.0 | 5.0 | default |
| MATCH | `hidl android.hardware.audio.effect` | 5.0-5.0 | 5.0 | default |
| MISSING | `hidl android.hardware.biometrics.face` | 1.0-1.0 | - | default |
| MATCH | `hidl android.hardware.biometrics.fingerprint` | 2.1-2.1 | 2.1 | default |
| MATCH | `hidl android.hardware.configstore` | 1.1-1.1 | 1.1 | default |
| MISSING | `hidl android.hardware.dumpstate` | 1.0-1.0 | - | default |
| MATCH | `hidl android.hardware.gatekeeper` | 1.0-1.0 | 1.0 | default |
| MATCH | `hidl android.hardware.graphics.allocator` | 2.0-2.0 | 2.0 | default |
| MATCH | `hidl android.hardware.graphics.composer` | 2.3-2.3 | 2.1 | default |
| MATCH | `hidl android.hardware.graphics.mapper` | 2.1-2.1 | 2.1 | default |
| MATCH | `hidl android.hardware.health` | 2.0-2.0 | 2.0 | default |
| VERSION | `hidl android.hardware.keymaster` | 4.0-4.0 | 3.0 | default |
| VERSION | `hidl android.hardware.keymaster` | 4.0-4.0 | 3.0 | default, strongbox |
| MATCH | `aidl android.hardware.light` | - |  | default |
| MATCH | `hidl android.hardware.media.omx` | 1.0-1.0 | 1.0 | default |
| MATCH | `hidl android.hardware.media.omx` | 1.0-1.0 | 1.0 | default |
| MATCH | `hidl android.hardware.memtrack` | 1.0-1.0 | 1.0 | default |
| MISSING | `hidl android.hardware.neuralnetworks` | 1.2-1.2 | - | eden-drv |
| MATCH | `hidl android.hardware.nfc` | 1.2-1.2 | 1.2 | default |
| MATCH | `hidl android.hardware.radio` | 1.2-1.2 |  | slot1, slot2 |
| MATCH | `hidl android.hardware.renderscript` | 1.0-1.0 | 1.0 | default |
| MISSING | `hidl android.hardware.secure_element` | 1.0-1.0 | - | eSE1 |
| MATCH | `hidl android.hardware.sensors` | 1.0-1.0 | 1.0 | default |
| MISSING | `hidl android.hardware.soundtrigger` | 2.0-2.0 | - | default |
| MATCH | `hidl android.hardware.thermal` | 1.0-1.0 | 1.0, 2.0 | default |
| MATCH | `hidl android.hardware.thermal` | 2.0-2.0 | 1.0, 2.0 | default |
| MATCH | `hidl android.hardware.usb` | 1.1-1.1 | 1.1 | default |
| MATCH | `hidl android.hardware.wifi.hostapd` | 1.0-1.0 | 1.2 | default |
| MATCH | `hidl vendor.samsung.hardware.audio` | 1.0-1.0 | 1.0 | default |
| MISSING | `hidl vendor.samsung.hardware.authfw` | 1.0-1.0 | - | default |
| MISSING | `hidl vendor.samsung.hardware.biometrics.face` | 2.0-2.0 | - | default |
| MATCH | `hidl vendor.samsung.hardware.biometrics.fingerprint` | 3.0-3.0 | 3.0 | default |
| MATCH | `hidl vendor.samsung.hardware.bluetooth` | 2.0-2.0 | 2.0 | default |
| MISSING | `hidl vendor.samsung.hardware.bluetooth.a2dp` | 1.0-1.0 | - | default |
| MATCH | `hidl vendor.samsung.hardware.camera.provider` | 4.0-4.0 | 4.0 | legacy/0 |
| MATCH | `hidl vendor.samsung.hardware.camera.provider` | 4.0-4.0 | 4.0 | regex:[^/]+/[0-9]+ |
| MATCH | `hidl vendor.samsung.hardware.gnss` | 2.0-2.0 | 2.0 | default |
| MATCH | `hidl vendor.samsung.hardware.health` | 2.0-2.0 | 2.0 | default |
| MISSING | `hidl vendor.samsung.hardware.hqm` | 1.0-1.0 | - | default |
| MATCH | `aidl vendor.samsung.hardware.hyper` | - |  | default |
| MATCH | `hidl vendor.samsung.hardware.miscpower` | 2.0-2.0 | 2.0 | default |
| MATCH | `hidl vendor.samsung.hardware.nfc` | 2.0-2.0 | 2.0 | default |
| MATCH | `hidl vendor.samsung.hardware.radio` | 2.1-2.1 | 2.1 | slot1, slot2 |
| MATCH | `hidl vendor.samsung.hardware.radio.bridge` | 2.0-2.0 | 2.0 | slot1, slot2 |
| MATCH | `hidl vendor.samsung.hardware.radio.channel` | 2.0-2.0 | 2.0 | epdgd, epdgd2, imsd, imsd2 |
| MISSING | `hidl vendor.samsung.hardware.security.engmode` | 1.0-1.0 | - | default |
| MISSING | `hidl vendor.samsung.hardware.security.proca` | 2.0-2.0 | - | default |
| MISSING | `hidl vendor.samsung.hardware.security.vaultkeeper` | 2.0-2.0 | - | default |
| MATCH | `hidl vendor.samsung.hardware.security.widevine.keyprov` | 1.0-1.0 | 1.0 | default |
| MISSING | `hidl vendor.samsung.hardware.security.wsm` | 1.0-1.0 | - | default |
| MISSING | `hidl vendor.samsung.hardware.snap` | 1.2-1.2 | - | default |
| MATCH | `hidl vendor.samsung.hardware.sysinput` | 1.1-1.1 | 1.0 | default |
| MATCH | `hidl vendor.samsung.hardware.thermal` | 1.0-1.0 | 1.0 | default |
| MISSING | `hidl vendor.samsung.hardware.tlc.atn` | 1.0-1.0 | - | default |
| MISSING | `hidl vendor.samsung.hardware.tlc.blockchain` | 1.0-1.0 | - | default |
| MISSING | `hidl vendor.samsung.hardware.tlc.ddar` | 1.0-1.0 | - | default |
| MISSING | `hidl vendor.samsung.hardware.tlc.hdm` | 1.1-1.1 | - | default |
| MISSING | `hidl vendor.samsung.hardware.tlc.iccc` | 1.0-1.0 | - | default |
| MISSING | `hidl vendor.samsung.hardware.tlc.payment` | 1.0-1.0 | - | default |
| MISSING | `hidl vendor.samsung.hardware.tlc.tima` | 1.1-1.1 | - | default |
| MISSING | `hidl vendor.samsung.hardware.tlc.ucm` | 2.0-2.0 | - | default |
| MATCH | `hidl vendor.samsung.hardware.vibrator` | 2.2-2.2 | 2.1 | default |
| MATCH | `hidl vendor.samsung.hardware.wifi` | 2.0-2.0 | 2.1 | default |
| MATCH | `hidl vendor.samsung.hardware.wifi.hostapd` | 3.0-3.0 | 3.0 | default |
| MATCH | `hidl vendor.samsung.hardware.wifi.supplicant` | 3.0-3.0 | 3.0 | default |
| MISSING | `hidl vendor.samsung_slsi.hardware.ExynosA2DPOffload` | 3.0-3.0 | - | default |
| MATCH | `hidl vendor.samsung_slsi.hardware.ExynosHWCServiceTW` | 1.0-1.0 | 1.0 | default |
| MATCH | `hidl vendor.samsung_slsi.hardware.configstore` | 1.0-1.0 | 1.0 | default |
| MISSING | `hidl vendor.samsung_slsi.hardware.eden_runtime` | 1.0-1.0 | - | default |
| MISSING | `hidl vendor.samsung_slsi.hardware.epic` | 1.0-1.0 | - | default |
| MISSING | `hidl vendor.samsung_slsi.hardware.geoTransService` | 1.0-1.0 | - | default |
| MISSING | `hidl vendor.samsung_slsi.hardware.geoTransService` | 1.0-1.0 | - | default |
| MISSING | `hidl vendor.samsung_slsi.hardware.ofi` | 2.1-2.1 | - | default |
| MISSING | `hidl vendor.trustonic.tee` | 1.1-1.1 | - | default |
| MISSING | `hidl vendor.trustonic.tee.tui` | 1.0-1.0 | - | default |

## Summary

- MATCH: 43
- MISSING: 30
- VERSION: 2

