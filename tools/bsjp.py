"""Textos sueltos localizados por dirección (inventario tomado de las notas de la traducción inglesa de mtlgames).
jp_runs.json: {id: jp}. es/sueltos.txt: 'ID|trozo1|trozo2…' (un trozo por cada tramo de texto del japonés, entre códigos).
Cada trozo se escribe en el hueco de su tramo (letra normal si cabe; si no, estrecha) y se rellena con espacios."""
import re, json, struct, sys
sys.path.insert(0, '/home/claude/tools')
TOK = re.compile(r'\{([^}]*)\}|\[([0-9A-Fa-f]{4})\]|(.)', re.S)
def runs(jp):
    out = []; cur = None; pos = 0
    for m in TOK.finditer(jp):
        if m.group(1) is not None:
            n = 1 + max(0, m.group(1).count(':'))
            if m.group(1).startswith('FF2') and len(m.group(1).split(':')[-1]) == 6:   # argumentos de 3 bytes
                n = None
            if cur: out.append(cur); cur = None
            if n is None: return None
            pos += n
        elif m.group(2) is not None:
            if cur: out.append(cur); cur = None
            pos += 1
        else:
            if cur is None: cur = [pos, 0]
            cur[1] += 1; pos += 1
    if cur: out.append(cur)
    return out
LEARN = {'04174C','041774','04179E','0417C8','0417F0','04181E'}
def patch(d, encode, packer, jsonpath, tpath):
    J = json.load(open(jsonpath, encoding='utf-8'))
    errs = []; n = 0
    for line in open(tpath, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line or line.startswith('#'): continue
        parts = line.split('|'); idd = parts[0]; es = parts[1:]
        if idd in LEARN:   # mensajes 'X aprendida': FF26 + 3 argumentos, luego 0036 [texto] 0037
            ws0 = [struct.unpack_from('<H', d, int(idd, 16)+2*i)[0] for i in range(60)]
            assert ws0[0] == 0xff26 and ws0[4] == 0x36, idd
            e = ws0.index(0x37); L = e - 5; t = es[0]
            s2 = t + (' ' if len(t) % 2 else '')
            if len(s2)//2 > L: errs.append((idd, 'largo', t, L)); continue
            ws = [0 if s2[i:i+2] == '  ' else packer.pair(s2[i], s2[i+1]) for i in range(0, len(s2), 2)]
            ws += [0]*(L - len(ws))
            for i, w in enumerate(ws): struct.pack_into('<H', d, int(idd, 16) + 2*(5+i), w)
            n += 1; continue
        r = runs(J[idd])
        if r is None or len(r) != len(es): errs.append((idd, 'tramos', None if r is None else len(r), len(es))); continue
        base = int(idd, 16)
        for (p, L), t in zip(r, es):
            if t == '=': continue
            m = re.match(r'^%(\d+):(.*)$', t)
            if m: L = int(m.group(1)); t = m.group(2)
            ws = None
            if not t.startswith('!'):
                try:
                    ws = encode(t)
                    if len(ws) > L or any(w >= 0x600 for w in ws): ws = None
                except Exception: ws = None
            t = t.lstrip('!')
            if ws is None:
                s = t + (' ' if len(t) % 2 else '')
                if len(s)//2 > L: errs.append((idd, 'largo', t, L)); continue
                ws = [0 if s[i:i+2] == '  ' else packer.pair(s[i], s[i+1]) for i in range(0, len(s), 2)]
            ws += [0]*(L - len(ws))
            for i, w in enumerate(ws): struct.pack_into('<H', d, base + 2*(p+i), w)
        n += 1
    return n, errs
