"""Rótulos de capítulo (2bpp sin comprimir en 0x18449A, glifos de 16x16: tiles g -> 1+2*(g%8)+32*(g//8), +1, +16, +17)."""
from PIL import Image, ImageDraw, ImageFont
BASE = 0x18449a
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf'
def tiles_of(g):
    def tt(p): return (p // 16)*32 + p % 16
    a, b = tt(1 + 2*g), tt(2 + 2*g)
    return [(a, 0, 0), (b, 8, 0), (a+16, 0, 8), (b+16, 8, 8)]
def render(text, nslots, size, align='center'):
    W = nslots*16; F = ImageFont.truetype(FONT, size)
    im = Image.new('1', (W, 16), 0); dr = ImageDraw.Draw(im); dr.fontmode = '1'
    w = F.getlength(text); x = (W - w)//2 if align == 'center' else (0 if align == 'left' else W - w)
    dr.text((x, 16 - size - 2), text, font=F, fill=1)
    px = [[3 if im.getpixel((i, j)) else 0 for i in range(W)] for j in range(16)]
    for j in range(15, 0, -1):
        for i in range(W-1, 0, -1):
            if px[j][i] == 0 and px[j-1][i-1] == 3: px[j][i] = 1
    return px
def put(d, g, px, ox):
    for t, x0, y0 in tiles_of(g):
        b = bytearray(16)
        for r in range(8):
            for i in range(8):
                c = px[y0+r][ox+x0+i]
                if c & 1: b[r*2] |= 0x80 >> i
                if c & 2: b[r*2+1] |= 0x80 >> i
        o = BASE + t*16; d[o:o+16] = b
def write(d, glyphs, text, size, align='center'):
    px = render(text, len(glyphs), size, align)
    for k, g in enumerate(glyphs): put(d, g, px, k*16)
def patch(d):
    write(d, [0], 'Part', 9, 'right')
    for n, g in ((1, 1), (2, 2), (3, 3)): write(d, [g], 'e %d' % n, 9, 'left')
    write(d, [4], '', 9)
    write(d, [5, 6, 7, 8, 9, 10], 'Terror inminente', 11)
    write(d, [11, 12, 13, 14, 15], 'Tierras lejanas', 11)
    write(d, [17, 18, 19, 20, 21], 'Corazón del mal', 11)
