"""Meses de la pantalla de fecha (0x6EE4A, tabla de punteros de 16 bits en 0x6EE2E, fin [ff07])."""
import struct
TAB, START = 0x6ee2e, 0x6ee4a
ES = ['ENERO','FEBRERO','MARZO','ABRIL','MAYO','JUNIO','JULIO','AGOSTO','SETIEMBRE','OCTUBRE','NOVIEMBRE','DICIEMBRE']
FREE = 0x6ff50
def patch(d, encode):
    o = START; f = FREE
    for i, m in enumerate(ES):
        ws = encode(m) + [0xff07]
        if i < 10: dst = o; o += 2*len(ws)
        else: dst = f; f += 2*len(ws)
        for k, w in enumerate(ws): struct.pack_into('<H', d, dst + 2*k, w)
        struct.pack_into('<H', d, TAB + 2*i, dst & 0xffff)
    assert o <= START + 2*68, hex(o)
