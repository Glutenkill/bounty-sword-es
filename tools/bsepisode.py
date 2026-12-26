"""Pantalla de episodio: 'Episode' -> 'Episodio' (cuadro reubicado) y se ocultan los títulos en inglés (el título
en castellano ya sale debajo). Tabla de cuadros (ptr de 3 bytes cada 8) en 0x82160; cuadro = n + n*(dx,dy,tile,flags)."""
import struct
TAB = 0x82160
EP_PTR = 0x821d0
NEWFRAME = 0x7f270
def patch(d):
    o = 0x733c2; n = d[o]
    ents = [list(struct.unpack_from('<bbBB', d, o+1+4*j)) for j in range(n)]
    ents = [e for e in ents if e[2] != 0x8d]          # quita la 'e' final
    ents += [[23, -72, 0x6a, 0], [23, -64, 0x7a, 0], [30, -64, 0x9b, 0]]   # 'i' + 'o'
    for e in ents: e[0] -= 3
    data = bytes([len(ents)]) + b''.join(struct.pack('<bbBB', *e) for e in ents)
    d[NEWFRAME:NEWFRAME+len(data)] = data
    d[EP_PTR:EP_PTR+3] = bytes([NEWFRAME & 0xff, (NEWFRAME >> 8) & 0xff, 0xc7])
    a = TAB
    k = 0
    while a < 0x82400:
        if d[a+2] == 0xc7:
            if k >= 25:
                f = (d[a] | d[a+1] << 8) + 0x70000
                d[f] = 1; d[f+1:f+5] = bytes([0, 0xc0, 2, 0])
            k += 1
        a += 8
