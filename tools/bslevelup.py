"""Rótulos de efectos de combate (sprites 4bpp sin comprimir en 0xA0000, tiles 48-63):
'UP' -> flecha arriba, 'DOWN' -> flecha abajo, 'LEVEL' -> 'NIVEL'. Estilo: borde d, filas 7/f/7."""
BASE = 0xa0000
G = {'N':["#..#","##.#","#.##","#..#","#..#"],'I':["###",".#.",".#.",".#.","###"],'V':["#.#","#.#","#.#","#.#",".#."],
     'E':["###","#..","##.","#..","###"],'L':["#..","#..","#..","#..","###"],
     '^':["..#..",".###.","#####","..#..","..#.."],'v':["..#..","..#..","#####",".###.","..#.."]}
def tpx(t):
    m = [[0]*8 for _ in range(8)]
    for r in range(8):
        for i in range(8):
            c = 0
            for pl in range(4):
                if t[(pl//2)*16 + r*2 + (pl % 2)] & (0x80 >> i): c |= 1 << pl
            m[r][i] = c
    return m
def px2tile(m):
    t = bytearray(32)
    for r in range(8):
        for i in range(8):
            for pl in range(4):
                if m[r][i] & (1 << pl): t[(pl//2)*16 + r*2 + (pl % 2)] |= 0x80 >> i
    return bytes(t)
def draw(img, x0, x1, text):
    """borra el rótulo entre las columnas x0..x1 (incl.) y lo redibuja centrado con borde."""
    w = sum(len(G[c][0]) for c in text) + len(text) - 1
    sx = x0 + 1 + max(0, (x1 - x0 - 1 - w) // 2)
    for y in range(8):
        for x in range(x0, x1+1): img[y][x] = 0
    xe = sx + w
    for y in range(8):
        for x in range(sx-1, xe+1): img[y][x] = 0xd
    x = sx
    for c in text:
        g = G[c]
        for gy in range(5):
            for gx in range(len(g[0])):
                if g[gy][gx] == '#': img[1+gy][x+gx] = 7 if gy in (0, 4) else 0xf
        x += len(g[0]) + 1
def patch(d):
    for row in (48, 56):
        img = [[0]*64 for _ in range(8)]
        ms = [tpx(d[BASE+k*32:BASE+k*32+32]) for k in range(row, row+8)]
        for y in range(8):
            for x in range(64): img[y][x] = ms[x//8][y][x % 8]
        if row == 48:
            draw(img, 18, 30, '^'); draw(img, 50, 62, '^')
        else:
            draw(img, 3, 21, 'v'); draw(img, 28, 44, 'NIVEL'); draw(img, 52, 62, '^')
        for k in range(8):
            m = [[img[y][k*8+i] for i in range(8)] for y in range(8)]
            o = BASE + (row+k)*32; d[o:o+32] = px2tile(m)
