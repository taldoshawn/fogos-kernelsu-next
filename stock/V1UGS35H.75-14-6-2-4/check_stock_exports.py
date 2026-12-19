"""Inspect the exact XT2363-1 RETBR stock boot. No writes to the device."""
import argparse
import hashlib
import re
import struct
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("boot", type=Path)
parser.add_argument("--symvers", type=Path, help="Module.symvers from candidate build")
args = parser.parse_args()
b = args.boot.read_bytes()
if hashlib.sha256(b).hexdigest() != "d86cf02965e68bfdf2fac91915cc0108819ea66c03bbc8fad87e6fcc903ca05c":
    raise SystemExit("Expected original V1UGS35H.75-14-6-2-4 boot image")
k = b[4096:4096+int.from_bytes(b[8:12], "little")]
# ARM64 RELA slots in this exact stock Image, not generic offsets.
base = 0xffffffc010080000
first = 34615040
count = 13384
crc_start = first - 8 + count * 24
strings = crc_start + count * 4
names = {}
for match in re.finditer(struct.pack("<Q", 1027), k):
    pos = match.start()
    if pos % 8 or pos < 8 or pos + 16 > len(k):
        continue
    addr, _, value = struct.unpack_from("<QQQ", k, pos - 8)
    index, remainder = divmod(addr - base - first, 24)
    if remainder or not 0 <= index < count:
        continue
    offset = value - base
    if not strings <= offset < len(k):
        raise SystemExit("Invalid name offset")
    names[index] = k[offset:offset+256].split(b"\0")[0].decode("ascii")
if len(set(names.values())) != count or names.get(4115) != "module_layout":
    raise SystemExit("Unexpected export layout")
stock = {names[i]: struct.unpack_from("<I", k, crc_start + 4*i)[0] for i in range(count)}
if args.symvers is None:
    for name, value in sorted(stock.items()):
        print(f"0x{value:08x}\t{name}")
else:
    candidate = {}
    for line in args.symvers.read_text().splitlines():
        fields = line.split()
        if len(fields) >= 3 and fields[2] == "vmlinux":
            candidate[fields[1]] = int(fields[0], 16)
    different = [name for name in stock if candidate.get(name) != stock[name]]
    print(f"{len(different)} of {count} stock exports missing or changed")
    for name in different[:50]:
        print(name, hex(stock[name]), hex(candidate[name]) if name in candidate else "missing")
    raise SystemExit(int(bool(different)))
