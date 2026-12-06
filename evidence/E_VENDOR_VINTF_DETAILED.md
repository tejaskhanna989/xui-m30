# E-vendor VINTF Detailed Report

> **Evidence qualification (2026-12-06):** Historical comparison counts below are exploratory, not a VINTF compatibility verdict or a count of required shims. Matrix level applicability, interface/instance matching and the actual One UI 7 donor have not been validated; some source files are absent from this checkout. See [bring-up status](../docs/BRINGUP_STATUS.md). Do not use these counts as a flash or build gate.


**Matrix:** `evidence/android15-framework-matrix-202404.xml` (level=202404, type=framework)
**Manifests:** 16 file(s)
**Device HAL declarations:** 53
**Framework matrix entries:** 83

## Summary

- **FORMAT-HIDL**: 21
- **MATCH**: 2
- **MISSING**: 60

## By Category

| Category | MATCH | FORMAT-HIDL | VERSION | MISSING | Total |
| --- | --- | --- | --- | --- | --- |
| Audio | 0 | 1 | 0 | 4 | 5 |
| Biometrics | 0 | 1 | 0 | 1 | 2 |
| Bluetooth | 0 | 1 | 0 | 3 | 4 |
| Camera | 0 | 1 | 0 | 0 | 1 |
| DRM/CAS | 0 | 2 | 0 | 0 | 2 |
| Graphics/Mapper | 0 | 1 | 0 | 2 | 3 |
| Health | 0 | 1 | 0 | 1 | 2 |
| Light | 1 | 0 | 0 | 0 | 1 |
| Memtrack | 0 | 1 | 0 | 0 | 1 |
| Other | 0 | 2 | 0 | 11 | 13 |
| Other Framework | 0 | 1 | 0 | 24 | 25 |
| Power | 1 | 0 | 0 | 1 | 2 |
| Radio/RIL | 0 | 1 | 0 | 10 | 11 |
| Security/Keymaster | 0 | 1 | 0 | 3 | 4 |
| Sensors | 0 | 1 | 0 | 0 | 1 |
| Thermal | 0 | 1 | 0 | 0 | 1 |
| Vibrator | 0 | 2 | 0 | 0 | 2 |
| Wi-Fi | 0 | 3 | 0 | 0 | 3 |

## Detailed Entries

| # | Matrix HAL | Required Versions | Required Instances | Vendor Versions | Vendor Instances | Classification | Category |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `aidl android.hardware.audio.core` | 1.0-2.0 | a2dp, bluetooth, default, hearing_aid, msd, r_submix, stub, usb | - | - | **MISSING** | Audio |
| 2 | `aidl android.hardware.audio.effect` | 1.0-2.0 | default | - | - | **FORMAT-HIDL** | Audio |
| 3 | `aidl android.hardware.audio.sounddose` | 1.0-3.0 | default | - | - | **MISSING** | Audio |
| 4 | `aidl android.hardware.authsecret` | 1.0-1.0 | default | - | - | **MISSING** | Other Framework |
| 5 | `aidl android.hardware.automotive.audiocontrol` | 2.0-4.0 | default | - | - | **MISSING** | Audio |
| 6 | `aidl android.hardware.automotive.can` | 1.0-1.0 | default | - | - | **MISSING** | Other Framework |
| 7 | `aidl android.hardware.automotive.evs` | 1.0-2.0 | regex:[a-z]+/[0-9]+ | - | - | **MISSING** | Other Framework |
| 8 | `aidl android.hardware.macsec` | 1.0-1.0 | default | - | - | **MISSING** | Other Framework |
| 9 | `aidl android.hardware.automotive.occupant_awareness` | 1.0-1.0 | default | - | - | **MISSING** | Other Framework |
| 10 | `aidl android.hardware.automotive.vehicle` | 1.0-3.0 | default | - | - | **MISSING** | Other Framework |
| 11 | `aidl android.hardware.automotive.remoteaccess` | 1.0-2.0 | default | - | - | **MISSING** | Other Framework |
| 12 | `aidl android.hardware.automotive.ivn` | - | default | - | - | **MISSING** | Other Framework |
| 13 | `aidl android.hardware.biometrics.face` | 3.0-4.0 | default, virtual | - | - | **MISSING** | Biometrics |
| 14 | `aidl android.hardware.biometrics.fingerprint` | 3.0-4.0 | default, virtual | - | - | **FORMAT-HIDL** | Biometrics |
| 15 | `aidl android.hardware.bluetooth` | - | default | - | - | **FORMAT-HIDL** | Bluetooth |
| 16 | `aidl android.hardware.bluetooth.audio` | 3.0-4.0 | default | - | - | **MISSING** | Audio |
| 17 | `aidl android.hardware.bluetooth.ranging` | 1.0-1.0 | default | - | - | **MISSING** | Bluetooth |
| 18 | `aidl android.hardware.bluetooth.finder` | 1.0-1.0 | default | - | - | **MISSING** | Bluetooth |
| 19 | `aidl android.hardware.bluetooth.lmp_event` | 1.0-1.0 | default | - | - | **MISSING** | Bluetooth |
| 20 | `aidl android.hardware.boot` | - | default | - | - | **MISSING** | Other Framework |
| 21 | `aidl android.hardware.broadcastradio` | 1.0-2.0 | regex:.* | - | - | **MISSING** | Radio/RIL |
| 22 | `aidl android.hardware.camera.provider` | 1.0-3.0 | regex:[^/]+/[0-9]+ | - | - | **FORMAT-HIDL** | Camera |
| 23 | `aidl android.hardware.cas` | - | default | - | - | **FORMAT-HIDL** | DRM/CAS |
| 24 | `aidl android.hardware.confirmationui` | 1.0-1.0 | default | - | - | **MISSING** | Other Framework |
| 25 | `aidl android.hardware.contexthub` | 3.0-3.0 | default | - | - | **MISSING** | Other Framework |
| 26 | `aidl android.hardware.drm` | 1.0-1.0 | regex:.* | - | - | **FORMAT-HIDL** | DRM/CAS |
| 27 | `aidl android.hardware.dumpstate` | - | default | - | - | **MISSING** | Other Framework |
| 28 | `aidl android.hardware.gatekeeper` | 1.0-1.0 | default | - | - | **FORMAT-HIDL** | Security/Keymaster |
| 29 | `aidl android.hardware.gnss` | 2.0-4.0 | default | - | - | **FORMAT-HIDL** | Other |
| 30 | `aidl android.hardware.graphics.allocator` | 1.0-2.0 | default | - | - | **FORMAT-HIDL** | Graphics/Mapper |
| 31 | `aidl android.hardware.graphics.composer3` | 3.0-3.0 | default | - | - | **MISSING** | Graphics/Mapper |
| 32 | `aidl android.hardware.health` | 3.0-3.0 | default | - | - | **FORMAT-HIDL** | Health |
| 33 | `aidl android.hardware.health.storage` | 1.0-1.0 | default | - | - | **MISSING** | Health |
| 34 | `aidl android.hardware.identity` | 1.0-5.0 | default | - | - | **MISSING** | Other Framework |
| 35 | `aidl android.hardware.net.nlinterceptor` | - | default | - | - | **MISSING** | Other Framework |
| 36 | `aidl android.hardware.oemlock` | 1.0-1.0 | default | - | - | **MISSING** | Other Framework |
| 37 | `aidl android.hardware.ir` | 1.0-1.0 | default | - | - | **MISSING** | Other Framework |
| 38 | `aidl android.hardware.input.processor` | 1.0-1.0 | default | - | - | **MISSING** | Other Framework |
| 39 | `aidl android.hardware.security.secretkeeper` | 1.0-1.0 | default, nonsecure | - | - | **MISSING** | Other Framework |
| 40 | `aidl android.hardware.security.keymint` | 1.0-3.0 | default, strongbox | - | - | **MISSING** | Security/Keymaster |
| 41 | `aidl android.hardware.security.keymint` | 1.0-3.0 | default, strongbox | - | - | **MISSING** | Security/Keymaster |
| 42 | `aidl android.hardware.light` | 2.0-2.0 | default |  |  | **MATCH** | Light |
| 43 | `aidl android.hardware.media.c2` | 1.0-1.0 | regex:default[0-9]*, regex:vendor[0-9]*_software | - | - | **MISSING** | Other |
| 44 | `aidl android.hardware.memtrack` | 1.0-1.0 | default | - | - | **FORMAT-HIDL** | Memtrack |
| 45 | `aidl android.hardware.neuralnetworks` | 1.0-4.0 | regex:.* | - | - | **MISSING** | Other Framework |
| 46 | `aidl android.hardware.nfc` | - | default | - | - | **FORMAT-HIDL** | Other Framework |
| 47 | `aidl android.hardware.power` | 5.0-5.0 | default |  |  | **MATCH** | Power |
| 48 | `aidl android.hardware.power.stats` | 2.0-2.0 | default | - | - | **MISSING** | Power |
| 49 | `aidl android.hardware.radio.config` | 3.0-3.0 | default | - | - | **FORMAT-HIDL** | Radio/RIL |
| 50 | `aidl android.hardware.radio.data` | 3.0-3.0 | slot1, slot2, slot3 | - | - | **MISSING** | Radio/RIL |
| 51 | `aidl android.hardware.radio.messaging` | 3.0-3.0 | slot1, slot2, slot3 | - | - | **MISSING** | Radio/RIL |
| 52 | `aidl android.hardware.radio.modem` | 3.0-3.0 | slot1, slot2, slot3 | - | - | **MISSING** | Radio/RIL |
| 53 | `aidl android.hardware.radio.network` | 3.0-3.0 | slot1, slot2, slot3 | - | - | **MISSING** | Radio/RIL |
| 54 | `aidl android.hardware.radio.sim` | 3.0-3.0 | slot1, slot2, slot3 | - | - | **MISSING** | Radio/RIL |
| 55 | `aidl android.hardware.radio.sap` | 1.0-1.0 | slot1, slot2, slot3 | - | - | **MISSING** | Radio/RIL |
| 56 | `aidl android.hardware.radio.voice` | 3.0-3.0 | slot1, slot2, slot3 | - | - | **MISSING** | Radio/RIL |
| 57 | `aidl android.hardware.radio.ims` | 2.0-2.0 | slot1, slot2, slot3 | - | - | **MISSING** | Radio/RIL |
| 58 | `aidl android.hardware.radio.ims.media` | 2.0-2.0 | default | - | - | **MISSING** | Radio/RIL |
| 59 | `aidl android.hardware.rebootescrow` | 1.0-1.0 | default | - | - | **MISSING** | Other Framework |
| 60 | `aidl android.hardware.secure_element` | 1.0-1.0 | regex:SIM[1-9][0-9]*, regex:eSE[1-9][0-9]* | - | - | **MISSING** | Other |
| 61 | `aidl android.hardware.security.authgraph` | 1.0-1.0 | nonsecure | - | - | **MISSING** | Other |
| 62 | `aidl android.hardware.security.secureclock` | 1.0-1.0 | default | - | - | **MISSING** | Other |
| 63 | `aidl android.hardware.security.sharedsecret` | 1.0-1.0 | default, regex:.*, strongbox | - | - | **MISSING** | Other |
| 64 | `aidl android.hardware.sensors` | 2.0-2.0 | default | - | - | **FORMAT-HIDL** | Sensors |
| 65 | `aidl android.hardware.soundtrigger3` | 1.0-2.0 | default | - | - | **MISSING** | Other Framework |
| 66 | `aidl android.hardware.tetheroffload` | 1.0-1.0 | default | - | - | **MISSING** | Other |
| 67 | `aidl android.hardware.thermal` | 2.0-2.0 | default | - | - | **FORMAT-HIDL** | Thermal |
| 68 | `aidl android.hardware.threadnetwork` | 1.0-1.0 | regex:chip[0-9]+ | - | - | **MISSING** | Other Framework |
| 69 | `aidl android.hardware.tv.hdmi.cec` | 1.0-1.0 | default | - | - | **MISSING** | Other |
| 70 | `aidl android.hardware.tv.hdmi.earc` | 1.0-1.0 | default | - | - | **MISSING** | Other |
| 71 | `aidl android.hardware.tv.hdmi.connection` | 1.0-1.0 | default | - | - | **MISSING** | Other |
| 72 | `aidl android.hardware.tv.tuner` | 1.0-2.0 | default | - | - | **MISSING** | Other |
| 73 | `aidl android.hardware.tv.input` | 1.0-2.0 | default | - | - | **MISSING** | Other Framework |
| 74 | `aidl android.hardware.usb` | 1.0-3.0 | default | - | - | **FORMAT-HIDL** | Other |
| 75 | `aidl android.hardware.usb.gadget` | - | default | - | - | **MISSING** | Other |
| 76 | `aidl android.hardware.vibrator` | 1.0-2.0 | default | - | - | **FORMAT-HIDL** | Vibrator |
| 77 | `aidl android.hardware.vibrator` | 1.0-2.0 | default | - | - | **FORMAT-HIDL** | Vibrator |
| 78 | `aidl android.hardware.weaver` | 2.0-2.0 | default | - | - | **MISSING** | Security/Keymaster |
| 79 | `aidl android.hardware.wifi` | 1.0-2.0 | default | - | - | **FORMAT-HIDL** | Wi-Fi |
| 80 | `aidl android.hardware.uwb` | 1.0-1.0 | default | - | - | **MISSING** | Other Framework |
| 81 | `aidl android.hardware.wifi.hostapd` | 1.0-2.0 | default | - | - | **FORMAT-HIDL** | Wi-Fi |
| 82 | `aidl android.hardware.wifi.supplicant` | 2.0-3.0 | default | - | - | **FORMAT-HIDL** | Wi-Fi |
| 83 | `native mapper` | 5.0-5.0 | regex:.* | - | - | **MISSING** | Graphics/Mapper |
