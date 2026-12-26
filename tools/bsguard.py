"""Cartel 'GUARD' del combate (tiles sin comprimir en 0x15199, n.º 12-15) -> 'PARADA'."""
G5 = {'P':["###","#.#","###","#..","#.."],'A':[".#.","#.#","###","#.#","#.#"],'R':["##.","#.#","##.","#.#","#.#"],
      'D':["##.","#.#","#.#","#.#","##."]}
BASE = 0x15199
def px2tile(m):
    t = bytearray(32)
    for r in range(8):
        for i in range(8):
            c = m[r][i]
            for pl in range(4):
                if c & (1 << pl): t[(pl//2)*16 + r*2 + (pl % 2)] |= 0x80 >> i
    return bytes(t)
def patch(d, text='PARADA'):
    W = 32; img = [[0]*W for _ in range(8)]
    for x in range(W - 1):
        for y in range(7): img[y][x] = 0xd
    x = 2
    for ch in text:
        g = G5[ch]
        for gy in range(5):
            for gx in range(3):
                if g[gy][gx] == '#': img[1+gy][x+gx] = 7 if gy in (0, 4) else 0xf
        x += 5
    for k in range(4):
        m = [[img[r][k*8+i] for i in range(8)] for r in range(8)]
        o = BASE + (12+k)*32; d[o:o+32] = px2tile(m)
