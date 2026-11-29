import sys, zlib, struct, pathlib
def sections(b):
    out = []
    i = 0
    while True:
        j = b.find(b'\x14\x00\x06\x00\x08\x00', i)
        if j < 0: break
        try:
            csize, usize, nlen = struct.unpack_from('<III', b, j + 14)
            name = bytes(c ^ 0 for c in b[j + 26:j + 26 + nlen])
            data = b[j + 26 + nlen: j + 26 + nlen + csize]
            raw = zlib.decompress(data, -15) if csize != usize else data
            out.append((name, raw))
        except Exception as e:
            pass
        i = j + 1
    return out
if __name__ == '__main__':
    b = pathlib.Path(sys.argv[1]).read_bytes()
    for name, raw in sections(b):
        print(len(raw), name[:80], raw[:40])
