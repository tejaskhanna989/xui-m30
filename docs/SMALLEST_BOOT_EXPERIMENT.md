# Smallest bootable experiment (vendor-first, device-safe)

> **Evidence qualification (2026-12-06):** Historical comparison counts below are exploratory, not a VINTF compatibility verdict or a count of required shims. Matrix level applicability, interface/instance matching and the actual One UI 7 donor have not been validated; some source files are absent from this checkout. See [bring-up status](../docs/BRINGUP_STATUS.md). Do not use these counts as a flash or build gate.


Goal: settle the **boot-chain/kernel handoff** question with the smallest
possible test, without changing the system, vendor, firmware or partitions.

**No physical step in this document has been executed. Nothing here is a claim
of a boot result.**

## Experiment E0 — static VINTF/SELinux check (done, zero device risk)

Already completed: `docs/VENDOR_COMPATIBILITY.md`,
`evidence/VINTF_COMPARISON.md`. Result: framework-only port blocked; 0/83
direct HAL matches. This is analysis, not a boot.

## Experiment E1 — "diagnostic ramdisk" boot probe (smallest device test)

### What it is

A temporary Android boot image built from:

- **original M30 kernel** (Linux 4.4.177, SHA256
  `66cebf92450d4b90fae15e378be318bfec72d81f09e093e77dcc8be88a5bfec3`)
- **original Samsung `DTBD` container** (8,347,648 B, SHA256
  `edc4e7190ce89ff9bf47f6353f35638c7c48e3d700e3f9abe48eec2966790efd`)
- a **minimal ramdisk** whose `init` only writes a marker into pmsg/console and
  sleeps; it does **not** mount `system`, `vendor` or `data`, and does not start
  Android frameworks
- original kernel cmdline + `androidboot.selinux=permissive`

It tests exactly one thing: whether S-Boot hands off and the M30 kernel executes
our boot image. It cannot tell us anything about One UI 7 or vendor HALs.

### What it does NOT do

- no donor code, no Android 15 system, no One UI 7 component
- no write to `system`, `vendor`, `data`, `persist`, `modem*`, `vbmeta`, bootloader
- no repartition, no PIT change, no format
- no permanent flash if a temporary boot path is available; otherwise a
  BOOT-only write with backup + readback + restore

### Safety gates (all mandatory, in order)

1. Device re-identified: `SM-M305F`, `m30lte`, known serial, bootloader
   `M305FDDU8CVK1`, current mode confirmed.
2. BOOT backed up and SHA256 recorded (prior captures disagree: `469c12d2…`,
   `629843b5…`, `5f2e2aa6…` — the current one must be read now).
3. Image hash recorded; identity + hash announced to the user.
4. **Explicit user authorization for this specific BOOT-only step.**
5. `heimdall flash --BOOT <image> --no-reboot` (or temporary boot path).
6. Read BOOT back and verify exact SHA256 before allowing a boot.
7. One boot only. Capture pmsg/`last_kmsg`, framebuffer if available.
8. Restore original BOOT and verify SHA256.

### Success criterion

A marker from our `init` (or M30 kernel console text) appears in pmsg/last_kmsg.
Anything else — including a reset straight to recovery — is a **negative result**
with logs, not a tunable kernel problem to iterate on without new authorization.

### Why start here

Prior custom images had an empty DTB and no `SEANDROIDENFORCE` ramdisk marker,
and S-Boot logged signature failure yet still printed `Starting kernel at
0x80080000...`. E1 uses a correctly formed image with the **original** kernel
and DTB, so it cleanly separates "boot-chain rejects us" from "our payload is
malformed". It is the only experiment that can be run without touching the
vendor partition.

## Experiment E2 — offline system/vendor assembly (no device)

Build a candidate `xui-full` image file containing donor One UI 7 SYSTEM +
original M30 VENDOR + bridge stubs, verified by static VINTF/sepolicy checks.
It stays in CI/local storage and is **not flashed**. Purpose: measure how many
VINTF entries need shims and whether the system fits the fixed `system`
partition. This does not prove bootability.

## Experiment E3 — conditional full boot (NOT authorized, NOT planned now)

Only if E1 succeeds and E2 passes static checks, a full system test would need
explicit authorization, a complete partition backup plan and a donor-specific
VINTF matrix. Current verdict (`docs/VENDOR_COMPATIBILITY.md`) says this is
blocked, so E3 is not proposed for the 48-hour window.

## Ordering rule

E0 → (E1 only with authorization) → E2. Never E3 before E1 and E2 evidence.
No cosmetic changes at any point.
