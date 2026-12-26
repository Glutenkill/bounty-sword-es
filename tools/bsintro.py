"""Reubica y traduce el guion del ritual inicial (intro del anillo) de Bounty Sword.
Zona original: 0x1DEBCF-0x1DEF6F (flujo de palabras de 16 bits, punteros 'lo hi DD 00').
Tabla de 12 punteros de 3 bytes a los nombres de los dioses en 0x1DED37.
Entrada desde 3 comandos de evento (0x6E7AA, 0x6E957, 0x6EA81): 'CF EB .. .. .. .. DD 00'."""
import struct, sys
sys.path.insert(0, '/home/claude/tools')

R0, R1 = 0x1debcf, 0x1def6f
TABLE = 0x1ded37; NAMES = 12
ENTRIES = [0x6e7aa, 0x6e957, 0x6ea81]
DEST = 0x3f0001

# (inicio, nº de palabras originales) -> texto nuevo
RUNS = {
 (0x1debd5, 21): 'Al fin llegas, elegido.',
 (0x1dec01, 21): 'Somos los doce dioses.',
 (0x1dec35, 18): 'Según el pacto de Europea,',
 (0x1dec5b, 12): 'comenzará el ritual.',
 (0x1dec7d, 17): 'Dime el día de tu destino.',
 (0x1decaf, 10): 'Tu guardián es ',
 (0x1decd3, 13): '¿Estás de acuerdo?',
 (0x1decfd, 2): 'Sí',
 (0x1ded07, 3): 'No',
 (0x1dee1f, 8): ' te ampara.',
 (0x1dee31, 14): 'Te confío a un hombre.',
 (0x1dee57, 18): 'Huyó, vencido por el sino.',
 (0x1dee85, 17): 'Te confío su destino.',
 (0x1deea9, 14): 'Ponle un nombre.',
 (0x1deed9, 7): ' es un buen nombre.',
 (0x1deef1, 9): ' queda en tus manos.',
 (0x1def0d, 22): 'Por los doce dioses,',
 (0x1def3b, 9): 'te bendecimos',
}
GODS = ['Ares', 'Venus', 'Hermes', 'Selene', 'Apolo', 'Mercurio', 'Afrodita', 'Plutón',
        'Zeus', 'Cronos', 'Urano', 'Poseidón']

def patch(d, encode):
    # direcciones de inicio de los nombres (terminan en FF07)
    names = [((d[TABLE+3*i+2] & 0x3f) << 16 | d[TABLE+3*i] | d[TABLE+3*i+1] << 8) for i in range(NAMES)]
    runs = dict(RUNS)
    for i, a in enumerate(names):
        n = 0
        while struct.unpack_from('<H', d, a + 2*n)[0] != 0xff07: n += 1
        runs[(a, n)] = GODS[i]
    runstart = {a: (n, t) for (a, n), t in runs.items()}
    # tokenizar
    toks = []; o = R0
    while o < R1:
        if o in runstart:
            n, t = runstart[o]; toks.append((o, 'text', encode(t))); o += 2*n; continue
        if o == TABLE:
            for i in range(NAMES): toks.append((o, 'p3', names[i])); o += 3
            continue
        w, w2 = struct.unpack_from('<HH', d, o)
        if w2 == 0xdd and w >= 0x8000:
            toks.append((o, 'p4', 0x1d0000 | w)); o += 4; continue
        toks.append((o, 'w', w)); o += 2
    # colocar
    newaddr = {}; pos = DEST
    for a, k, v in toks:
        newaddr[a] = pos
        pos += {'text': 2*len(v) if k == 'text' else 0, 'p3': 3, 'p4': 4, 'w': 2}[k]
    newaddr[R1] = pos
    def m(t): return newaddr.get(t, t) if R0 <= t < R1 else t
    out = bytearray()
    for a, k, v in toks:
        if k == 'text': out += struct.pack('<%dH' % len(v), *v)
        elif k == 'w': out += struct.pack('<H', v)
        else:
            t = m(v)
            if not (R0 <= v < R1) or t != v:
                bank = 0xc0 | (t >> 16)
            if k == 'p3': out += bytes([t & 0xff, (t >> 8) & 0xff, 0xc0 | (t >> 16)])
            else: out += bytes([t & 0xff, (t >> 8) & 0xff, 0xc0 | (t >> 16), 0])
        for t in []: pass
    missing = [hex(v) for a, k, v in toks if k in ('p3', 'p4') and R0 <= v < R1 and v not in newaddr]
    if missing: raise SystemExit('punteros a mitad de instrucción: %s' % missing)
    d[DEST:DEST+len(out)] = out
    # tras el bloque, saltar de vuelta al original para lo que siga (no debería ejecutarse)
    import re
    for mm in re.finditer(rb'\x35\x37\x4a\x7e(..)\x35\x39\x4a\x7e\xdd\x00', bytes(d[:0x100000]), re.S):
        a = 0x1d0000 | mm.group(1)[0] | mm.group(1)[1] << 8
        if R0 <= a < R1:
            n = newaddr[a]; e = mm.start() + 4
            d[e:e+2] = bytes([n & 0xff, (n >> 8) & 0xff]); d[e+6] = 0xc0 | (n >> 16)
    return len(out)
