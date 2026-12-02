import struct, sys

def raw_to_sparse(inp, out, blk_sz=4096, chunk_blocks=8192):
    total = None
    data = open(inp,'rb').read()
    # pad to full blocks
    if len(data) % blk_sz:
        data += b'\0' * (blk_sz - len(data) % blk_sz)
    total = len(data)//blk_sz
    header = struct.pack('<IHHHHIIII', 0xED26FF3A, 1, 0, 28, 12, blk_sz, total, 0, 0)  # nchunks placeholder
    chunks = []
    i = 0
    while i < total:
        n = min(chunk_blocks, total - i)
        blk = data[i*blk_sz:(i+n)*blk_sz]
        # detect uniform 32-bit fill
        first = blk[:4]
        if blk == first * (len(blk)//4):
            chunks.append((0xCAC2, n, first))            # FILL
        else:
            chunks.append((0xCAC1, n, blk))              # RAW
        i += n
    header = struct.pack('<IHHHHIIII', 0xED26FF3A, 1, 0, 28, 12, blk_sz, total, len(chunks), 0)
    with open(out,'wb') as f:
        f.write(header)
        for ctype, n, payload in chunks:
            if ctype == 0xCAC2:
                f.write(struct.pack('<HHII', 0xCAC2, 0, n, 12+4)); f.write(payload)
            else:
                f.write(struct.pack('<HHII', 0xCAC1, 0, n, 12+len(payload))); f.write(payload)
    print(out, "blocks:", total, "chunks:", len(chunks))

if __name__ == '__main__':
    raw_to_sparse(sys.argv[1], sys.argv[2])
