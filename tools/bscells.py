"""Cajas en rejilla: el texto se escribe celda a celda (2 letras estrechas por celda) en las celdas exactas que
enseña cada ventana (tabla de porciones de la traducción inglesa de mtlgames, MIT), y se aplican los parches de
ventanas (mapa de tiles) que dan más celdas a las etiquetas.
es/celdas.txt:  ADDR celda:texto | celda:texto ...   (ADDR = palabra de cuenta; celda k = palabra ADDR+2*(k+1))"""
import struct, sys
sys.path.insert(0, '/home/claude/tools')
import narrowfont as NF, bsfont
BYTE_PATCHES = [  # (offset, original, nuevo, nota)
 (0x5BD10, '4086010202070140060202020901', '4086010502050140060206020a01', 'menú de órdenes: 能力 5 celdas desde 5, 状況 6 celdas desde 10'),
 (0x5BDD7, '4088000202010140460103020501404c010402200140c60104020801', '40860006020001404601060206014046010602060140c60104020c01', 'ventana Situación: título 0-5, mapa 6-11, meta 12-15'),
 (0x1DDE3, '070a42004e0082028e02', '090a4200520082029202', 'ventana Situación 7->9 de ancho'),
 (0x3546E, '210001010 70c'.replace(' ', ''), '21000101090c', 'caja C3 7->9'),
 (0x3560B, '210001010 70c'.replace(' ', ''), '21000101090c', 'caja C3 7->9'),
]
def patch(d, pk, path):
    errs = []
    for off, o, n, note in BYTE_PATCHES:
        o = bytes.fromhex(o); n = bytes.fromhex(n)
        if bytes(d[off:off+len(o)]) != o: errs.append(('byte', hex(off))); continue
        d[off:off+len(n)] = n
    cnt = 0
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line.strip() or line.startswith('#'): continue
        addr, rest = line.split(' ', 1); a = int(addr, 16)
        n = struct.unpack_from('<H', d, a)[0]
        for part in rest.split('|'):
            cell, txt = part.strip('\n').split(':', 1); cell = int(cell.strip())
            txt = txt.strip('\r')
            if txt.startswith(' ') and False: pass
            s = txt + (' ' if len(txt) % 2 else '')
            if cell + len(s)//2 > n: errs.append((addr, 'se sale', cell, txt)); continue
            for i in range(0, len(s), 2):
                try: w = 0 if s[i:i+2] == '  ' else pk.pair(s[i], s[i+1])
                except KeyError as e: errs.append((addr, 'letra', str(e))); w = 0
                struct.pack_into('<H', d, a + 2*(cell + 1 + i//2), w)
        cnt += 1
    # valor del sexo en la ficha: 女/男 -> M / H (una celda)
    cf = pk.pair('M', ' '); cm = pk.pair('H', ' ')
    assert bytes(d[0x18AA9:0x18AB0]) == bytes.fromhex('a4028003a9f702')
    struct.pack_into('<H', d, 0x18AA9, cf); struct.pack_into('<H', d, 0x18AAE + 0, cm)
    return cnt, errs
