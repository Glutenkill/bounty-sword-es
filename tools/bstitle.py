"""Pantalla de título: 'PUSH START BUTTON' -> 'PULSA START' y crédito encima del copyright.
Bloque de sprites comprimido en 0xE0B45 (391 tiles), punteros 'CE0B45' en 0x2E822 y 0x69E42; se reubica a DEST."""
import struct, sys
sys.path.insert(0, '/home/claude/tools')
import bsgfx, titlefont
SRC, N, DEST = 0xe0b45, 391, 0x3e8000
PTRS = (0x2e822, 0x69e42)
PUSH = [0x124,0x126,0x128,0x12a,0x12c,0x12e,0x140]
COP = [0x142,0x144,0x146,0x148,0x14a,0x14c,0x14e,0x160,0x162,0x164,0x166,0x168,0x16a,0x16c]
CREDIT = 'TRADUCCIÓN: GLUTENKILL'
def px2tile(m):
    t = bytearray(32)
    for r in range(8):
        for i in range(8):
            c = m[r][i]
            for pl in range(4):
                if c & (1 << pl): t[(pl//2)*16 + r*2 + (pl % 2)] |= 0x80 >> i
    return bytes(t)
def put_strip(tl, tops, row, img):
    for s, T in enumerate(tops):
        for h in range(2):
            m = [[img[r][s*16 + h*8 + i] for i in range(8)] for r in range(8)]
            tl[T + row*16 + h] = px2tile(m)
def patch(d):
    tl, p = bsgfx.dec(d, SRC, N); tl = list(tl)
    img, _ = titlefont.render('PULSA START', len(PUSH)*16); put_strip(tl, PUSH, 0, img)
    img, _ = titlefont.render(CREDIT, len(COP)*16); put_strip(tl, COP, 0, img)
    data = b''.join(bsgfx.enc_tile(t) for t in tl)
    d[DEST:DEST + len(data)] = data
    for a in PTRS:
        assert d[a:a+3] == bytes([0x45, 0x0b, 0xce])
        d[a:a+3] = bytes([DEST & 0xff, (DEST >> 8) & 0xff, 0xc0 + (DEST >> 16)])
    return len(data)
