import struct
def dec(c):
    if 0x111<=c<=0x1c6: return chr(c+0x2f30)
    if c==0xffff: return '⏎\n'
    return '{%x}'%c
def show(d,o,n):
    return ''.join(dec(w) for w in struct.unpack_from('<%dH'%n,d,o))
