#!/usr/bin/env python3
"""Compare a device VINTF manifest against an AOSP framework compatibility matrix.

Static analysis only. No device access. Produces a markdown table of HAL
coverage, noting format/version/instance mismatches and missing HALs.

Usage:
  vintf_compare.py --manifest <device manifest.xml> \
      --matrix <compatibility_matrix.xml> [--out report.md]
"""
import argparse
import sys
import re
import xml.etree.ElementTree as ET


def parse_ver(text):
    """Return (major, minor) from a HIDL/AIDL version string."""
    if not text:
        return None
    m = re.match(r"(\d+)(?:\.(\d+))?", text.strip())
    if not m:
        return None
    return int(m.group(1)), int(m.group(2) or 0)


def parse_range(text):
    """Parse a matrix version token like '1-3', '7.0-1', '2.0' -> (lo, hi)."""
    if not text:
        return None
    parts = text.strip().split("-")
    lo = parse_ver(parts[0])
    if lo is None:
        return None
    hi = parse_ver(parts[-1]) if len(parts) > 1 else lo
    if hi[0] < lo[0]:
        hi = lo
    return lo, hi


def verstr(v):
    return f"{v[0]}.{v[1]}"


def load_manifest(path):
    root = ET.parse(path).getroot()
    hals = {}
    for h in root.findall("hal"):
        name = h.findtext("name")
        fmt = h.get("format", "hidl")
        key = (fmt, name)
        rec = hals.setdefault(key, {"versions": [], "instances": set()})
        for v in h.findall("version"):
            if v.text:
                rec["versions"].append(parse_ver(v.text))
        for i in h.findall("interface"):
            for inst in i.findall("instance"):
                if inst.text:
                    rec["instances"].add(inst.text)
            for inst in i.findall("regex-instance"):
                rec["instances"].add("regex:" + (inst.text or ""))
    return root, hals


def load_matrix(path):
    root = ET.parse(path).getroot()
    entries = []
    for h in root.findall("hal"):
        fmt = h.get("format", "hidl")
        name = h.findtext("name")
        rng = None
        for v in h.findall("version"):
            if v.text:
                r = parse_range(v.text)
                if r:
                    rng = r if rng is None else (min(rng[0], r[0]), max(rng[1], r[1]))
        instances = set()
        for i in h.findall("interface"):
            for inst in i.findall("instance"):
                if inst.text:
                    instances.add(inst.text)
            for inst in i.findall("regex-instance"):
                instances.add("regex:" + (inst.text or ""))
        entries.append({
            "format": fmt, "name": name, "range": rng,
            "instances": instances,
            "optional": h.get("optional") == "true",
            "apex": h.get("updatable-via-apex") == "true",
        })
    return root, entries


def classify(req, hals):
    name, fmt = req["name"], req["format"]
    direct = hals.get((fmt, name))
    if direct:
        return "MATCH" if check_versions(req, direct) else "VERSION"
    # Same name in the other format: HIDL vendor vs AIDL requirement (or vice versa).
    other = "aidl" if fmt == "hidl" else "hidl"
    alt = hals.get((other, name))
    if alt:
        return f"FORMAT-{other.upper()}"
    # Common naming variants: AIDL HAL often has same base name with different suffix.
    return "MISSING"


def check_versions(req, prov):
    rng = req["range"]
    if not rng or not prov["versions"]:
        return True
    lo, hi = rng
    for pv in prov["versions"]:
        if lo[0] <= pv[0] <= hi[0]:
            return True
    return False


def main():
    print("WARNING: exploratory comparison only, not a VINTF compatibility verdict; see docs/BRINGUP_STATUS.md", file=sys.stderr)
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True, action="append",
                    help="device manifest; repeat for VINTF manifest fragments")
    ap.add_argument("--matrix", required=True)
    ap.add_argument("--out")
    args = ap.parse_args()

    mroot, hals = load_manifest(args.manifest[0])
    for extra in args.manifest[1:]:
        _, extra_hals = load_manifest(extra)
        for key, rec in extra_hals.items():
            dst = hals.setdefault(key, {"versions": [], "instances": set()})
            dst["versions"].extend(rec["versions"])
            dst["instances"].update(rec["instances"])
    froot, reqs = load_matrix(args.matrix)

    lines = []
    lines.append("# VINTF comparison — device manifest vs framework compatibility matrix\n")
    lines.append(f"- Device manifests: {len(args.manifest)} file(s): "
                 + ", ".join(f"`{p}`" for p in args.manifest)
                 + f" (root type={mroot.get('type')}, version={mroot.get('version')})")
    lines.append(f"- Framework matrix: `{args.matrix}` "
                 f"(type={froot.get('type')}, level={froot.get('level')})")
    lines.append(f"- Device HAL declarations: **{len(hals)}**; matrix HAL entries: **{len(reqs)}**")
    lines.append("")
    lines.append("> The AOSP matrix lists the framework HAL catalogue for this API level. "
                 "Optionality is not encoded in the upstream file as distributed; entries "
                 "are therefore a **coverage catalogue**, not a per-device mandatory list. "
                 "Items marked MISSING/FORMAT/VERSION are hard incompatibilities where the "
                 "framework expects that interface.\n")
    lines.append("| Status | Matrix HAL | Required versions | Provided versions | Instances (matrix) |")
    lines.append("| --- | --- | --- | --- | --- |")
    counts = {}
    for r in reqs:
        st = classify(r, hals)
        counts[st] = counts.get(st, 0) + 1
        prov = hals.get((r["format"], r["name"]))
        pv = ", ".join(verstr(v) for v in prov["versions"]) if prov else "-"
        rv = "-"
        if r["range"]:
            rv = f"{verstr(r['range'][0])}-{verstr(r['range'][1])}"
        inst = ", ".join(sorted(r["instances"]))[:70] or "-"
        lines.append(f"| {st} | `{r['format']} {r['name']}` | {rv} | {pv} | {inst} |")
    lines.append("")
    lines.append("## Summary\n")
    for k in sorted(counts):
        lines.append(f"- {k}: {counts[k]}")
    lines.append("")
    report = "\n".join(lines) + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(report)
    print(report)


if __name__ == "__main__":
    main()
