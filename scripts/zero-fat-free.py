#!/usr/bin/env python3
"""Zero the unused (free) clusters of a FAT partition inside a raw disk image.

After replacing a big file (e.g. the SYSTEM squashfs) with mtools, the bytes of
the deleted file may survive in newly-freed clusters, making the image
incompressible (gzip of the image grows to almost the raw size). Zeroing free
clusters restores compressibility and is always safe.

Usage: zero-fat-free.py <image> <partition_byte_offset>
"""
import struct
import sys

IMG, OFFSET = sys.argv[1], int(sys.argv[2])
CHUNK = 4 * 1024 * 1024

with open(IMG, "r+b") as f:
    f.seek(OFFSET)
    bpb = f.read(512)
    bps = struct.unpack_from("<H", bpb, 11)[0]
    spc = bpb[13]
    reserved = struct.unpack_from("<H", bpb, 14)[0]
    nfats = bpb[16]
    root_entries = struct.unpack_from("<H", bpb, 17)[0]
    fat_size = struct.unpack_from("<H", bpb, 22)[0]
    if fat_size == 0:
        fat_size = struct.unpack_from("<I", bpb, 36)[0]
    total_sectors = struct.unpack_from("<H", bpb, 19)[0]
    if total_sectors == 0:
        total_sectors = struct.unpack_from("<I", bpb, 32)[0]
    root_dir_sectors = (root_entries * 32 + bps - 1) // bps
    data_start = reserved + nfats * fat_size + root_dir_sectors
    cluster_count = (total_sectors - data_start) // spc
    cluster_bytes = spc * bps

    fat_bytes = fat_size * bps
    if cluster_count >= 65525 and fat_bytes >= 4 * (cluster_count + 2):
        fat_type = 32
    elif fat_bytes >= 2 * (cluster_count + 2):
        fat_type = 16
    else:
        fat_type = 12
    print(f"FAT: type={fat_type} bps={bps} spc={spc} fat_size={fat_size} clusters={cluster_count} "
          f"cluster_bytes={cluster_bytes}")

    fat_offset = OFFSET + reserved * bps
    f.seek(fat_offset)
    fat = f.read(fat_size * bps)

    def fat_entry(n):
        if fat_type == 32:
            return struct.unpack_from("<I", fat, n * 4)[0] & 0x0FFFFFFF
        if fat_type == 16:
            return struct.unpack_from("<H", fat, n * 2)[0]
        v = struct.unpack_from("<H", fat, (n * 3) // 2)[0]
        return (v >> 4) if n & 1 else (v & 0x0FFF)

    free_offsets = []
    for n in range(2, cluster_count + 2):
        if fat_entry(n) == 0:
            free_offsets.append(OFFSET + data_start * bps + (n - 2) * cluster_bytes)
    print(f"free clusters: {len(free_offsets)} "
          f"({len(free_offsets) * cluster_bytes / 1048576:.0f} MiB)")

    if not free_offsets:
        print("nothing to zero")
        sys.exit(0)

    zeros = bytes(CHUNK)
    dirty = 0
    for off in free_offsets:
        f.seek(off)
        for pos in range(0, cluster_bytes, CHUNK):
            n = min(CHUNK, cluster_bytes - pos)
            f.seek(off + pos)
            if f.read(n) != b"\x00" * n:
                f.seek(off + pos)
                f.write(zeros[:n])
                dirty += n
    print(f"zeroed {dirty / 1048576:.0f} MiB of stale free-cluster data")
