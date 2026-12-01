# Proposed xUI architecture and donor strategy

## Objective decomposition

A "bootable One UI 7-based build" requires all of the following to succeed:

1. **S-Boot handoff** — a well-formed Android boot image (kernel + ramdisk + appended DTB).
2. **Kernel boot** — Exynos 7904 kernel from the M30, with working eMMC/DM-verity path.
3. **Root mount** — `system`, `vendor`, `product`/`odm` mapped correctly for this
   non-dynamic-partition device.
4. **Vendor compatibility** — M30 HALs satisfy the donor system's VINTF requirements.
5. **Framework start** — One UI 7 `system_server` reaches a usable state.

Layers 1–3 are the **bootability milestone**; layers 4–5 define whether the result
can honestly be called One UI 7.

## Layer model

```
┌─────────────────────────────────────────────────────────┐
│ One UI 7 system layer (DONOR)                           │
│ system/, framework, apps, One UI 7 resources            │
│ Android 15 / API 35                                     │
├─────────────────────────────────────────────────────────┤
│ Treble interface layer (MISMATCH RISK — see COMPATIBILITY)│
│ VINTF manifests, HIDL/AIDL HALs, sepolicy, fstab        │
├─────────────────────────────────────────────────────────┤
│ Hardware layer (M30 — MUST stay device-specific)        │
│ stock S-Boot, M30 kernel + DTB/dtbo, vendor blobs,      │
│ modem / persist / fsg / fsc, OrangeFox recovery         │
└─────────────────────────────────────────────────────────┘
```

**Rule:** never replace the hardware layer with donor files. The donor contributes
system-side code only. Device identity, DTB, dtbo, modem and calibration stay M30.

## Donor selection

No Exynos 7904 device ever shipped One UI 7, so an exact-platform donor does not
exist. Selection criteria, in order:

1. Android 15 / One UI 7 firmware availability.
2. 1080 × 2340 panel (matches M30 exactly).
3. Exynos vendor stack (closer HAL behaviour than Qualcomm).
4. arm64, non-dynamic-partition compatibility where possible.

| Candidate | SoC | Panel | One UI 7 | Score |
| --- | --- | --- | --- | --- |
| Galaxy A55 5G `SM-A556B` | Exynos 1480 | 1080×2340 | yes | **primary** |
| Galaxy S24 `SM-S921B` | Exynos 2400 | 1080×2340 | yes | secondary / diff |
| Galaxy A35 `SM-A356B` | Exynos 1380 | 1080×2340 | yes | secondary / diff |
| Galaxy S25 `SM-S931B` | Exynos 2500 | 1440×3120 | yes | poor panel/size match |
| Galaxy A30 `SM-A305F` | Exynos 7904 | 1080×2340 | **no** (One UI ≤3.1) | SoC match, no usable base |

**Primary donor: One UI 7 firmware for `SM-A556B` (Galaxy A55 5G).**
Rationale: exact panel match, Exynos lineage, publicly distributed firmware.
Fallback donor: `SM-S921B` (S24), used only for differential analysis if the A55
build proves unsuitable. Donor Android build ID, security patch and CSC must be
recorded before any extraction (not yet done — **unverified**).

## Hardware base

`SM-M305F / M305FDDU8CVK1` (bootloader rev 8) is the only acceptable hardware
base. The local `ASBA` (BL1, 2019) package is a **documentation reference only**:
Samsung anti-rollback prevents downgrading the bootloader, and its vendor blobs
are two Android generations older than the device's installed firmware.

Required from the hardware base:
- `boot.img` (current, hash verified on device), including the correct appended DTB
- `dtbo.img` / DTB overlays
- `vendor`, `odm`, `product`, `firmware`, `persist`, `modemst1/2`, `fsg`, `fsc`
- M30 kernel source from Samsung Open Source (matching `M305FDDU8CVK1`)

## Two build flavours

1. **`xui-boot-probe`** — stock M30 kernel + valid DTB + minimal ramdisk.
   Purpose: prove layers 1–3 and settle the S-Boot question. This is *not* xUI and
   will never be presented as such.
2. **`xui-full`** — donor One UI 7 system + M30 hardware layer.
   Purpose: the actual port. Blocked until the VINTF/vendor gap is characterized.

Both are built in GitHub Actions where possible; only tiny inspection artifacts
are kept locally (~5 GB free disk at project start).

## Build/reproducibility rules

- Every downloaded archive is recorded with source URL, CSC, build ID and SHA256.
- Every produced image gets a SHA256 and a manifest of inputs.
- CI logs are downloaded as text artifacts; full source trees stay in the runner.
- Version tags: `xui-0.1-boot-probe`, `xui-0.2-system-attempt`, etc.
- No cosmetic work (themes, icons, boot animation) before a boot result exists.
