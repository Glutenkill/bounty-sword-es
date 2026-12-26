"""Fuente de Bounty Sword: carácter c = 2 tiles 2bpp 8x8 (arriba en A, abajo en A+0x100).
A = FONT_BASE + (c>>4)*0x200 + (c&15)*0x10"""
FONT_BASE=0x2b2d8c
def addr(c): return FONT_BASE+(c>>4)*0x200+(c&15)*0x10
def glyph(d,c):
    """matriz 16x8 de valores 0-3"""
    a=addr(c); rows=[]
    for half in (0,0x100):
        for y in range(8):
            p0=d[a+half+y*2]; p1=d[a+half+y*2+1]
            rows.append([((p0>>(7-x))&1)|(((p1>>(7-x))&1)<<1) for x in range(8)])
    return rows
def put(d,c,rows):
    """escribe matriz 16x8 (0-3) en bytearray d"""
    a=addr(c)
    for i,r in enumerate(rows):
        half=0x100 if i>=8 else 0; y=i%8
        p0=sum(((v&1)<<(7-x)) for x,v in enumerate(r)); p1=sum((((v>>1)&1)<<(7-x)) for x,v in enumerate(r))
        d[a+half+y*2]=p0; d[a+half+y*2+1]=p1
