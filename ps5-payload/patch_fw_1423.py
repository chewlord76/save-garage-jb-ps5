#!/usr/bin/env python3
"""Verify or apply the 14.00-14.23 firmware check patch to savegarage-jb-ps5.elf.

Context:
- ps5-payload-sdk v0.45's __kernel_init only matches 0x14000000 (14.00) and
  0x14100000 (14.10), returning early on 14.20/14.22/14.23.
- Official upstream ps5-payload-dev/sdk commits b32801f7 (14.20/14.22) and
  6dfb63e8 (14.23) confirm all of 14.00-14.23 share the exact same kernel
  offsets already present in the v0.45 binary.
- All firmware branches <= 13.60 are completely untouched.

Usage:
    python ps5-payload/patch_fw_1423.py assets/ps5/savegarage-jb-ps5.elf
"""
import hashlib
import pathlib
import sys

# File offset 0x6324 (.text vaddr 0x2324, __kernel_init+0x254)
OLD_SEQ = bytes.fromhex('81fb00000014740c81fb000010140f8580080000')
NEW_SEQ = bytes.fromhex('8d8b000000ec81f9000023000f87820800006690')


def main():
    if len(sys.argv) != 2:
        print('Usage: patch_fw_1423.py <path-to-savegarage-jb-ps5.elf>', file=sys.stderr)
        return 2
    path = pathlib.Path(sys.argv[1])
    data = path.read_bytes()
    if data.count(NEW_SEQ) == 1:
        print(f'Already patched for 14.00-14.23: {path} ({hashlib.sha256(data).hexdigest()})')
        return 0
    hits = data.count(OLD_SEQ)
    if hits != 1:
        print(
            f'Expected exactly 1 match for v0.45 14.00/14.10 sequence in {path}, found {hits}. '
            'If built with ps5-payload-sdk >= v0.50 (+ 14.23), no patch is needed.',
            file=sys.stderr,
        )
        return 1
    out = data.replace(OLD_SEQ, NEW_SEQ, 1)
    assert len(out) == len(data)
    path.write_bytes(out)
    print(f'Patched {path} for 14.00-14.23: {hashlib.sha256(out).hexdigest()}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
