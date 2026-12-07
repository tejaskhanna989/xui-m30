# Evidence log

Format: `timestamp (UTC unless noted) — observation — source`. Observed facts and
hypotheses are separated explicitly. No claim of functionality without a test.

## 2026-12-01 — project start

**Observed**
- Workspace `/home/tejas` inspected. Disk: 116 GB total, 5.1 GB free (96 % used),
  7.7 GiB RAM, 8 GiB swap.
- `~/Projects/m30lte-ios` exists with uncommitted changes and untracked artifacts;
  it is treated as read-only reference.
- `~/Projects/xUI` created as a fresh git repository and published as
  `tejaskhanna989/xui-m30`.
- Stock firmware archive in Trash: `SAMFW.COM_SM-M305F_INS_M305FDDU1ASBA_fac.zip`,
  2,906,734,875 B, SHA256 `b5d4880c…13e`; contains only BL1 (2019, Android 9-era)
  Odin tar files. Installed bootloader is rev 8 (`M305FDDU8CVK1`) → BL1 package is
  reference-only.
- Prior device captures: model `SM-M305F`, codename `m30lte`, serial known
  (kept out of git), bootloader `M305FDDU8CVK1`, BOOT = `mmcblk0p12` (32 MiB).
- Preserved boot image hash `469c12d2…441e78`; later captures show
  `629843b5…8c50` and a `restored.sha256` of `5f2e2aa6…699b5` → current BOOT hash
  must be re-verified on device.
- S-Boot log from prior custom-image test contains, in order:
  `device_locked : 0`, `SEAndroid MAGIC failure (boot.img)`,
  `Verify_Signature_With_Signingtype: failed.(-18022398)`, `Set invalid sign flag`,
  `ERROR: Appended Device Tree Blob not found`, `Warranty Bit Set - Blowing
  KAP_VIOLATION_FUSE`, `Starting kernel at 0x80080000...`.
  Source: `m30lte-ios/validation/physical-boot-test/20261121-ios-v12-boot/last_kmsg-postboot.txt`.

**Hypotheses (not proven)**
- Signature failure does not necessarily prevent kernel handoff (handoff line
  present). The observed reset may be kernel/DTB/ramdisk-side. Needs a correctly
  formed Android boot image to resolve.
- Installed firmware is likely Android 11 / One UI 3.1 based on BL8 and M30's
  update history; no build.prop evidence collected yet.

## 2026-12-01 — boot image static analysis (no device access)

**Observed**
- Parsed preserved `boot.img` (`469c12d2…441e78`) with `scripts/analyze_bootimg.py`.
- Kernel: uncompressed ARM64 `Image`, `Linux version 4.4.177-gaebb69d90-dirty`,
  GCC 4.9.x, built 2021-12-05.
- Ramdisk: gzip CPIO, 879,476 → 2,057,216 B, only `init`, `fstab.exynos7904`,
  empty dirs; no `SEANDROIDENFORCE` marker. Cmdline has duplicated
  `androidboot.selinux=permissive`.
- `fstab.exynos7904`: `SYSTEM`/`VENDOR` kernel-early-mounted; `system` ext4,
  `data` f2fs, `cache` ext4, no dynamic partitions/`super`.
- Appended region (8,347,648 B) starts with Samsung `DTBD` container magic,
  not a raw FDT header.
- Report written to `evidence/BOOT_IMAGE_ANALYSIS.md` +
  `evidence/boot-image-preserved.json`.

## 2026-12-01 — vendor-first VINTF/SELinux investigation (offline)

**Observed**
- Architecture updated: original M30 vendor/kernel/DTBD/bootloader/firmware are
  retained; One UI 7 donor contributes SYSTEM/framework only (`docs/ARCHITECTURE.md`).
- Streamed `vendor.img.lz4` (155,338,349 B, SHA256 `c652f6d8…97c`) from the ASBA
  AP tar inside the Trash firmware zip; decompressed to sparse image, converted
  with `simg2img` to 496 MiB ext4 (SHA256 `56ca6e37…93dfe`). No device involved.
- Extracted `/manifest.xml` (11,402 B, SHA256 `ac8cfe52…451`, type=device, 37
  HIDL HALs), `/compatibility_matrix.xml` (2,389 B, SHA256 `4a11db4c…3be`,
  type=device, 10 HIDL framework requirements, VNDK `0.0.0`) and `/build.prop`
  (SHA256 `813e217d…37a6`).
- `build.prop`: `ro.product.first_api_level=27`, fingerprint
  `samsung/m30ltedd/m30lte:8.1.0/M1AJQ/M305FDDU1ASBA:user/release-keys`;
  legacy labels `universal7885`/`exynos7885` while kernel fstab says
  `exynos7904` — recorded, not adopted as device identity.
- `/etc/selinux/plat_sepolicy_vers.txt` = `27.0` (SHA256 `7b01c549…56a`);
  vendor has `nonplat_sepolicy.cil`, `precompiled_sepolicy`, `nonplat_*` contexts.
  No `ld.config.txt`/`linkerconfig.xml` found; `public.libraries.txt` has 39 libs.
- Fetched AOSP Android 15 framework compatibility matrix level `202404`
  (SHA256 `ce02e4a0…0eb`): 82 AIDL HALs + 1 native mapper 5.0, no HIDL entries,
  no `optional` attributes.
- `scripts/vintf_compare.py` → `evidence/VINTF_COMPARISON.md`: **0 direct matches,
  18 FORMAT-HIDL, 65 MISSING**.
- Findings documented in `docs/VENDOR_COMPATIBILITY.md` and
  `docs/SMALLEST_BOOT_EXPERIMENT.md`.

**Hypotheses (not proven)**
- Installed BL8 vendor may be newer than ASBA/API 27; gap counts could improve.
  Unverified until that firmware is acquired.
- HIDL→AIDL wrappers and a 27→35 sepolicy mapping are theoretically possible but
  large; none prototyped.

## 2026-12-01 — three-way vendor investigation (offline, range-read only)

**Observed**
- Located TreeUI+ 0.9.5 BETA M30 port on XDA (thread `4264875`, VDavid003, 2021-04-20):
  One UI 3.1 / Android 11, S20 base `G980FXXS6DUBA`, "Android 11 vendor (Full vndk)".
  ROM+VENDOR zip on Google Drive `1VcSYYrXE9XUsdSqF8V28SKtiKobd7m5K`, 2,029,499,724 B,
  supports `Accept-Ranges: bytes`.
- Remote ZIP central directory enumerated (10,523 entries) using HTTP Range
  requests (`scripts/remote_zip_extract.py`); extracted 15 text files to
  `evidence/treeui/` (manifest root + 15 fragments, build.prop, sepolicy version,
  `vendor_sepolicy.cil`, fstab, init rc, updater-script).
- TreeUI vendor facts from extracted files:
  - `ro.vendor.build.version.release=11`, `sdk=30`, `first_api_level=29`
  - fingerprint S20 `G980FXXS6DUBA` → **vendor is S20-derived, not stock M30**
  - `plat_sepolicy_vers.txt` = **30.0** (vs BL1 27.0)
  - VINTF manifest version 2.0, `target-level=3`, 39 root HALs + 15 fragments
  - VNDK: `com.android.vndk.current.apex` 114 MB in system; `vendor/lib/vndk/`,
    `vendor/lib64/vndk/` present
  - Linkerconfig: `/system/bin/linkerconfig`, `system/linkerconfig/` dir
  - 110 M30-specific files under `device/m30/vendor/` (fstab `exynos7904`,
    `init.exynos7885.rc`, audio mixer, GNSS, Wi-Fi blobs) + `device/newhwc/`
    GPU/HWC/gralloc applied by updater for `M305`
- VINTF comparisons (merged fragments):
  - vs AOSP Android 15 matrix: **2 MATCH** (`light` AIDL 2.0, `power` AIDL 5.0),
    21 FORMAT-HIDL, 60 MISSING
  - vs TreeUI's own One UI 3.1 framework matrix: 43 MATCH, 30 MISSING, 2 VERSION
- BL1 vendor: Android 8.1, API 27, sepolicy 27.0, VNDK 0.0.0, 0 AOSP 15 matches
- Installed BL8 vendor: **NOT OBTAINED** — no firmware dump, no build.prop,
  no manifest. Row left blank; no values invented.
- Three-way matrix written to `docs/THREE_WAY_VENDOR_MATRIX.md` with recommendation:
  TreeUI vendor is the best *static* foundation but must be used as a
  reference/patch set; installed BL8 vendor remains the authoritative hardware
  baseline and is not yet available.

**Hypotheses (not proven)**
- Installed BL8 vendor is likely Android 11 / One UI 3.1 generation (device was
  updated to BL8), which would place it closer to TreeUI's generation; but this
  is unverified.
- TreeUI's reported non-working features (Samsung camera, face unlock, VoLTE)
  reflect S20 vendor mismatches and would carry forward if copied blindly.

**Not done**
- No xUI build, no donor firmware download, no device connection, no flash, no boot test. No physical operation authorized or performed.


## 2026-12-06 — reproducibility and compatibility review (offline)

**Observed**
- The checked-in Android 15 matrix declares framework level 202404; no actual
  One UI 7 donor matrix set has been identified in this checkout.
- `sha256sum -c evidence/treeui/SHA256SUMS`: 3 entries verify, 12 cannot be
  opened because their paths are absent. The ignore rules match the missing
  `device/` and `vendor/` subtrees. Some reported fragments are not listed in
  the checksum file.
- The detailed comparator checks name, format and simplified versions, not
  interface/instance coverage. It is not `checkvintf`. Added warnings to both
  comparison tools and qualifications to historical reports.
- Documented remaining evidence and engineering gates in
  `docs/BRINGUP_STATUS.md`. No device connection, image build or flash.

**Hypothesis / unresolved**
- Actual donor and target-level VINTF requirements, the necessary compatibility
  work and boot feasibility remain unknown; historical counts cannot establish
  them.


## 2026-12-06 — offline port input preflight

**Observed**
- Implemented `scripts/port_preflight.py`: inventories extracted system/vendor
  build properties and VINTF files, computes hashes and checks an optional raw
  or sparse system image's declared expanded size against supplied capacity.
- Added unit tests for missing inputs, XML parse errors, sparse headers, size
  overflow and fail-closed CLI status. No real donor or installed target vendor
  was available to run through the tool. No build or device operation occurred.

**Limitations / hypothesis**
- This is a preflight, not a port image, VINTF validator, filesystem validator
  or authorization to flash. Actual donor compatibility remains unknown.


## 2026-12-06 — TreeUI hardware-base selection

**Observed**
- User identifies model as SM-M305F and selects TreeUI+ v2 BOOT, vendor and
  supporting components for the proposed port. This is not approval for
  flashing or any other physical operation.
- The existing TreeUI+ 0.9.5 installer selects `boot/m30lte.img` and overlays
  `device/m30/vendor` and `device/newhwc/vendor` onto its vendor for M305.
  The same installer includes format operations; it was only read, not run.
- The exact v2 archive and One UI 7 donor are not present in the checkout.

**Unresolved**
- Whether the user's v2 is identical to the catalogued 0.9.5 release, the
  actual BOOT/vendor hashes and layout, and Android 15 compatibility.


## 2026-12-06 — TreeUI release confirmation and GitHub validation

**Observed**
- User confirmed TreeUI+ 0.9.5 is the intended base and requested GitHub-based
  work. The archive and One UI 7 donor remain unavailable in this checkout.
- Added a read-only ZIP inventory for the selected M30 boot and vendor overlay
  layers and an Actions workflow for unit tests. The tool does not extract or
  execute the installer, generate a ROM or approve a flash. Eight local unit
  tests passed on synthetic inputs; no real archive was inspected here.

**Unresolved**
- ROM hashes and exact compatibility remain unverified until actual inputs are
  available; a green CI test only validates the tooling.

## 2026-12-06 — GitHub input acquisition attempt

**Observed**
- Selected Galaxy A55 SM-A556B firmware `A556BXXU7BYDB` (SFR archive; EUX also reported) as a candidate
  One UI 7 system donor, based on published Android 15 release information:
  https://www.gsmarena.com/samsung_galaxy_a55_android_15_one_ui_7_update_europe-news-67860.php
  It has not been checked for compatibility. It is not M30 firmware.
- Added an Actions job to download the previously catalogued TreeUI+ 0.9.5
  Google Drive archive on the GitHub runner, hash it and inventory the M30 boot
  and vendor overlay layers. Only the JSON inventory is retained; firmware
  binaries are not uploaded. A successful inventory is not a ROM or boot test.

- TreeUI GitHub acquisition/inventory job completed successfully:
  https://github.com/tejaskhanna989/xui-m30/actions/runs/47632441875
  The archive is not retained; its JSON inventory is a run artifact.
- Added a GitHub job to attempt downloading and hashing a third-party SFR
  archive listed as the selected donor; it inventories the ZIP without
  extracting or executing firmware. No independent source hash is available.
- The A55 candidate acquisition job failed at the download step before any
  hash or inventory was produced: https://github.com/tejaskhanna989/xui-m30/actions/runs/47632569645
  The detailed log endpoint could not be reached from this sandbox, so the
  failure cause is unknown. The donor was not acquired or validated.

## 2026-12-06 — official Samsung source attempt

**Observed**
- The third-party A55 download failed immediately; the run's detailed log is
  inaccessible from this sandbox, so the cause remains unknown.
- Added a second GitHub acquisition path using the pinned samloader-rs 2.2.0
  release, with its published SHA256 checked, to request only the historical
  A556BXXU7BYDB AP from Samsung's update service. It never invokes a device or
  flash command and retains only AP metadata. The run result is not yet known.
- The candidate version tuple and O2C region were taken from the published
  firmware listing https://samfw.com/firmware/SM-A556B/O2C/A556BXXU7BYDB.
- The official-source job initially failed because the selected published
  2.2.0 binary does not support `--select` (the repository's newer CLI does).
  Corrected the job to download the archive and stream-inspect its AP without
  unpacking the large AP tar to disk; retry initiated.
- Official Samsung donor acquisition and AP tar inventory completed successfully
  on GitHub: https://github.com/tejaskhanna989/xui-m30/actions/runs/47632841289.
  This is not a built image or compatibility test; only the JSON inventory is
  retained as an artifact. A separate job summarizes the two input inventories.
- GitHub input summary completed: the A55 AP contains `super.img.lz4`, and
  SHA256 hashes of both archives, TreeUI M30 boot and donor AP are now recorded
  in `evidence/INVENTORY.md`. System partitions remain unextracted; no VINTF
  compatibility check, assembly or device test has been performed.

## 2026-12-06 — donor system extraction implementation

**Observed**
- Implemented a hash-gated, streamed super-image extractor and a GitHub job
  that attempts to split and inspect system, system_ext and product read-only,
  reporting only VINTF metadata. The job does not build or flash an image.
- Local Python unit tests passed; actual GitHub extraction remains to be run.

**Unresolved**
- Image format, runner disk capacity, VINTF and policy compatibility, kernel
  suitability, partition sizing and actual bootability remain unverified.
- GitHub run https://github.com/tejaskhanna989/xui-m30/actions/runs/47636242448
  successfully downloaded and extracted the hash-verified donor super image,
  but its partition inspection step exited 70. No VINTF report was produced.
  Started a read-only diagnostic job to retrieve the failure details.
- The failure diagnostic showed `system_a` extracted successfully but no
  `system_ext_a` logical partition exists. Updated the workflow to treat that
  specific missing optional partition as inventory data, while still failing
  on other errors; it now extracts and inspects each partition sequentially.
- The corrected GitHub run succeeded in downloading, extracting and inspecting
  the donor system partitions read-only:
  https://github.com/tejaskhanna989/xui-m30/actions/runs/47636953862.
  It produced VINTF inventories, not an Android image or compatibility verdict.
- Donor VINTF summary job https://github.com/tejaskhanna989/xui-m30/actions/runs/47637508922
  reports 18 VINTF XML files in system_a, including framework matrices at
  levels 5, 6, 7, 8, 202404 and a device-specific matrix; product_a had no VINTF
  XML in the scanned paths. These are inventories, not a checkvintf result.

## 2026-12-06 — actual-input VINTF and TreeUI boot analysis

**Observed**
- Implemented hash-gated TreeUI VINTF XML inventory that applies the actual
  base, M30 and newhwc overlay precedence, without executing the installer or
  creating a vendor image. In 0.9.5 the newhwc layer includes a replacement
  vendor VINTF root manifest, so the base alone is not the effective M305 view.
- Extended donor inspection to record HAL declarations, and added GitHub jobs
  for this metadata and the TreeUI M30 boot header. Thirteen synthetic unit
  tests passed locally. These are inventories, not a compatibility verdict.
- Neither a complete vendor image nor a One UI 7 ROM was constructed; no
  device operation occurred.
- GitHub successfully inventoried the effective M305 TreeUI VINTF and boot
  (run 47641040553) and the donor's detailed system VINTF (run 47641040470).
  Added a name-and-format-only comparison job. It does not check versions,
  instances, FCM applicability, policy or runtime and cannot approve a port.
- Actual-input name comparison succeeded on GitHub:
  https://github.com/tejaskhanna989/xui-m30/actions/runs/47641718748.
  The effective root vendor manifest is supplied by `device/newhwc/vendor` and
  declares `target-level=3`. The donor inventory contains numbered framework
  matrices at levels 5, 6, 7, 8 and 202404 plus a device matrix. This is an
  evidence-backed version gap, not proof that any particular entry is mandatory
  or that the combination is incompatible; checkvintf is still needed.
- The existing boot inspector did not find a Linux version string in its
  scanned prefix of the TreeUI kernel. Do not infer a kernel version from that
  result. Fifteen unit tests passed locally; no build or flash was performed.

## 2026-12-06 — M30 vendor/boot staging implementation

**Observed**
- Added an offline staging tool that copies the TreeUI base vendor and the M30
  and newhwc overlays in installer order and selects the M30 boot image. It
  rejects unsafe ZIP paths, verifies the archive hash and never runs edify.
- This is deliberately **non-flashable**: it does not apply installer symlinks,
  ownership, file capabilities or SELinux labels and contains no One UI 7
  system. It cannot be used as a ROM. Only its report is retained on GitHub.
- 18 local unit tests passed. Actual staging on GitHub is pending; no phone
  was connected or modified.
- GitHub staging run https://github.com/tejaskhanna989/xui-m30/actions/runs/47643007342
  produced 1,165 vendor files, including 125 overlay replacements, and verified
  the TreeUI M30 BOOT hash. Only a report was retained, not the staged files.
- Extended the staging tool to apply the installer's simple vendor symlink
  declarations after copying files, rejecting symlink-parent traversal. It
  still does not reconstruct ownership, capabilities, SELinux labels or a
  complete Android system. It remains strictly non-flashable.
- Updated staging run succeeded:
  https://github.com/tejaskhanna989/xui-m30/actions/runs/47643121622.
  It copied 1,165 vendor files, applied 125 overlay replacements and 186
  installer vendor symlinks, and verified BOOT. The runner retained only a
  report. Nineteen local tests passed. It is still not an image or ROM.

## 2026-12-06 — donor/TreeUI integration ABI triage

**Observed**
- Implemented static, filename-only 32/64-bit ELF dependency triage using the
  actual staged TreeUI vendor and mounted donor system/product. The scanner
  skips symlinks and packed APEX files and does not evaluate linker namespaces,
  symbol versions or actual runtime behavior. Its missing-name output is a
  list of investigation leads, not a proven compatibility or shim count.
- Added a GitHub workflow to acquire both selected inputs, stage the M30 files
  and run the scan on the same runner. Unit tests pass; run results pending.
- No flashable ROM, device connection or boot test was produced.
- Integration scan completed successfully on GitHub:
  https://github.com/tejaskhanna989/xui-m30/actions/runs/47643499382.
  It inspected 311 32-bit and 347 64-bit regular vendor ELF files with no
  readelf errors. 152 needed library/class names were absent from its limited
  regular-file index. This is **not** 152 proven failures: APEX contents,
  symlinks, namespaces and symbol resolution were not evaluated.
- Added a follow-up reference scan to distinguish names found in TreeUI's old
  regular system libraries from names absent in the donor/vendor scan. This is
  not a proposal to copy Android 11 libraries into Android 15; packed APEX,
  linker namespaces and symbols still require separate validation.
- TreeUI reference scan succeeded:
  https://github.com/tejaskhanna989/xui-m30/actions/runs/47644074487.
  Of 152 filename-level investigation leads, 113 have matching names and ELF
  class in TreeUI's old regular system library files. This does not establish
  that any can be transplanted safely or that the donor lacks APEX providers.
- Added a follow-up GitHub job to inspect runtime/VNDK APEX payloads read-only
  and include their regular ELF names in the same static triage. This addresses
  a major limitation of the first scan but still cannot test Android linker
  namespaces, symbols, SELinux or boot. Run pending.
- The donor regular-file index contained 1,132 distinct 64-bit library names
  and no regular 32-bit library names (system_a; product_a had none in this
  scan). Symlinks and packed APEX were excluded; this is not proof of absence
  at runtime: https://github.com/tejaskhanna989/xui-m30/actions/runs/47644149063.
- Runtime APEX inspection succeeded on GitHub:
  https://github.com/tejaskhanna989/xui-m30/actions/runs/47644185640. One
  `com.android.runtime.apex` was inspected (7 regular ELF provider names).
  The overall limited filename triage still reported 152 absent names. This is
  not a verified linker failure count; other APEX, symlinks, namespaces and
  symbol/ABI compatibility remain unresolved.

## 2026-12-06 — alternative 32-bit-capable donor investigation

**Observed**
- Selected S22 SM-S901B `S901BXXSIFYI3`, BTB, Android 15 as a **candidate**
  alternative system donor; firmware identifiers cited by
  https://samfw.com/firmware/SM-S901B/BTB/S901BXXSIFYI3 and
  https://samfirm.shop/fr/build/S901BXXSIFYI3. Neither S22 boot nor vendor is
  suitable for direct flashing on M30.
- Added a GitHub job to fetch this exact Samsung FUS version, calculate its
  archive hash, inspect system/product and runtime APEX libraries, and compare
  them with the TreeUI M305 vendor. The hash is derived from the downloaded
  archive and is not independent authenticity verification. Actual results
  pending. Unit tests pass; no image or device operation performed.
- S22 archive was downloaded and its super image extracted on GitHub; archive
  SHA256 `901f44e3a4ebcf30de30ac613228cb70bae66bea9154e0dba7ad18d627e12f41`
  (computed from the download, not independently authenticated). The system
  inspection failed; collecting diagnostic details before retrying.
- The S22 inspection failed because the assumed `system_a` logical partition
  was absent. The workflow now tries both suffixed and unsuffixed names and
  still fails closed on any other extraction error; retrying on GitHub.
- S22 alternate-donor scan succeeded:
  https://github.com/tejaskhanna989/xui-m30/actions/runs/47651920568.
  System inventory contains 735 32-bit and 1,169 64-bit regular library names;
  runtime APEX supplied 13 regular ELF names. The filename-only TreeUI vendor
  scan reported 57 absent names vs 152 for A55. This is not a linker or ABI
  compatibility verdict, does not assess APEX activation, namespaces or symbols,
  and excludes other APEX and symlinks. S22 is a more promising candidate for
  investigation, not a proven hardware-compatible donor.
- S22 VINTF name comparison completed:
  https://github.com/tejaskhanna989/xui-m30/actions/runs/47652530612. Its
  donor has framework matrices at levels 5, 6, 7, 8, 202404 and a device matrix;
  the TreeUI vendor target remains level 3. As before, this is not checkvintf.
- S22 image format summary:
  https://github.com/tejaskhanna989/xui-m30/actions/runs/47652608936.
  The donor's system and product logical partitions are F2FS; its super image
  is Android sparse. M30 reference fstab uses ext4 for system. No filesystem
  conversion or capacity validation has been performed.

## 2026-12-06 — S22 ext4 prototype and metadata audit

**Observed**
- Implemented read-only filesystem tree comparison for contents, mode,
  ownership, timestamps, xattrs, hardlinks, symlinks and special files.
  It does not claim kernel, SELinux or boot compatibility. Unit tests pass.
- Added a GitHub experiment that downloads the hash-identified S22 donor,
  extracts its F2FS system and constructs an ext4 prototype on a temporary
  runner, then mounts both read-only for comparison. The image is **not** a
  flashable ROM, is never uploaded, and uses an estimated size rather than a
  measured M30 partition capacity. No device access. Run pending.
- GitHub run https://github.com/tejaskhanna989/xui-m30/actions/runs/47653246112
  created the temporary ext4 prototype and ran the tree audit. It reported one
  changed entry, zero missing/extra entries, and correctly failed its final
  gate; the image was discarded. The source used 6,503,200,256 allocated bytes
  and the prototype used a 10,818,420,736-byte estimated size. Neither is a
  measurement of the M30's available partition. Investigating the difference.
- Audit diagnostics (run 47654176587): 7,422 paths on each tree, zero missing,
  extra or unreadable entries, identical hardlink grouping, and exactly one
  differing field: the root directory's mtime. Updated the prototype workflow
  to restore root mtime (including nanoseconds) via debugfs before rechecking.
  Retry pending; even a passing tree audit is not a flashability verdict.
- S22 ext4 retry succeeded:
  https://github.com/tejaskhanna989/xui-m30/actions/runs/47654222974.
  The audit reported 7,422 entries, no missing, extra or changed entries, no
  read errors and identical hardlink grouping. Comparison only covers metadata
  and xattrs visible to the runner; it does not establish actual device SELinux
  labels, M30 kernel compatibility, partition fit or bootability. The estimated
  10.8 GB prototype was discarded and never uploaded.
- Implemented a read-only TreeUI vendor metadata plan parser for literal
  installer rules. It applies no ownership, capabilities or labels and does not
  model edify control flow; a GitHub staging run will report coverage.
- TreeUI metadata planning run succeeded:
  https://github.com/tejaskhanna989/xui-m30/actions/runs/47655089447.
  The static plan parsed 1,260 vendor rules and 1,224 staged paths, with 51
  rules matching no staged path and 5 paths uncovered. It does not execute
  edify or model its conditionals and has not applied metadata; investigating.
- Metadata investigation showed uncovered directories under `odm`; examples
  of unmatched rules refer to absent directories such as `saiv` and `tee`.
  The previous staging tool omitted explicit empty ZIP directories. Updated it
  to preserve archive directory entries, including empty directories, before
  applying symlinks. The resulting coverage and ownership/label semantics are
  still unverified. No device operation occurred.
- Retest after preserving explicit empty ZIP directories succeeded:
  https://github.com/tejaskhanna989/xui-m30/actions/runs/47655207900. The
  parsed plan still has 51 unmatched rules and five uncovered ODM directories;
  simply preserving archive directories did not resolve those gaps. They must
  not be silently assigned fabricated labels or permissions.
- [Metadata gap detail](https://github.com/tejaskhanna989/xui-m30/actions/runs/47655280526): unmatched paths include NFC service/firmware, SAIV, TEE, sensors and camera-related files. The installer includes A7-only NXP NFC overlays, so at least the NFC mismatch is a possible cross-device artifact; the static planner does not establish why each rule is unmatched or whether ignoring it is safe. All five uncovered paths are ODM directories. This is not a complete SELinux or metadata validation.
- S22 donor layout/size inventory added, with read-only mountpoint inspection
  that does not follow intermediate symlinks. [GitHub run](https://github.com/tejaskhanna989/xui-m30/actions/runs/47655873202)
  succeeded: system logical image 6,654,492,672 bytes and allocated filesystem
  bytes 6,503,200,256; product logical image 1,495,891,968 bytes and allocated
  filesystem bytes 1,454,643,200. These are donor filesystem figures, not M30
  capacities or a combined ext4 sizing estimate. Full runtime layout and mount
  integration remain unresolved. Offline test suite and GitHub validation pass
  with 31 tests; no flashable image or device operation.
- [Donor layout summary](https://github.com/tejaskhanna989/xui-m30/actions/runs/47656796787)
  shows the system image has a root `product` directory and
  `system/product -> /product`; root `system_ext -> /system/system_ext`,
  where the target is a directory. This is structural evidence, not proof of
  correct M30 mount behavior. A temporary non-flashable system-plus-product
  filesystem experiment was added; it overlays donor product read-only at the
  empty donor mountpoint before copying and auditing the combined tree. Its
  result is pending; no device partition size or compatibility is inferred.
- [Combined system/product experiment](https://github.com/tejaskhanna989/xui-m30/actions/runs/47656860630)
  succeeded: overlaying the read-only S22 product filesystem at the empty donor
  root `/product` mountpoint yielded 7,957,839,360 source allocated bytes; a
  12,757,938,176-byte temporary ext4 prototype compared equivalent on the fields
  examined (zero changed/missing/extra paths). Only the report was retained.
  This intentionally generous size is not a minimum, nor evidence that it fits
  M30. It is not integrated with TreeUI vendor/boot, has no validated M30 boot
  mount scheme or SELinux policy, and is not a flashable ROM.
- [Stock firmware PIT inspection](https://github.com/tejaskhanna989/xui-m30/actions/runs/47658268794)
  downloaded the official M305F INS CVK1 package (SHA256
  `360983431fc165ac7ead88f3b6e9675413aa736b7b5c14745140070bf47d5889`,
  computed locally on runner, not independently authenticated) and inspected
  its `M30LTE_SWA_OPEN.pit` (SHA256
  `439352e039efd3e9255eb45e2acaf6dfcd072f9655cd26af229789eab4598cc1`).
  SYSTEM raw block count 7,798,784; BOOT raw block count 65,536. If these are
  512-byte sectors, SYSTEM would be 3,992,977,408 bytes and BOOT 33,554,432
  bytes, the latter matching the historical boot capacity. This is a plausible
  reference interpretation, not proof of the actual device SYSTEM size or
  geometry. Even under that assumption the unmodified donor allocated system
  files alone exceed it. No PIT was flashed and repartitioning is not proposed.
- [Firmware catalog](https://samfw.com/firmware/SM-M305F/INS/M305FDDU8CVK1)
  describes the previously observed stock build as Android 10. Corrected the
  earlier speculative Android 11 claim; current installed ROM remains unknown.
- Began investigating a different One UI 7 donor, Galaxy A16 5G SM-A166B
  EUX A166BXXU3BYEC, which is described as Android 15 / One UI 7 in the
  [firmware listing](https://samfw.com/firmware/SM-A166B/EUX/A166BXXU3BYEC).
  Added GitHub workflow to compare read-only system/product sizes, layout,
  VINTF inventory and limited vendor ELF names. This donor is an unproven
  candidate: no assumption of smaller size, compatibility or bootability.
  Its firmware, boot, vendor and modem must not be flashed to M30. Run pending.
- [Alternative A16 donor inspection](https://github.com/tejaskhanna989/xui-m30/actions/runs/47667674688)
  succeeded. System allocated bytes 5,775,163,392, product 2,017,759,232;
  logical image sizes 5,850,439,680 and 2,049,069,056 respectively. 685
  32-bit and 1,048 64-bit regular ELF library names indexed; 59 vendor-needed
  name/class pairs absent from the limited index (not a linker verdict).
  Firmware ZIP SHA256 `8e1daa4ec5064edec3a74e63bcb87ae22e636832d1dfb5def4c9d7dacb19b4fb`
  was computed from this download, not independently authenticated. Even its
  system allocated size exceeds the plausible stock PIT interpretation; no
  target capacity is measured. Investigating large directories without deleting
  donor files or claiming an arbitrary removal would preserve functionality.
- [A16 size breakdown](https://github.com/tejaskhanna989/xui-m30/actions/runs/47668269403):
  `/system/priv-app` 2,714,308,608 allocated bytes and `/system/app`
  1,201,594,368; product `/app` 1,069,752,320 and `/priv-app` 895,709,184.
  Directory counts alone do not establish safe removal or fit. A second
  [download and scan](https://github.com/tejaskhanna989/xui-m30/actions/runs/47668269446)
  matched the pinned observed archive hash and prior counts. No independently
  authenticated digest or target device measurements are available.
- Started an actual (disposable and explicitly non-flashable) component build
  experiment using the A16 One UI 7 system and product together with staged
  TreeUI M30 vendor and boot. The workflow constructs ext4 system/product and
  vendor images, compares them read-only against their inputs, and records
  component hashes. Vendor staging does not apply Android metadata or SELinux;
  component images are deliberately discarded, not a working installation.
  Run pending.
- [First A16/TreeUI component build](https://github.com/tejaskhanna989/xui-m30/actions/runs/47673352969)
  produced a temporary 12,538,044,416-byte combined system/product image whose
  examined tree fields matched. The 749,064,192-byte staged vendor image failed
  the exact tree audit (1,225 changed paths):
  [diagnostic](https://github.com/tejaskhanna989/xui-m30/actions/runs/47673980350)
  shows extraction-time nanosecond mtimes and synthetic root ownership differences.
  No missing/extra paths or read errors. Modified the disposable build experiment
  to normalize arbitrary extraction timestamps and root ownership before copying;
  these synthetic values are explicitly not correct Android metadata. Retest
  pending. No images retained, no device touched.
- [A16/TreeUI component build retry](https://github.com/tejaskhanna989/xui-m30/actions/runs/47674020556)
  succeeded as a filesystem experiment: A16 combined system/product ext4
  prototype 12,538,044,416 bytes and normalized staged TreeUI vendor ext4
  prototype 749,064,192 bytes matched their respective source trees for fields
  examined; TreeUI boot was 20,584,468 bytes. Only reports/hashes were retained.
  The vendor staging still lacks installer ownership, modes, capabilities and
  labels. No Android integration, size fit, kernel, VINTF, linker, policy, boot
  or hardware correctness was established. These disposable components are not
  a flashable port. Generous prototype sizes are not minimal filesystem sizes.
- Implemented a partial, disposable vendor metadata application experiment.
  [GitHub staging run](https://github.com/tejaskhanna989/xui-m30/actions/runs/47675101151)
  applied and checked planned UID/GID/mode on 1,033 regular files/directories;
  skipped 186 symlinks, left five paths without POSIX attributes and did not
  apply capabilities or SELinux labels on 1,219 planned paths. The underlying
  plan does not model installer control flow, so these values are not proven
  correct for the M30. Added it to the disposable A16 component build; retest
  pending. This is not flashable, and no device was accessed.
- [A16/TreeUI build with partial metadata](https://github.com/tejaskhanna989/xui-m30/actions/runs/47675185040)
  completed and both temporary filesystem tree audits passed. The vendor image
  now reflects experimentally planned UID/GID/modes for applicable regular
  files and directories, but 186 symlinks, capabilities, labels, five uncovered
  directories, edify control flow and runtime compatibility remain unresolved.
  Outputs remain deliberately non-flashable and were discarded. A passing tree
  audit verifies copy fidelity to the experimental source, not correctness.
- Implemented offline, disposable ext4 xattr experimentation based on the
  unverified TreeUI static metadata plan. The tool writes and reads back
  planned SELinux labels and nonzero capability masks for regular files and
  directories; symlinks and uncovered paths remain unresolved. This does not
  model installer control flow, validate policy, or authorize flashing. Local
  synthetic ext4 tests pass; GitHub test on the real TreeUI staging is pending.
- Real TreeUI xattr experiment could not start: the Google Drive host reported
  a download-view quota restriction in [run](https://github.com/tejaskhanna989/xui-m30/actions/runs/47757061259).
  This is not an xattr validation failure. As a fallback, added a GitHub workflow
  to recreate empty placeholder paths from the existing metadata-plan artifact
  and test xattr encoding/readback on a synthetic ext4 image; no TreeUI firmware
  file content or flashable image is produced. Result pending.
- [Synthetic xattr test](https://github.com/tejaskhanna989/xui-m30/actions/runs/47757137683)
  used real TreeUI plan paths but empty placeholder files: 1,033 SELinux labels
  were written and read back, 1,033 zero capability entries skipped, 186
  symlinks skipped, five uncovered paths and 51 unmatched rules. This tests
  ext4 encoding/readback, not actual vendor file content or label correctness.
  Added the xattr step to the disposable A16/TreeUI build; a real build cannot
  currently complete while the TreeUI download is quota-blocked. No flashable
  artifact or device operation.
- [Updated component build](https://github.com/tejaskhanna989/xui-m30/actions/runs/47757202078)
  failed during TreeUI staging, before executing the new xattr step. The log is
  not accessible from this sandbox, so the immediate failure cause was not
  independently observed in that run; a separate download diagnostic reported
  Drive quota exhaustion. Thus the actual combined build with labels remains
  untested. No device touched and no flashable ROM produced.
- Added read-only APK manifest and directory space inventory for the A16 donor,
  independent of the currently quota-blocked TreeUI archive. This identifies
  sizing and declared `uses-library` leads without inventing a removal allowlist
  or modifying firmware. Tests pass locally; GitHub run pending.
- [A16 APK inventory](https://github.com/tejaskhanna989/xui-m30/actions/runs/47757891368)
  completed: 306 system app directories (72 APK badging errors) and 35 product
  app directories (one badging error). This is incomplete dependency data, not
  a list of safe removals. Added a separate disposable overlayfs-based size
  experiment omitting seven large app directories, then building and comparing
  a temporary ext4 copy. Original donor images are read-only; app functionality,
  dependencies, M30 capacity and bootability are explicitly unverified. Run
  pending; experiment is not an installable ROM.
- [First trimming experiment](https://github.com/tejaskhanna989/xui-m30/actions/runs/47758566182)
  removed seven selected app directories only in read-only-backed overlays:
  allocated bytes fell from 7,792,918,528 to 6,664,269,824 (saved 1,128,648,704).
  This still exceeds the plausible stock SYSTEM reference and does not establish
  that the removals are safe. The copy audit failed on five metadata fields;
  [diagnostic](https://github.com/tejaskhanna989/xui-m30/actions/runs/47759165899)
  showed root uid/gid and four overlay-modified directory timestamps, with no
  missing/extra paths or read errors. Adjusted the disposable filesystem
  experiment to restore these examined fields before re-auditing; result pending.
- [Trim experiment retry](https://github.com/tejaskhanna989/xui-m30/actions/runs/47759219409)
  passed the full tree-copy audit after restoring overlay-induced metadata
  differences. Seven selected app directories were omitted only in throwaway
  overlay views; allocated source fell to 6,664,269,824 bytes. No Android
  dependency analysis proves these omissions safe, and the resulting temporary
  image was discarded. Even source allocation still exceeds the approximate
  3,992,977,408-byte stock PIT interpretation; this does not solve M30 fit,
  correct policy or boot. No device access or flashable ROM.
- Began a new disposable One UI 7 filesystem build using the smaller-package
  Galaxy A05s SM-A057F XXV A057FXXU9DYE5 donor described in
  [firmware listing](https://samfw.com/firmware/SM-A057F/XXV/A057FXXU9DYE5).
  Archive download size does not establish installed size or compatibility.
  The workflow attempts read-only combined system/product conversion and tree
  audit; it does not use A05s boot/vendor/modem, does not produce a flashable
  artifact, and cannot stage TreeUI while its source remains quota-blocked.
  GitHub run pending.
- [A05s system/product prototype](https://github.com/tejaskhanna989/xui-m30/actions/runs/47764481517)
  succeeded as a read-only filesystem-copy experiment, with 5,956,665,344
  combined allocated source bytes and a temporary 10,089,705,472-byte ext4
  image (generous estimate, discarded). Logical image sizes: system
  4,466,130,944, product 1,572,642,816 bytes. Archive SHA256
  `85e2f56752ab0a8643a6484fb18819b6191dd578e9d97c81391beec91f8f9f2d` is
  locally computed, not independently authenticated; pinned for repeatability.
  This Qualcomm donor is a candidate, not proven compatible with Exynos M30,
  and no A05s firmware, boot or vendor may be flashed to M30. Added a follow-up
  app and ELF-name inventory against the saved prior vendor-dependency leads;
  no total linker verdict is possible from those leads. Result pending.
- [A05s inventory](https://github.com/tejaskhanna989/xui-m30/actions/runs/47765190294)
  indexed 707 regular 32-bit and 1,122 regular 64-bit system library names.
  Of the 152 names missing in the old limited A55 scan, 92 name/class pairs
  appear in this A05s limited system/product/runtime-APEX index. This is only a
  subset comparison, not a total dependency count or linker test. App scanning
  encountered 64 system and one product APK badging errors. Added a disposable
  A05s trimming experiment using five existing, selected app directories;
  removal safety, policy, target capacity and bootability remain unproven.
- [A05s trimming prototype](https://github.com/tejaskhanna989/xui-m30/actions/runs/47765740363)
  omitted five selected app directories only in disposable overlays and passed
  the tree-copy audit. Allocated source changed from 5,956,665,344 to
  5,391,941,632 bytes (saved 564,723,712), still above the hypothetical
  3,992,977,408-byte stock SYSTEM size. Removal safety and compatibility were
  not established. Image discarded; no flashable ROM or device operation.
- User reports the M30 has not been resized yet and that backup and recovery
  are verified (user report, not independently checked). No repartitioning is
  authorized or performed. Added a fixed **7 GiB disposable** A05s combined
  system/product ext4 build test with no app removals, to measure filesystem
  usage and run a tree comparison. This is a laboratory size, not a recommended
  partition layout or evidence of current device capacity. Run pending.
- [Fixed-size A05s build](https://github.com/tejaskhanna989/xui-m30/actions/runs/47777156169)
  fit the untrimmed system/product tree into a temporary 7 GiB
  (7,516,192,768-byte) ext4 image and passed the tree audit. `df` reported
  5,939,171,328 bytes used and 1,358,684,160 available within a filesystem
  reporting 7,314,632,704 total bytes. This is a laboratory observation, not a
  recommendation to resize or a tested M30 layout; actual capacity, kernel,
  product mount behavior and Android compatibility remain unknown. Image
  discarded. Added an A05s-to-TreeUI VINTF name inventory; result pending.
- [A05s/TreeUI VINTF name inventory](https://github.com/tejaskhanna989/xui-m30/actions/runs/47777854880)
  completed: A05s framework matrices include levels 5, 6, 7, 8, 202404 and a
  matrix without a level; TreeUI root vendor target is level 3. This is a
  name/format inventory only; it is not `checkvintf` and does not determine
  compatibility or mandatory shim count.
