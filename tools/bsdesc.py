"""Bloque de descripciones (técnicas y objetos) 0xEE52B-0xEFD30. Punteros 'lo hi CE 00' dentro del texto
y tablas de punteros de 3 bytes en 0xEE459 (71) y 0xEEC58 (176)."""
import struct, sys, json
sys.path.insert(0, '/home/claude/tools')
R0, R1 = 0xee52b, 0xefd30
TABLES = [(0xee459, 71), (0xeec58, 176)]
DEST = 0x3f2001
def tokenize(d):
    toks = []; o = R0
    while o < R1:
        if any(t <= o < t + 3*n for t, n in TABLES):
            o += 1; continue
        w, w2 = struct.unpack_from('<HH', d, o)
        if w2 == 0xce and w >= 0x8000: toks.append((o, 'p4', 0x0e0000 | w)); o += 4; continue
        toks.append((o, 'w', w)); o += 2
    return toks
def segments(d):
    from bstable import dec_word
    toks = tokenize(d); segs = []; cur = None
    for a, k, v in toks:
        if k == 'w' and v < 0x600 and v != 0:
            if cur is None: cur = [a, []]
            cur[1].append(v)
        else:
            if cur: segs.append(cur); cur = None
    return [(a, ws, ''.join(dec_word(w) for w in ws)) for a, ws in segs]
if __name__ == '__main__':
    d = open(sys.argv[1], 'rb').read()
    S = segments(d)
    print(len(S), sum(len(w) for a, w, t in S))
    with open(sys.argv[2], 'w') as f:
        for a, ws, t in S: f.write('%x|%d|%s|\n' % (a, len(ws), t))

DEST2 = 0x3e0000
def patch(d, encode, tfile='/home/claude/bs/es/desc.txt'):
    from bstable import dec_word
    T = dict(l.rstrip('\n').split('=', 1) for l in open(tfile, encoding='utf-8'))
    toks = tokenize(bytes(d))
    tabr = [(t, t + 3*n) for t, n in TABLES]
    out = bytearray(); amap = {}; fix = []; i = 0
    while i < len(toks):
        a, k, v = toks[i]
        if k == 'w' and v < 0x600 and v != 0:
            j = i; ws = []
            while j < len(toks) and toks[j][1] == 'w' and toks[j][2] < 0x600 and toks[j][2] != 0:
                ws.append(toks[j][2]); j += 1
            amap[a] = len(out)
            ja = ''.join(dec_word(w) for w in ws)
            for w in encode(T[ja]): out += struct.pack('<H', w)
            i = j; continue
        amap[a] = len(out)
        if k == 'p4':
            fix.append((len(out), v)); out += b'\0\0\0\0'
        else:
            out += struct.pack('<H', v)
        i += 1
    def newp(v):
        if v in amap:
            n = DEST2 + amap[v]; return n & 0xffff, 0xc0 + (n >> 16)
        return v & 0xffff, 0xce
    for o, v in fix:
        lo, b = newp(v); struct.pack_into('<HBB', out, o, lo, b, 0)
    d[DEST2:DEST2 + len(out)] = out
    for t, n in TABLES:
        for j in range(n):
            v = 0x0e0000 | struct.unpack_from('<H', d, t + 3*j)[0]
            lo, b = newp(v); struct.pack_into('<HB', d, t + 3*j, lo, b)
    return len(out)
