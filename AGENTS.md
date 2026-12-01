# Working in xUI

Read `README.md`, `docs/DEVICE_PROFILE.md`, `docs/COMPATIBILITY.md` and
`evidence/EVIDENCE_LOG.md` before starting work.

- The user switches agents frequently. Update `evidence/EVIDENCE_LOG.md` after each
  milestone and before stopping. Separate **observed facts** from **hypotheses**.
- Treat `~/Projects/m30lte-ios` as a read-only reference. Do not edit, build in,
  delete from or commit to it. Copy facts, never files, unless explicitly asked.
- Keep device dumps, serial numbers and vendor/firmware binaries out of git.
  Record their paths and SHA256 sums in `evidence/INVENTORY.md` instead.
- Disk is tight (~5 GB free at project start). Do not extract full 3 GB firmware
  payloads locally; stream, extract only small components (boot/vendor config),
  and prefer GitHub Actions for real builds.
- Commit completed research/docs. Use `gh` for CI runs and logs.
- Physical steps require a fresh identity gate (SM-M305F / `m30lte` / known
  bootloader / recovery state), a verified backup, readback verification and
  explicit user approval for **each** operation.
