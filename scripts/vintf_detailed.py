#!/usr/bin/env python3
"""Detailed VINTF analysis for E-vendor report.

Produces per-HAL entries with:
- Matrix HAL name, format, version range, required instances
- Vendor declaration (if any): format, versions, instances
- Classification: MATCH, FORMAT-HIDL, VERSION, MISSING
- Android 15 requirement category
"""
import argparse
import sys
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path


def parse_ver(text):
    if not text:
        return None
    m = re.match(r"(\d+)(?:\.(\d+))?", text.strip())
    if not m:
        return None
    return int(m.group(1)), int(m.group(2) or 0)


def parse_range(text):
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


def load_manifests(paths):
    all_hals = {}
    for p in paths:
        root = ET.parse(p).getroot()
        for h in root.findall("hal"):
            name = h.findtext("name")
            fmt = h.get("format", "hidl")
            key = (fmt, name)
            rec = all_hals.setdefault(key, {"versions": [], "instances": set()})
            for v in h.findall("version"):
                if v.text:
                    rec["versions"].append(parse_ver(v.text))
            for i in h.findall("interface"):
                for inst in i.findall("instance"):
                    if inst.text:
                        rec["instances"].add(inst.text)
                for inst in i.findall("regex-instance"):
                    rec["instances"].add("regex:" + (inst.text or ""))
    return all_hals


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


def ver_str(v):
    return f"{v[0]}.{v[1]}" if v else "-"


def rng_str(r):
    return f"{ver_str(r[0])}-{ver_str(r[1])}" if r else "-"


def classify(req, hals):
    name, fmt = req["name"], req["format"]
    direct = hals.get((fmt, name))
    if direct:
        if check_versions(req, direct):
            return "MATCH"
        return "VERSION"
    other = "aidl" if fmt == "hidl" else "hidl"
    alt = hals.get((other, name))
    if alt:
        return "FORMAT-HIDL"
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


def category_from_name(name):
    name = name.lower()
    if "audio" in name:
        return "Audio"
    if "camera" in name:
        return "Camera"
    if "sensor" in name:
        return "Sensors"
    if "keymaster" in name or "key" in name or "gatekeeper" in name or "weaver" in name:
        return "Security/Keymaster"
    if "wifi" in name or "supplicant" in name or "hostapd" in name:
        return "Wi-Fi"
    if "thermal" in name:
        return "Thermal"
    if "vibrator" in name:
        return "Vibrator"
    if "health" in name:
        return "Health"
    if "graphics" in name or "composer" in name or "allocator" in name or "mapper" in name:
        return "Graphics/Mapper"
    if "bluetooth" in name:
        return "Bluetooth"
    if "biometrics" in name or "fingerprint" in name or "face" in name:
        return "Biometrics"
    if "radio" in name or "ril" in name:
        return "Radio/RIL"
    if "power" in name:
        return "Power"
    if "light" in name:
        return "Light"
    if "drm" in name or "cas" in name:
        return "DRM/CAS"
    if "memtrack" in name:
        return "Memtrack"
    if "render" in name:
        return "RenderScript"
    if "boot" in name or "health" in name or "oemlock" in name or "identity" in name or "authsecret" in name or "ir" in name or "input" in name or "dumpstate" in name or "contexthub" in name or "confirmation" in name or "broadcastradio" in name or "automotive" in name or "macsec" in name or "nfc" in name or "uwb" in name or "net" in name or "secretkeeper" in name or "trustonic" in name or "codec" in name or "sound" in name:
        return "Other Framework"
    return "Other"


def main():
    print("WARNING: exploratory comparison only, not a VINTF compatibility verdict; see docs/BRINGUP_STATUS.md", file=sys.stderr)
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", action="append", required=True)
    ap.add_argument("--matrix", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    hals = load_manifests(args.manifest)
    mroot, reqs = load_matrix(args.matrix)

    results = []
    for r in reqs:
        st = classify(r, hals)
        prov = hals.get((r["format"], r["name"]))
        cat = category_from_name(r["name"])
        results.append({
            "matrix_hal": f"{r['format']} {r['name']}",
            "matrix_format": r["format"],
            "matrix_name": r["name"],
            "required_versions": rng_str(r["range"]),
            "required_instances": ", ".join(sorted(r["instances"])) or "-",
            "vendor_format": r["format"] if prov and prov["versions"] else "-",
            "vendor_versions": ", ".join(ver_str(v) for v in prov["versions"]) if prov else "-",
            "vendor_instances": ", ".join(sorted(prov["instances"])) if prov else "-",
            "classification": st,
            "category": cat,
        })

    # Summary
    counts = {}
    for r in results:
        counts[r["classification"]] = counts.get(r["classification"], 0) + 1

    # Category breakdown
    cat_counts = {}
    for r in results:
        cat = r["category"]
        cat_counts.setdefault(cat, {})
        cat_counts[cat][r["classification"]] = cat_counts[cat].get(r["classification"], 0) + 1

    report = {
        "metadata": {
            "manifests": args.manifest,
            "matrix": args.matrix,
            "matrix_level": mroot.get("level"),
            "matrix_type": mroot.get("type"),
            "device_hal_count": len(hals),
            "matrix_hal_count": len(reqs),
            "tool": "vintf_detailed.py",
        },
        "summary": counts,
        "by_category": cat_counts,
        "details": results,
    }

    with open(args.out, "w") as f:
        json.dump(report, f, indent=2)

    # Also write markdown
    md_path = args.out.replace(".json", ".md")
    with open(md_path, "w") as f:
        f.write("# E-vendor VINTF Detailed Report\n\n")
        f.write(f"**Matrix:** `{args.matrix}` (level={mroot.get('level')}, type={mroot.get('type')})\n")
        f.write(f"**Manifests:** {len(args.manifest)} file(s)\n")
        f.write(f"**Device HAL declarations:** {len(hals)}\n")
        f.write(f"**Framework matrix entries:** {len(reqs)}\n\n")
        f.write("## Summary\n\n")
        for k in sorted(counts):
            f.write(f"- **{k}**: {counts[k]}\n")
        f.write("\n## By Category\n\n")
        f.write("| Category | MATCH | FORMAT-HIDL | VERSION | MISSING | Total |\n")
        f.write("| --- | --- | --- | --- | --- | --- |\n")
        for cat in sorted(cat_counts):
            c = cat_counts[cat]
            total = sum(c.values())
            f.write(f"| {cat} | {c.get('MATCH',0)} | {c.get('FORMAT-HIDL',0)} | {c.get('VERSION',0)} | {c.get('MISSING',0)} | {total} |\n")
        f.write("\n## Detailed Entries\n\n")
        f.write("| # | Matrix HAL | Required Versions | Required Instances | Vendor Versions | Vendor Instances | Classification | Category |\n")
        f.write("| --- | --- | --- | --- | --- | --- | --- | --- |\n")
        for i, r in enumerate(results, 1):
            f.write(f"| {i} | `{r['matrix_hal']}` | {r['required_versions']} | {r['required_instances']} | {r['vendor_versions']} | {r['vendor_instances']} | **{r['classification']}** | {r['category']} |\n")


if __name__ == "__main__":
    main()