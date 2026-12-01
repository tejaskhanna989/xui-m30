#!/usr/bin/env python3
"""Non-destructive Android boot image inspector for xUI.

Reads a boot.img, reports header fields, kernel version, ramdisk type and
appended DTB, and writes a compact JSON report. No filesystem writes except
the optional output report path.
"""
import argparse
import hashlib
import json
import re
import struct
import zlib

BOOT_MAGIC = b"ANDROID!"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def cstr(data: bytes) -> str:
    return data.split(b"\0", 1)[0].decode("utf-8", "replace")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--report")
    args = ap.parse_args()

    blob = open(args.image, "rb").read()
    out = {"path": args.image, "size": len(blob), "sha256": sha(blob)}
    if blob[:8] != BOOT_MAGIC:
        out["error"] = "not an Android boot image"
        print(json.dumps(out, indent=2))
        return

    # Android boot header v0/v1/v2 base fields.
    (k_size, k_addr, r_size, r_addr, s_size, s_addr,
     tags_addr, page_size) = struct.unpack_from("<8I", blob, 8)
    header_version = struct.unpack_from("<I", blob, 40)[0]
    out.update({
        "magic": blob[:8].decode(),
        "kernel_size": k_size, "kernel_addr": hex(k_addr),
        "ramdisk_size": r_size, "ramdisk_addr": hex(r_addr),
        "second_size": s_size, "second_addr": hex(s_addr),
        "tags_addr": hex(tags_addr), "page_size": page_size,
        "header_version_raw": header_version,
    })

    # Cmdline location: v1+ uses offset 60 (id[16] at 44), v0 uses offset 64.
    candidates = [cstr(blob[60:60 + 512]), cstr(blob[64:64 + 512])]
    out["cmdline_candidates"] = [c for c in candidates if "androidboot" in c or "console" in c]

    page = page_size
    k_off = page
    r_off = page + ((k_size + page - 1) // page) * page
    s_off = r_off + ((r_size + page - 1) // page) * page

    kernel = blob[k_off:k_off + k_size]
    ramdisk = blob[r_off:r_off + r_size]
    out["kernel_sha256"] = sha(kernel)
    m = re.search(rb"Linux version [^\x00\n]{1,200}", kernel[:4 * 1024 * 1024])
    out["kernel_version"] = m.group(0).decode("ascii", "replace") if m else None
    for needle in (b"CONFIG_EROFS_FS", b"EROFS", b"SELinux", b"dm-verity"):
        out.setdefault("kernel_string_hits", {})[needle.decode()] = kernel.find(needle)

    out["ramdisk_size"] = r_size
    out["ramdisk_sha256"] = sha(ramdisk)
    out["ramdisk_gzip"] = ramdisk[:2] == b"\x1f\x8b"
    if out["ramdisk_gzip"]:
        try:
            dec = zlib.decompress(ramdisk, 16 + zlib.MAX_WBITS)
            out["ramdisk_uncompressed_size"] = len(dec)
            out["ramdisk_has_seandroid"] = b"SEANDROIDENFORCE" in dec
            names = [p.decode("utf-8", "replace") for p in re.findall(
                rb"(?:init|fstab\.[^\x00\s]+|default\.prop|ueventd\.rc|init\.[^\x00\s]+\.rc)",
                dec)]
            out["ramdisk_notable_paths"] = sorted(set(names))[:40]
        except Exception as exc:  # noqa: BLE001 - report, do not crash
            out["ramdisk_decompress_error"] = str(exc)

    dtb_region = blob[s_off + ((s_size + page - 1) // page) * page:]
    out["dtb_region_offset"] = s_off + ((s_size + page - 1) // page) * page
    out["dtb_region_size"] = len(dtb_region)
    out["dtb_magic_dtb"] = dtb_region[:4] == b"\xd7\x37\xcd\xab"
    out["dtb_region_sha256"] = sha(dtb_region)

    if args.report:
        with open(args.report, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=2)
            fh.write("\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
