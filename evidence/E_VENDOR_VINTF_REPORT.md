# VINTF comparison — device manifest vs framework compatibility matrix

> **Evidence qualification (2026-12-06):** Historical comparison counts below are exploratory, not a VINTF compatibility verdict or a count of required shims. Matrix level applicability, interface/instance matching and the actual One UI 7 donor have not been validated; some source files are absent from this checkout. See [bring-up status](../docs/BRINGUP_STATUS.md). Do not use these counts as a flash or build gate.


- Device manifests: 16 file(s): `evidence/treeui/vendor/etc/vintf/manifest.xml`, `evidence/treeui/vendor/etc/vintf/manifest/manifest.xml`, `evidence/treeui/vendor/etc/vintf/manifest/android.hardware.cas@1.2-service.xml`, `evidence/treeui/vendor/etc/vintf/manifest/android.hardware.wifi.hostapd.xml`, `evidence/treeui/vendor/etc/vintf/manifest/hyper-default-sec.xml`, `evidence/treeui/vendor/etc/vintf/manifest/vendor.samsung.hardware.wifi@2.0-service.xml`, `evidence/treeui/vendor/etc/vintf/manifest/manifest_android.hardware.drm@1.3-service.clearkey.xml`, `evidence/treeui/vendor/etc/vintf/manifest/sec.android.hardware.nfc@1.2-service.xml`, `evidence/treeui/vendor/etc/vintf/manifest/manifest_android.hardware.drm@1.3-service.widevine.xml`, `evidence/treeui/vendor/etc/vintf/manifest/android.hardware.wifi@1.0-service.xml`, `evidence/treeui/vendor/etc/vintf/manifest/lights-default-sec.xml`, `evidence/treeui/vendor/etc/vintf/manifest/android.hardware.health@2.1-samsung.xml`, `evidence/treeui/vendor/etc/vintf/manifest/android.hardware.usb@1.1-service.exynos9611.xml`, `evidence/treeui/vendor/etc/vintf/manifest/power-samsung.xml`, `evidence/treeui/vendor/etc/vintf/manifest/vendor.samsung.hardware.thermal@1.0-manifest.xml`, `evidence/treeui/vendor/etc/vintf/manifest/vendor.samsung.hardware.wifi.hostapd.xml` (root type=device, version=2.0)
- Framework matrix: `evidence/android15-framework-matrix-202404.xml` (type=framework, level=202404)
- Device HAL declarations: **53**; matrix HAL entries: **83**

> The AOSP matrix lists the framework HAL catalogue for this API level. Optionality is not encoded in the upstream file as distributed; entries are therefore a **coverage catalogue**, not a per-device mandatory list. Items marked MISSING/FORMAT/VERSION are hard incompatibilities where the framework expects that interface.

| Status | Matrix HAL | Required versions | Provided versions | Instances (matrix) |
| --- | --- | --- | --- | --- |
| MISSING | `aidl android.hardware.audio.core` | 1.0-2.0 | - | a2dp, bluetooth, default, hearing_aid, msd, r_submix, stub, usb |
| FORMAT-HIDL | `aidl android.hardware.audio.effect` | 1.0-2.0 | - | default |
| MISSING | `aidl android.hardware.audio.sounddose` | 1.0-3.0 | - | default |
| MISSING | `aidl android.hardware.authsecret` | 1.0-1.0 | - | default |
| MISSING | `aidl android.hardware.automotive.audiocontrol` | 2.0-4.0 | - | default |
| MISSING | `aidl android.hardware.automotive.can` | 1.0-1.0 | - | default |
| MISSING | `aidl android.hardware.automotive.evs` | 1.0-2.0 | - | regex:[a-z]+/[0-9]+ |
| MISSING | `aidl android.hardware.macsec` | 1.0-1.0 | - | default |
| MISSING | `aidl android.hardware.automotive.occupant_awareness` | 1.0-1.0 | - | default |
| MISSING | `aidl android.hardware.automotive.vehicle` | 1.0-3.0 | - | default |
| MISSING | `aidl android.hardware.automotive.remoteaccess` | 1.0-2.0 | - | default |
| MISSING | `aidl android.hardware.automotive.ivn` | - | - | default |
| MISSING | `aidl android.hardware.biometrics.face` | 3.0-4.0 | - | default, virtual |
| FORMAT-HIDL | `aidl android.hardware.biometrics.fingerprint` | 3.0-4.0 | - | default, virtual |
| FORMAT-HIDL | `aidl android.hardware.bluetooth` | - | - | default |
| MISSING | `aidl android.hardware.bluetooth.audio` | 3.0-4.0 | - | default |
| MISSING | `aidl android.hardware.bluetooth.ranging` | 1.0-1.0 | - | default |
| MISSING | `aidl android.hardware.bluetooth.finder` | 1.0-1.0 | - | default |
| MISSING | `aidl android.hardware.bluetooth.lmp_event` | 1.0-1.0 | - | default |
| MISSING | `aidl android.hardware.boot` | - | - | default |
| MISSING | `aidl android.hardware.broadcastradio` | 1.0-2.0 | - | regex:.* |
| FORMAT-HIDL | `aidl android.hardware.camera.provider` | 1.0-3.0 | - | regex:[^/]+/[0-9]+ |
| FORMAT-HIDL | `aidl android.hardware.cas` | - | - | default |
| MISSING | `aidl android.hardware.confirmationui` | 1.0-1.0 | - | default |
| MISSING | `aidl android.hardware.contexthub` | 3.0-3.0 | - | default |
| FORMAT-HIDL | `aidl android.hardware.drm` | 1.0-1.0 | - | regex:.* |
| MISSING | `aidl android.hardware.dumpstate` | - | - | default |
| FORMAT-HIDL | `aidl android.hardware.gatekeeper` | 1.0-1.0 | - | default |
| FORMAT-HIDL | `aidl android.hardware.gnss` | 2.0-4.0 | - | default |
| FORMAT-HIDL | `aidl android.hardware.graphics.allocator` | 1.0-2.0 | - | default |
| MISSING | `aidl android.hardware.graphics.composer3` | 3.0-3.0 | - | default |
| FORMAT-HIDL | `aidl android.hardware.health` | 3.0-3.0 | - | default |
| MISSING | `aidl android.hardware.health.storage` | 1.0-1.0 | - | default |
| MISSING | `aidl android.hardware.identity` | 1.0-5.0 | - | default |
| MISSING | `aidl android.hardware.net.nlinterceptor` | - | - | default |
| MISSING | `aidl android.hardware.oemlock` | 1.0-1.0 | - | default |
| MISSING | `aidl android.hardware.ir` | 1.0-1.0 | - | default |
| MISSING | `aidl android.hardware.input.processor` | 1.0-1.0 | - | default |
| MISSING | `aidl android.hardware.security.secretkeeper` | 1.0-1.0 | - | default, nonsecure |
| MISSING | `aidl android.hardware.security.keymint` | 1.0-3.0 | - | default, strongbox |
| MISSING | `aidl android.hardware.security.keymint` | 1.0-3.0 | - | default, strongbox |
| MATCH | `aidl android.hardware.light` | 2.0-2.0 |  | default |
| MISSING | `aidl android.hardware.media.c2` | 1.0-1.0 | - | regex:default[0-9]*, regex:vendor[0-9]*_software |
| FORMAT-HIDL | `aidl android.hardware.memtrack` | 1.0-1.0 | - | default |
| MISSING | `aidl android.hardware.neuralnetworks` | 1.0-4.0 | - | regex:.* |
| FORMAT-HIDL | `aidl android.hardware.nfc` | - | - | default |
| MATCH | `aidl android.hardware.power` | 5.0-5.0 |  | default |
| MISSING | `aidl android.hardware.power.stats` | 2.0-2.0 | - | default |
| FORMAT-HIDL | `aidl android.hardware.radio.config` | 3.0-3.0 | - | default |
| MISSING | `aidl android.hardware.radio.data` | 3.0-3.0 | - | slot1, slot2, slot3 |
| MISSING | `aidl android.hardware.radio.messaging` | 3.0-3.0 | - | slot1, slot2, slot3 |
| MISSING | `aidl android.hardware.radio.modem` | 3.0-3.0 | - | slot1, slot2, slot3 |
| MISSING | `aidl android.hardware.radio.network` | 3.0-3.0 | - | slot1, slot2, slot3 |
| MISSING | `aidl android.hardware.radio.sim` | 3.0-3.0 | - | slot1, slot2, slot3 |
| MISSING | `aidl android.hardware.radio.sap` | 1.0-1.0 | - | slot1, slot2, slot3 |
| MISSING | `aidl android.hardware.radio.voice` | 3.0-3.0 | - | slot1, slot2, slot3 |
| MISSING | `aidl android.hardware.radio.ims` | 2.0-2.0 | - | slot1, slot2, slot3 |
| MISSING | `aidl android.hardware.radio.ims.media` | 2.0-2.0 | - | default |
| MISSING | `aidl android.hardware.rebootescrow` | 1.0-1.0 | - | default |
| MISSING | `aidl android.hardware.secure_element` | 1.0-1.0 | - | regex:SIM[1-9][0-9]*, regex:eSE[1-9][0-9]* |
| MISSING | `aidl android.hardware.security.authgraph` | 1.0-1.0 | - | nonsecure |
| MISSING | `aidl android.hardware.security.secureclock` | 1.0-1.0 | - | default |
| MISSING | `aidl android.hardware.security.sharedsecret` | 1.0-1.0 | - | default, regex:.*, strongbox |
| FORMAT-HIDL | `aidl android.hardware.sensors` | 2.0-2.0 | - | default |
| MISSING | `aidl android.hardware.soundtrigger3` | 1.0-2.0 | - | default |
| MISSING | `aidl android.hardware.tetheroffload` | 1.0-1.0 | - | default |
| FORMAT-HIDL | `aidl android.hardware.thermal` | 2.0-2.0 | - | default |
| MISSING | `aidl android.hardware.threadnetwork` | 1.0-1.0 | - | regex:chip[0-9]+ |
| MISSING | `aidl android.hardware.tv.hdmi.cec` | 1.0-1.0 | - | default |
| MISSING | `aidl android.hardware.tv.hdmi.earc` | 1.0-1.0 | - | default |
| MISSING | `aidl android.hardware.tv.hdmi.connection` | 1.0-1.0 | - | default |
| MISSING | `aidl android.hardware.tv.tuner` | 1.0-2.0 | - | default |
| MISSING | `aidl android.hardware.tv.input` | 1.0-2.0 | - | default |
| FORMAT-HIDL | `aidl android.hardware.usb` | 1.0-3.0 | - | default |
| MISSING | `aidl android.hardware.usb.gadget` | - | - | default |
| FORMAT-HIDL | `aidl android.hardware.vibrator` | 1.0-2.0 | - | default |
| FORMAT-HIDL | `aidl android.hardware.vibrator` | 1.0-2.0 | - | default |
| MISSING | `aidl android.hardware.weaver` | 2.0-2.0 | - | default |
| FORMAT-HIDL | `aidl android.hardware.wifi` | 1.0-2.0 | - | default |
| MISSING | `aidl android.hardware.uwb` | 1.0-1.0 | - | default |
| FORMAT-HIDL | `aidl android.hardware.wifi.hostapd` | 1.0-2.0 | - | default |
| FORMAT-HIDL | `aidl android.hardware.wifi.supplicant` | 2.0-3.0 | - | default |
| MISSING | `native mapper` | 5.0-5.0 | - | regex:.* |

## Summary

- FORMAT-HIDL: 21
- MATCH: 2
- MISSING: 60

