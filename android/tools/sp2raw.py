import struct, sys
def sparse_to_raw(path, out):
    d = open(path,'rb').read()
    magic, major, minor, fhsz, chsz, blsz, nblocks, nchunks, cksum = struct.unpack('<IHHHHIIII', d[:28])
    pos = fhsz
    written = 0
    with open(out, 'wb') as f:
        for _ in range(nchunks):
            ctype, resv, nblk, total = struct.unpack('<HHII', d[pos:pos+12])
            pos += 12
            region = nblk * blsz
            if ctype == 0xCAC1:      # RAW
                f.write(d[pos:pos+region]); pos += region
            elif ctype == 0xCAC2:    # FILL
                fill = struct.unpack('<I', d[pos:pos+4])[0]; pos += 4
                f.write(bytes(struct.pack('<I', fill))*(nblk*blsz//4))
            elif ctype == 0xCAC3:    # DONT CARE
                f.write(b'\0'*region)
            elif ctype == 0xCAC4:    # CRC32
                pos += 4
            else:
                raise SystemExit("unknown chunk %x at %d" % (ctype, pos))
            written += region
    print(out, "blocks:", written//blsz, "/", nblocks)
sparse_to_raw(sys.argv[1], sys.argv[2])
