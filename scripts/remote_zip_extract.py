#!/usr/bin/env python3
"""Inspect/extract selected entries from a remote ZIP using HTTP Range requests.

Avoids downloading the whole archive. Uses only the standard library.

Usage:
  remote_zip_extract.py --url URL --list
  remote_zip_extract.py --url URL --match 'vendor' --out DIR
"""
import argparse
import binascii
import hashlib
import os
import re
import struct
import sys
import urllib.request

EOCD = b"PK\x05\x06"
CEN = b"PK\x01\x02"
LOC = b"PK\x03\x04"


class RemoteZip:
    def __init__(self, url, timeout=90):
        self.url = url
        self.timeout = timeout

    def get(self, start, length):
        req = urllib.request.Request(
            self.url, headers={"Range": f"bytes={start}-{start + length - 1}"})
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            data = resp.read()
        if len(data) != length:
            raise RuntimeError(f"short range read at {start}: {len(data)} != {length}")
        return data

    def size(self):
        req = urllib.request.Request(self.url, method="HEAD")
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return int(resp.headers["Content-Length"])

    def entries(self):
        total = self.size()
        tail = self.get(total - 65557, 65557)
        pos = tail.rfind(EOCD)
        if pos < 0:
            raise RuntimeError("EOCD not found")
        eocd = tail[pos:pos + 22]
        (_, disk, cdisk, n_disk, n_total, cd_size, cd_off, comment_len) = \
            struct.unpack("<IHHHHIIH", eocd)
        if n_disk != n_total:
            raise RuntimeError(f"multi-disk zip unsupported ({n_disk}/{n_total})")
        cd = self.get(cd_off, cd_size)
        out = []
        p = 0
        while p + 46 <= len(cd) and cd[p:p + 4] == CEN:
            (_, _, _, _, method, _, _, crc, comp_size, uncomp_size,
             name_len, extra_len, comment_len2, _, _, _, local_off) = \
                struct.unpack("<IHHHHHHIIIHHHHHII", cd[p:p + 46])
            name = cd[p + 46:p + 46 + name_len].decode("utf-8", "replace")
            out.append({
                "name": name, "method": method, "crc": crc,
                "comp_size": comp_size, "uncomp_size": uncomp_size,
                "local_off": local_off,
            })
            p += 46 + name_len + extra_len + comment_len2
        return out

    def extract(self, ent, dest):
        lh = self.get(ent["local_off"], 30)
        if lh[:4] != LOC:
            raise RuntimeError(f"bad local header for {ent['name']}")
        name_len, extra_len = struct.unpack_from("<HH", lh, 26)
        base = ent["local_off"] + 30 + name_len + extra_len
        raw = self.get(base, ent["comp_size"])
        if ent["method"] == 0:
            data = raw
        elif ent["method"] == 8:
            import zlib
            data = zlib.decompress(raw, -15)
        else:
            raise RuntimeError(f"unsupported compression {ent['method']}")
        if binascii.crc32(data) & 0xFFFFFFFF != ent["crc"]:
            raise RuntimeError(f"CRC mismatch for {ent['name']}")
        os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
        with open(dest, "wb") as fh:
            fh.write(data)
        return hashlib.sha256(data).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--match")
    ap.add_argument("--out")
    args = ap.parse_args()
    rz = RemoteZip(args.url)
    ents = rz.entries()
    print(f"entries: {len(ents)}", file=sys.stderr)
    if args.list:
        for e in ents:
            print(f"{e['uncomp_size']:12d} {e['method']:2d} {e['name']}")
        return
    if not args.match or not args.out:
        ap.error("--match and --out required unless --list")
    pat = re.compile(args.match, re.I)
    for e in ents:
        if pat.search(e["name"]):
            dest = os.path.join(args.out, os.path.basename(e["name"]))
            digest = rz.extract(e, dest)
            print(f"{e['name']} -> {dest} ({e['uncomp_size']} B) sha256={digest}")


if __name__ == "__main__":
    main()
