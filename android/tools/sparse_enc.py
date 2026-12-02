import struct, sys

def raw_to_sparse(inp, out, blk_sz=4096, max_chunk=32768):
    data = open(inp,'rb').read()
    if len(data) % blk_sz:
        data += b'\0' * (blk_sz - len(data) % blk_sz)
    total = len(data)//blk_sz
    # классифицируем блоки
    kinds = []   # 'F' uniform-fill, 'R' raw
    fills = []
    for i in range(total):
        b = data[i*blk_sz:(i+1)*blk_sz]
        if b == b[:4]*(len(b)//4):
            kinds.append('F'); fills.append(b[:4])
        else:
            kinds.append('R'); fills.append(None)
    # собираем чанки: смежные однотипные блоки, RAW-чанки режем по max_chunk
    chunks = []
    i = 0
    while i < total:
        k = kinds[i]
        j = i
        while j < total and kinds[j] == k and (j - i) < max_chunk:
            if k == 'F' and fills[j] != fills[i]:
                break  # FILL-серия рвётся при смене значения заполнения
            j += 1
        if k == 'F':
            # merges adjacent same-fill blocks
            chunks.append(('F', i, j, fills[i]))
        else:
            chunks.append(('R', i, j, None))
        i = j
    # слить FILL-чанки с одинаковым значением
    merged = []
    for c in chunks:
        if merged and c[0]=='F' and merged[-1][0]=='F' and merged[-1][3]==c[3]:
            merged[-1] = ('F', merged[-1][1], c[2], c[3])
        else:
            merged.append(c)
    nchunks = len(merged)
    hdr = struct.pack('<IHHHHIIII', 0xED26FF3A, 1, 0, 28, 12, blk_sz, total, nchunks, 0)
    with open(out,'wb') as f:
        f.write(hdr)
        for t, a, b, fill in merged:
            n = b - a
            if t == 'F':
                f.write(struct.pack('<HHII', 0xCAC2, 0, n, 16)); f.write(fill)
            else:
                payload = data[a*blk_sz:b*blk_sz]
                f.write(struct.pack('<HHII', 0xCAC1, 0, n, 12+len(payload))); f.write(payload)
    print(out, "blocks:", total, "chunks:", nchunks)

if __name__ == '__main__':
    raw_to_sparse(sys.argv[1], sys.argv[2])
