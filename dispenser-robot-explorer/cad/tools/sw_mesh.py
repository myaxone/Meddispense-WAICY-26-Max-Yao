"""SLDPRT display lists -> triangle mesh (metres). Faces = vertex array preceded by strip-length table, followed by normals."""
import sys, struct, pathlib, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from sw_sections import sections
swap = lambda bs: bytes(((c & 15) << 4) | (c >> 4) for c in bs)
HDR = b'\x0c\x00\x00\x00\x64\x00\x00\x00\x02\x00\x00\x00'
def display_list(path):
    for n, r in sections(pathlib.Path(path).read_bytes()):
        if swap(n).endswith(b'DisplayLists'): return r
    return b''
def faces(dl, mode='strip'):
    tris = []; i = 0
    while True:
        j = dl.find(HDR, i)
        if j < 0: break
        i = j + 1
        n = struct.unpack_from('<I', dl, j + 12)[0]
        if n < 3 or j + 16 + 12 * n > len(dl): continue
        # strip table directly before: count c then c lengths summing to n
        lens = None
        for c in range(1, min(n, 4000)):
            s = j - 4 * c - 4
            if s < 0: break
            if struct.unpack_from('<I', dl, s)[0] == c:
                arr = np.frombuffer(dl[s + 4:j], dtype='<i4')
                if arr.min() >= 3 and int(arr.sum()) == n: lens = arr; break
        if lens is None: continue
        V = np.frombuffer(dl[j + 16: j + 16 + 12 * n], dtype='<f4').reshape(-1, 3)
        k = j + 16 + 12 * n
        N = None
        if dl[k:k + 12] == HDR and struct.unpack_from('<I', dl, k + 12)[0] == n:
            N = np.frombuffer(dl[k + 16: k + 16 + 12 * n], dtype='<f4').reshape(-1, 3)
        o = 0
        for L in lens:
            idx = np.arange(o, o + L)
            if mode == 'strip':
                for t in range(L - 2):
                    a, b2, c2 = (idx[t], idx[t + 1], idx[t + 2]) if t % 2 == 0 else (idx[t + 1], idx[t], idx[t + 2])
                    tris.append((V[a], V[b2], V[c2], None if N is None else N[a]))
            else:
                for t in range(1, L - 1):
                    tris.append((V[idx[0]], V[idx[t]], V[idx[t + 1]], None if N is None else N[idx[0]]))
            o += L
    return tris
def score(tris):
    good = tot = 0
    for a, b, c, n in tris:
        if n is None: continue
        f = np.cross(b - a, c - a); L = np.linalg.norm(f)
        if L < 1e-12: continue
        tot += 1; good += np.dot(f / L, n) > 0.5
    return good / max(tot, 1), tot
if __name__ == '__main__':
    dl = display_list(sys.argv[1])
    for m in ('strip', 'fan'):
        print(m, score(faces(dl, m)))
