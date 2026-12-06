# xUI

**One UI 7-based ROM port for the Samsung Galaxy M30 (SM-M305F / `m30lte`).**

- **Target:** Galaxy M30, SM-M305F, codename `m30lte`,board `Universal7904`
- **SoC:** Samsung Exynos 7904 / S5E7904 (6× Cortex-A53 + 2× Cortex-A73), ARM64
- **Display:** 1080 × 2340
- **Goal (48 h):** a *bootable* build first; hardware enablement second
- **Status (2026-12-01):** **research / environment phase — no build, no flash, no boot test performed**

This is a clean project. `~/Projects/m30lte-ios` is treated strictly as **read-only reference**;
no xUI file, branch, artifact or backup touches it.

> **Current assessment:** No flashable port exists. Historical VINTF counts are
> exploratory and some source evidence is missing; see [bring-up status](docs/BRINGUP_STATUS.md).

## Quick index

| Document | Purpose |
| --- | --- |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Proposed xUI architecture and donor strategy |
| [docs/VENDOR_COMPATIBILITY.md](docs/VENDOR_COMPATIBILITY.md) | Vendor-first VINTF, HAL, SELinux and linker compatibility |
| [docs/THREE_WAY_VENDOR_MATRIX.md](docs/THREE_WAY_VENDOR_MATRIX.md) | BL1 vs installed BL8 vs TreeUI+ vendor decision |
| [docs/SMALLEST_BOOT_EXPERIMENT.md](docs/SMALLEST_BOOT_EXPERIMENT.md) | Smallest safe boot experiment and gates |
| [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md) | Exynos 7904 / boot-chain / partition compatibility assessment |
| [docs/TWO_DAY_PLAN.md](docs/TWO_DAY_PLAN.md) | Prioritized 48-hour implementation plan |
| [docs/DEVICE_PROFILE.md](docs/DEVICE_PROFILE.md) | Verified device facts and evidence sources |
| [docs/SAFETY.md](docs/SAFETY.md) | Device safety rules and flash gates |
| [evidence/BOOT_IMAGE_ANALYSIS.md](evidence/BOOT_IMAGE_ANALYSIS.md) | Verified boot image facts (kernel 4.4.177, fstab, DTB) |
| [evidence/INVENTORY.md](evidence/INVENTORY.md) | Local artifacts, firmware sources, checksums |
| [evidence/EVIDENCE_LOG.md](evidence/EVIDENCE_LOG.md) | Chronological, evidence-only progress log |

## Ground rules

1. Nothing is claimed as working without a recorded test.
2. Bootability ≠ functionality. A booting build will be reported as such, nothing more.
3. No destructive device operation without an explicit, per-step user authorization.
4. No repartitioning, no bootloader-critical writes, no silent flashes.
5. Large firmware/source trees are analyzed by streaming; CI is preferred over local disk.

## Repository

GitHub: `tejaskhanna989/xui-m30` — <https://github.com/tejaskhanna989/xui-m30>
