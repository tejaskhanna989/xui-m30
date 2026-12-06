# Proposed xUI architecture — vendor-first (updated 2026-12-01)

> **Strategy update (2026-12-06):** The user selected the TreeUI+ v2 ROM's
> BOOT, vendor and supporting components as the hardware base, for model
> **SM-M305F**. The exact v2 archive has not been supplied or identified. The
> original-vendor-only design below is historical and is superseded as a
> selection, not as a safety rule. See [bring-up status](BRINGUP_STATUS.md).
> A One UI 7 system donor, compatibility work, and all device safety gates
> are still required; no flash is authorized by this selection.


## Update summary

The architecture has been changed from "donor supplies system + interface layer"
to **vendor-first**: the original Galaxy M30 `vendor` partition and its
proprietary HALs are the hardware implementation baseline and are **retained**.
The One UI 7 donor supplies **SYSTEM/framework only**. Nothing from the donor
`vendor` is used.

## Layer model (authoritative)

```
┌─────────────────────────────────────────────────────────────┐
│ SYSTEM (DONOR — One UI 7, Android 15)                       │
│ system/ framework/ apps/ One UI 7 resources                 │
│ Replaces only the M30 system partition.                     │
├─────────────────────────────────────────────────────────────┤
│ COMPATIBILITY BRIDGE (xUI-authored, smallest possible)      │
│ VINTF shims, HIDL↔AIDL adapters where feasible, linker      │
│ namespace config, sepolicy mapping, fstab adaptation        │
│ This is the only layer allowed to be invented.              │
├─────────────────────────────────────────────────────────────┤
│ VENDOR (ORIGINAL M30 — RETAINED, NEVER REPLACED)             │
│ proprietary HALs, Samsung/Exynos blobs, firmware,           │
│ VINTF manifest, nonplat sepolicy, public.libraries.txt      │
├─────────────────────────────────────────────────────────────┤
│ KERNEL / DT / BOOT (ORIGINAL M30 — RETAINED)                 │
│ Linux 4.4.177, Samsung DTBD container, S-Boot, dtbo         │
├─────────────────────────────────────────────────────────────┤
│ DEVICE FIRMWARE (ORIGINAL M30 — RETAINED)                   │
│ bootloader, modem, persist, EFS/CPEFS, fsg/fsc              │
└─────────────────────────────────────────────────────────────┘
```

**Hard rule:** no A55 (or other donor) `vendor`, kernel, DTB, dtbo, modem,
persist or firmware image is ever copied into an xUI image. The donor is a
**system-only** source.

## Why this shape

- Retaining the original vendor keeps camera, RIL, Wi-Fi, fingerprint, GPU/HWC
  and other proprietary functionality tied to the silicon they were built for.
- Replacing vendor with an A55 vendor would break almost all hardware on an
  Exynos 7904 board and is explicitly no longer the strategy.
- The cost is that all Android 15 ↔ Android 8.1 vendor compatibility work must
  be solved in the thin bridge layer, which is the dominant risk (see
  `docs/VENDOR_COMPATIBILITY.md`).

## Vendor source decision (2026-12-01)

See `docs/THREE_WAY_VENDOR_MATRIX.md`. TreeUI+ 0.9.5 (Android 11, sepolicy 30.0,
VNDK APEX, M30 overlays) is the **best available static vendor foundation**, but
it is S20-derived and must be used as a reference/patch set, not copied blindly.
The installed BL8 vendor remains the authoritative hardware baseline and is not
yet obtained; preferred end state is BL8 vendor + TreeUI M30 adaptation patches.
No vendor currently satisfies the Android 15 VINTF matrix (best: 2/83 matches).

## Build flavours (unchanged intent, new inputs)

1. **`xui-boot-probe`** — original M30 kernel + original DTBD + original ramdisk
   with only a diagnostic `init`. Proves boot-chain/kernel handoff, no system
   change, no vendor change.
2. **`xui-full`** — One UI 7 donor SYSTEM + original M30 VENDOR/KERNEL/DT +
   compatibility bridge. This is the actual framework-only port.

## Donor strategy

- Primary system donor: One UI 7 firmware for `SM-A556B` (Galaxy A55 5G),
  Android 15, 1080×2340 panel match. **SYSTEM/framework only.**
- Secondary donors (`SM-S921B`, `SM-A356B`) for differential system analysis.
- Donor build ID, CSC and checksums must be recorded before extraction.

## Evidence status of the bridge

The bridge is **currently blocked**, not merely unfinished:
- Vendor manifest declares 37 HIDL HALs; Android 15's framework matrix
  (level 202404) lists 82 AIDL HALs + native mapper 5.0 → **0 direct matches**.
- Vendor `plat_sepolicy_vers.txt` = `27.0`; platform policy is level 35.
- Vendor uses `public.libraries.txt` (pre-Android 10 linker) and
  `VNDK 0.0.0`; no `linkerconfig.xml` present.

See `docs/VENDOR_COMPATIBILITY.md` for the full matrix and shim options.

## Reproducibility rules

- Every archive: source URL, build ID/CSC, SHA256 in `evidence/INVENTORY.md`.
- Every image: input manifest + SHA256.
- CI for real builds; local disk only for text/small extracted files.
- No cosmetic work before a boot result exists.
