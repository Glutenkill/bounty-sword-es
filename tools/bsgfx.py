"""Gráficos comprimidos de Bounty Sword (rutina C0:9AB2): por tile, 4 grupos de [banderas + bytes no nulos]
(bit a 0 = byte 0), luego XOR en palabras w[i+2]^=w[i], luego píxeles empaquetados (nibble alto primero,
bit3..0 = planos 0..3) -> tile 4bpp SNES."""
def dec_tile(d, p):
    buf = bytearray(32); x = 0
    while x < 32:
        f = d[p]; p += 1
        for b in range(8):
            if f & 0x80: buf[x] = d[p]; p += 1
            f = (f << 1) & 0xff; x += 1
    for x in range(0, 0x1c, 2):
        buf[x+4] ^= buf[x]; buf[x+5] ^= buf[x+1]
    out = bytearray(32)
    for r in range(8):
        px = []
        for k in range(4):
            v = buf[r*4 + k]; px += [v >> 4, v & 15]
        for i, c in enumerate(px):
            for pl in range(4):
                if c & (8 >> pl):
                    out[(pl//2)*16 + r*2 + (pl % 2)] |= 0x80 >> i
    return bytes(out), p
def enc_tile(t):
    px = [[0]*8 for _ in range(8)]
    for r in range(8):
        for i in range(8):
            c = 0
            for pl in range(4):
                if t[(pl//2)*16 + r*2 + (pl % 2)] & (0x80 >> i): c |= 8 >> pl
            px[r][i] = c
    p = bytearray(32)
    for r in range(8):
        for k in range(4): p[r*4+k] = (px[r][2*k] << 4) | px[r][2*k+1]
    q = bytearray(p)
    for x in range(0x1a, -1, -2):
        q[x+4] = p[x+4] ^ p[x]; q[x+5] = p[x+5] ^ p[x+1]
    out = bytearray()
    for g in range(4):
        f = 0; lit = bytearray()
        for b in range(8):
            v = q[g*8+b]
            if v: f |= 0x80 >> b; lit.append(v)
        out.append(f); out += lit
    return bytes(out)
def dec(d, p, n):
    tiles = []
    for _ in range(n):
        t, p = dec_tile(d, p); tiles.append(t)
    return tiles, p
