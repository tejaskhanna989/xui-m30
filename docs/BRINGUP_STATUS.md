# One UI 7 on Galaxy M30: bring-up status

## Selected hardware base (2026-12-06)

The user identifies their model as **SM-M305F** and requests the BOOT,
vendor and other supporting components from **TreeUI+ 0.9.5 BETA** as the
port's hardware base. This overrides the earlier preference for stock vendor;
it does not authorize a device operation. Re-identify the device before any
physical action, and do not copy bootloader, modem, EFS or other sensitive
firmware merely because they are included in an archive.

The user confirmed they mean **TreeUI+ 0.9.5 BETA**. The checkout contains its inventory and installer script, but not the full archive. In that *0.9.5* installer the M305 path
uses `boot/m30lte.img`, the base `vendor/`, plus `device/m30/vendor/` and
`device/newhwc/vendor/` overlays. The actual archive has not yet been acquired or hashed in this environment. The installer also formats partitions, so it must not be
executed as part of offline analysis.

Obtain the selected ROM archive and a One UI 7 donor, then
hash and inspect the ROM, derive its M305-specific installation layout and
compare its boot/vendor requirements with the donor. The boot and vendor must
not be assumed Android 15-compatible just because they work with TreeUI.


**No port, flashable image, or successful boot exists in this checkout.** No
physical operation was performed during this review. The preserved boot image
is not proven to be the image currently on the phone. Do not flash an image
based on these reports.

## Evidence limitations discovered in this checkout

* The available Android 15 matrix is **level 202404**, not an extracted One UI
  7 donor's complete framework matrix set. Its applicability depends on the
  device target FCM level and the framework's actual assembled matrices; one
  must not treat every entry as mandatory for this older device.
* `scripts/vintf_detailed.py` classifies by HAL name, format and a simplified
  version check; it does not verify interface/instance coverage. Neither local
  comparison script is a replacement for Android's `checkvintf`. Historical
  MATCH counts do not prove a working service; MISSING counts do not prove a
  specific number of shims is needed. Stubbed security services are not an
  acceptable substitute for working, secure implementations.
* `sha256sum -c evidence/treeui/SHA256SUMS` in this checkout verifies 3 of 15
  listed files; 12 are absent. Paths containing `vendor/` and `device/` are
  ignored by `.gitignore`. Several additional manifest fragments cited in the
  detailed report are not in that checksum list either. The historical TreeUI
  comparisons cannot currently be independently reproduced here. Do not add
  proprietary files to git merely to repair this.
* Installed BL8 vendor and its manifest, One UI 7 donor metadata and matrix
  set, exact partition capacities, boot verification state and working bridge
  code remain unverified or unavailable. The BL1 vendor is not an installed
  BL8 dump. The TreeUI vendor is not a stock M30 dump.

## Next engineering gates

1. Identify a legally available, exact One UI 7 donor build and obtain its
   metadata and applicable system/product/system_ext matrices and manifests;
   record source and hashes outside git for binary artifacts.
2. With separate user approval for a read-only session and a fresh identity and
   mode check, establish installed firmware, partition capacities and obtain
   the target's vendor VINTF and policy metadata. Protect private device data.
3. Recover and hash-check all inputs for historical comparisons or rerun them
   with the newly identified inputs. Use the appropriate Android `checkvintf`
   against the full assembled inputs and applicable target level; validate
   sepolicy with the actual donor and vendor policy, not API-number guesses.
4. Investigate real compatibility failures individually: init/boot, linker,
   graphics, radio and other necessary services. Avoid assuming that one HAL
   equals one shim or that a stub can safely replace a security HAL.
5. Only after a reproducible offline assembly and capacity/compatibility
   checks, design a device test subject to the separate backup, identity,
   readback and per-operation authorization gates in [SAFETY.md](SAFETY.md).

None of these gates establishes that a port is feasible; device-specific kernel,
proprietary interfaces and boot-chain compatibility remain substantial risks.

## Offline input preflight

`scripts/port_preflight.py` inventories an **extracted** donor system tree and
M30 vendor tree. It reads selected build properties, hashes VINTF XML, records
matrix/manifest levels, and optionally compares the expanded size declared by
an offline raw or Android sparse system image against a separately measured
partition capacity. Example (replace paths with your own local files):

```sh
python3 scripts/port_preflight.py --system /path/to/extracted-system \
  --vendor /path/to/extracted-vendor --system-image /path/to/system.img \
  --system-capacity 123456789
```

The capacity above is an example, **not a device measurement**. Inputs and
output can contain fingerprints or other sensitive metadata: keep them outside
git. System, system_ext, product and vendor VINTF inputs may be split across
multiple partitions; this inventory does not assemble them or check VINTF
compatibility. The sparse check reads only the header, not its chunk stream;
a fit result does not establish a valid filesystem. Property values are
claims in the supplied files, not provenance verification. The tool always
returns status 1 for a completed report because it cannot approve a build or
flash; malformed inputs return 2. It never writes to a device or modifies an
image. Run tests with `python3 -m unittest discover -s tests -v`.

## GitHub validation

The `Offline port tooling validation` GitHub Actions workflow runs unit tests
and compiles the Python tools on pushes and pull requests. It does **not**
fetch ROMs or build images. `scripts/treeui_archive.py /path/to/rom.zip`
inspects a locally supplied archive, hashes its M30 boot, and summarizes the
three selected vendor layers in installer order without extracting or executing
it. A completed inventory exits 1 because it cannot approve a build or flash.
The archive itself and a One UI 7 donor are not present in the repository.

### Candidate donor and TreeUI acquisition

Candidate system donor: Galaxy A55 SM-A556B SFR `A556BXXU7BYDB`, reported as
One UI 7 / Android 15 ([release report](https://www.gsmarena.com/samsung_galaxy_a55_android_15_one_ui_7_update_europe-news-67860.php)).
A third-party [archive listing](https://addrom.com/collection-combination-stock-rom-for-samsung-galaxy-a55-5g-sm-a556/) claims to host this build; the donor workflow attempts acquisition and reports actual success or failure. It has not been validated and must never be flashed as A55 firmware
on this M30. `.github/workflows/treeui-inspect.yml` attempts the previously
catalogued TreeUI+ 0.9.5 download on GitHub and stores only the JSON report.
The TreeUI inventory run succeeded; the [donor download run](https://github.com/tejaskhanna989/xui-m30/actions/runs/47632569645) failed at download, with no donor inventory.

### Actual donor / TreeUI comparison

The [GitHub name-inventory comparison](https://github.com/tejaskhanna989/xui-m30/actions/runs/47641718748)
uses the selected donor and the TreeUI 0.9.5 M305 overlay order. The effective
TreeUI root vendor manifest comes from `device/newhwc/vendor` and declares FCM
target level 3. The donor supplies numbered framework matrices at levels 5, 6,
7, 8 and 202404, plus a device matrix. How Android assembles and validates these
matrices for this target is still untested; counts from the comparison are
**not** required-shim counts or a compatibility result. A complete `checkvintf`
run with the assembled files and actual properties remains necessary.

### 32-bit vendor concern

The [integration scan](https://github.com/tejaskhanna989/xui-m30/actions/runs/47643499382)
found 311 regular 32-bit and 347 regular 64-bit TreeUI vendor ELFs. Its A55
system regular-library index found only 64-bit names, but that index omits
symlinks and packed APEX. A [follow-up](https://github.com/tejaskhanna989/xui-m30/actions/runs/47644185640)
inspected the donor runtime APEX; it is still not a linker test. These findings
make 32-bit userspace availability a high-priority investigation, not proof that
copying older TreeUI libraries is safe or sufficient.

### Alternative S22 donor (current investigation)

Galaxy S22 SM-S901B `S901BXXSIFYI3` is a more promising system donor than
A55 for the TreeUI vendor's 32-bit dependencies. The [GitHub scan](https://github.com/tejaskhanna989/xui-m30/actions/runs/47651920568)
found 735 distinct 32-bit and 1,169 64-bit regular ELF library names in S22
system and 57 vendor-needed name/class pairs not found in its limited index,
compared with 152 in the equivalent A55 scan. Neither number is a compatibility
verdict: symlinks, all APEX packages, symbols and namespaces need investigation.

The S22 package's `system` and `product` logical images are F2FS, while the
M30 reference fstab uses ext4 for system. They cannot simply be flashed as-is.
The actual M30 partition capacity and S22-to-M30 layout have not been measured,
and a metadata-preserving repack, policy/linker integration, VINTF verification
and device boot validation remain required. S22 firmware, boot, vendor, modem
or bootloader must **never** be flashed directly on M30.

### Metadata and image status

The S22 system was repacked into a **temporary, discarded** ext4 prototype;
[the read-only comparison](https://github.com/tejaskhanna989/xui-m30/actions/runs/47654222974)
matched the 7,422 source paths for the fields examined. This does not establish
that the approximately 10.8 GB prototype fits M30 storage, that its filesystem
features are supported by the TreeUI kernel, or that Android can boot. S22
product is a separate F2FS logical image and its M30 placement and mount strategy
are unresolved; conversion of system alone is not an integrated ROM.

The TreeUI vendor metadata plan remains incomplete: [51 literal rules match no
staged path and five ODM directories have no planned attributes](https://github.com/tejaskhanna989/xui-m30/actions/runs/47655280526).
The installer supports multiple devices and includes A7-specific NXP NFC files;
this may explain some unmatched rules, but the planner does not execute its
control flow. It does not apply metadata or validate labels and cannot authorize
an image build for installation.

A [follow-up combined system/product experiment](https://github.com/tejaskhanna989/xui-m30/actions/runs/47656860630)
mounted the S22 product image read-only over the donor system's empty root
`product` directory before creating a temporary ext4 image. The read-only tree
comparison passed for the examined fields; the 12,757,938,176-byte prototype was
discarded. The generous prototype size is not the minimum size and M30 capacity
is still unknown. This is a filesystem layout experiment, **not** a bootable or
flashable integration with TreeUI vendor, kernel, mount configuration or policy.

### Stock partition reference

The [stock M305F CVK1 package inspection](https://github.com/tejaskhanna989/xui-m30/actions/runs/47658268794)
found a PIT SYSTEM block count of 7,798,784. If each block is 512 bytes, this
suggests 3,992,977,408 bytes; the same assumption yields 33,554,432 bytes for
BOOT, matching a historical measurement. **This is not a measurement of the
current phone**, and PIT units/layout are not independently validated. Under
that assumption, the S22 system's 6,503,200,256 allocated bytes already exceed
stock SYSTEM before product or ext4 overhead. There is no established safe
placement for the donor, and the project does not propose repartitioning.

### Alternative donor investigation: Galaxy A16 5G

The [A16 One UI 7 inventory](https://github.com/tejaskhanna989/xui-m30/actions/runs/47667674688)
measured 5,775,163,392 allocated bytes for system and 2,017,759,232 for product.
System is smaller than S22's 6,503,200,256 bytes but still larger than the
approximately 3,992,977,408-byte SYSTEM suggested by the unverified PIT unit
interpretation. Product also needs placement. The limited filename scan found
59 vendor dependency leads, compared to 57 for S22; neither is a linker test.
The [directory summary](https://github.com/tejaskhanna989/xui-m30/actions/runs/47668269403)
shows substantial space under system app and priv-app directories. It does not
establish which apps can safely be removed: framework and package dependencies
need validation before making a debloat plan. The A16 donor is not a completed
port and no A16 firmware, boot, vendor, or modem should be flashed on the M30.

### A16/TreeUI component build experiment

The [GitHub build](https://github.com/tejaskhanna989/xui-m30/actions/runs/47674020556)
actually converted the A16 system/product into one temporary ext4 filesystem,
constructed an ext4 filesystem from the staged TreeUI M30 vendor and paired
those with the TreeUI M30 boot image for a manifest. Both filesystem tree audits
passed on their respective inputs. The vendor staging uses normalized synthetic
metadata and **does not contain the required installer ownership, modes,
capabilities or SELinux labels**; this comparison cannot validate those values.
The images were discarded, and neither these components nor the manifest form a
bootable or flashable ROM. Capacity, mount integration and Android compatibility
remain unresolved.

The [later prototype run](https://github.com/tejaskhanna989/xui-m30/actions/runs/47675185040)
incorporated a partial TreeUI metadata experiment before building vendor:
planned UID, GID and mode were applied to 1,033 regular files/directories and
copied into the temporary filesystem. Symlinks, capabilities and SELinux labels
remain unapplied, five paths are uncovered, and installer conditionals are not
modeled. Its passing copy audit does not prove the plan or a device boot. The
result remains **not flashable** and was discarded.

### Experimental vendor labels

An [ext4 xattr test](https://github.com/tejaskhanna989/xui-m30/actions/runs/47757137683)
used the real metadata plan with **empty synthetic files**, not vendor firmware.
It wrote and read back 1,033 planned SELinux labels; 186 symlinks were skipped,
1,033 zero capability entries were skipped, and five paths were uncovered.
This checks encoding, not whether the labels are correct or compatible with the
Android 15 policy. The xattr step was added to the disposable port-component
workflow, but its [latest run](https://github.com/tejaskhanna989/xui-m30/actions/runs/47757202078)
failed at TreeUI staging before it could exercise the new step. A separate
[download diagnostic](https://github.com/tejaskhanna989/xui-m30/actions/runs/47757061259)
reported the TreeUI Drive file's download quota was exceeded. The earlier build
without this new xattr step succeeded as a copy experiment only.

### Disposable space-reduction experiment

A [GitHub test](https://github.com/tejaskhanna989/xui-m30/actions/runs/47759219409)
removed seven selected app directories from throwaway, read-only-backed overlay
views and built a temporary ext4 image. The resulting source view was
6,664,269,824 allocated bytes, down 1,128,648,704, and its filesystem copy
comparison passed. This remains well above the approximately 3.99 GB SYSTEM
reference interpretation, and **none of the removals has been validated as safe
for boot or app functionality**. No image was retained or made flashable.
The [APK inventory](https://github.com/tejaskhanna989/xui-m30/actions/runs/47757891368)
is incomplete (72 system APK badging errors) and is not a removal allowlist.

### A05s One UI 7 candidate

The [A05s prototype](https://github.com/tejaskhanna989/xui-m30/actions/runs/47764481517)
combined system/product in a temporary ext4 image with a passing copy audit.
Its source allocated 5,956,665,344 bytes. A [five-app omission experiment](https://github.com/tejaskhanna989/xui-m30/actions/runs/47765740363)
reduced this to 5,391,941,632 bytes, still above the roughly 3.99 GB reference
SYSTEM interpretation. It is not established that those apps can safely be
removed. A05s is a Qualcomm donor, so platform and vendor compatibility cannot
be assumed; no A05s boot/vendor/modem is appropriate to flash on M30. No tested
or flashable ROM was produced.

A [fixed-size A05s experiment](https://github.com/tejaskhanna989/xui-m30/actions/runs/47777156169)
placed the untrimmed combined system/product tree into a 7 GiB temporary ext4
image; the examined tree fields matched, and `df` reported about 1.36 GB free.
This is **not** a recommended partition size, a validated M30 layout or a ROM
ready to flash. The user reports a verified backup and recovery, but the phone
has not been resized. No repartitioning or device operation has been performed.
The [A05s/TreeUI VINTF comparison](https://github.com/tejaskhanna989/xui-m30/actions/runs/47777854880)
is still name-only and not a compatibility check.
