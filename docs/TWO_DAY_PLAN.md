# Prioritized 48-hour implementation plan

Start: 2026-12-01. Times are relative elapsed hours; each phase ends with an
evidence entry in `evidence/EVIDENCE_LOG.md`.

## Day 1 — analyze and prepare (no device writes)

| Phase | Work | Exit criterion |
| --- | --- | --- |
| D1-0 (done) | Create xUI tree, GitHub repo, device profile, gap register | repo exists, docs committed |
| D1-1 | Acquire donor firmware **metadata** (A55 One UI 7) and current M305FDDU8CVK1 firmware metadata; record URLs, build IDs, SHA256. Do not extract full payloads locally. | donor + base build IDs and checksums recorded |
| D1-2 | Parse the preserved/current M30 boot image: kernel version, cmdline, DTB, ramdisk structure. Check kernel config for EROFS/DM_VERITY. | boot-image report written |
| D1-3 | Determine exact installed Android/One UI version and partition sizes from firmware metadata or a **read-only** recovery session (requires user OK). | device profile updated with verified facts |
| D1-4 | Obtain matching M30 kernel source (Samsung Open Source) and toolchain; set up GitHub Actions kernel build. | CI can build stock defconfig kernel |
| D1-5 | Extract only needed donor pieces (system file list/sizes, fstab, VINTF, sepolicy) by streaming — not the whole 3 GB payload. | VINTF/size report written |
| D1-6 | Decide go/no-go for `xui-full` assembly; build `xui-boot-probe` packaging regardless. | decision recorded with reasons |

## Day 2 — assemble, build, test (conditional)

| Phase | Work | Exit criterion |
| --- | --- | --- |
| D2-1 | Assemble `xui-full` candidate: donor system + M30 boot/vendor/DTB, fstab adapted, static checks pass. | candidate image + manifest + SHA256 |
| D2-2 | CI build/flashable package; download only small artifacts. | CI run URL, artifact hashes |
| D2-3 | **Only if** candidate exists and safety gates pass: request explicit user authorization for a BOOT-only write (or recovery-based test), flash with `--no-reboot`, verify readback, perform **one** boot, collect pmsg/last_kmsg. | evidence directory with logs or explicit no-go |
| D2-4 | Honest status report: what booted, what did not, remaining blockers. | final report committed |

## No-go conditions (stop and report, do not improvise)

- Device identity/bootloader/recovery state does not match the known profile.
- No verified backup of the partition about to be touched.
- Donor system image does not fit the target partition.
- VINTF requires HALs absent from M30 vendor and no shim is available in time.
- User has not given explicit authorization for the specific physical step.

## Milestones (smallest testable first)

1. **M1 — static:** repo + facts + gap register. *(achieved at project start)*
2. **M2 — analysis:** boot image + firmware metadata + partition map understood.
3. **M3 — build:** stock M30 kernel rebuilds in CI from matched source.
4. **M4 — package:** `xui-boot-probe` image with valid DTB and ramdisk exists.
5. **M5 — boot:** one authorized test with logs; **only then** claim bootability.
6. **M6 — xUI:** donor system image assembled and booted; functionality matrix filled in.

## Time-boxing rule

If M2 or M3 is not reached by the end of Day 1, skip M6 assembly and spend Day 2
on M4/M5 plus a detailed blocker report. Never sacrifice evidence for a demo.
