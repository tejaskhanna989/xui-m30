# One UI 7 on Galaxy M30: bring-up status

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
