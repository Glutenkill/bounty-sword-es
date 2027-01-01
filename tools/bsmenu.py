"""Menús de longitud fija. Formato de menus_es.txt:
  ADDR ja1=es1 | ja2=es2 ...   (ADDR hex del primer carácter; los trozos van seguidos)
  ja: texto japonés decodificado (los desconocidos como [3b6]); es: castellano.
  Si el castellano cabe con la fuente normal se usa esa; si no, letras estrechas (2 por carácter).
  Prefijo '!' en es fuerza estrecha; '+N' tras ja amplía el campo con N palabras vacías (0) que le siguen."""
import sys, struct, re
sys.path.insert(0, '/home/claude/tools')
from bstable import dec_word
import narrowfont as NF
import bsfont
def tok(ja):
    return re.findall(r'\[[0-9a-f]+\]|.', ja)
def dw(w):
    t = dec_word(w) if 0 < w < 0x600 else '[%x]' % w
    if t.startswith('{'): t = '[%x]' % w
    return t
class Packer:
    def __init__(self, d, pool):
        self.d = d; self.pool = list(pool); self.cache = {}
    def pair(self, a, b):
        k = a + b
        if k not in self.cache:
            c = self.pool.pop()
            bsfont.put(self.d, c, NF.pair_rows(a, None if b == ' ' and a == ' ' else b))
            self.cache[k] = c
        return self.cache[k]
def apply(d, path, encode, pool):
    pk = Packer(d, pool); errs = []; last = 0
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line.strip() or line.startswith('#'): continue
        addr, rest = line.split(' ', 1)
        if addr.startswith('*'):
            a0, a1 = [int(x, 16) for x in addr[1:].split('-')]
            ja, es = rest.split('=', 1); t = tok(ja); o = a0
            while o < a1:
                if [dw(struct.unpack_from('<H', d, o + 2*i)[0]) for i in range(len(t))] == t:
                    force = es.startswith('!'); e2 = es.lstrip('!'); ws = None
                    if not force:
                        try:
                            ws = encode(e2)
                            if len(ws) > len(t) or any(w >= 0x600 for w in ws): ws = None
                        except Exception: ws = None
                    if ws is None:
                        q = e2 + (' ' if len(e2) % 2 else '')
                        ws = [0 if q[i:i+2] == '  ' else pk.pair(q[i], q[i+1]) for i in range(0, len(q), 2)]
                    if len(ws) <= len(t):
                        ws += [0] * (len(t) - len(ws))
                        for i, w in enumerate(ws): struct.pack_into('<H', d, o + 2*i, w)
                        o += 2*len(t); continue
                o += 1
            continue
        if addr.startswith('?'):
            o = last if addr == '?>' else int(addr[1:], 16); ja0 = re.sub(r'\+\d+$', '', rest.split(' | ')[0].split('=', 1)[0]); t0 = tok(ja0)
            while [dw(struct.unpack_from('<H', d, o + 2*i)[0]) for i in range(len(t0))] != t0:
                o += 1
                if o > len(d) - 64: break
        else: o = int(addr, 16)
        for piece in rest.split(' | '):
            ja, es = piece.split('=', 1)
            extra = 0
            m = re.match(r'^(.*)\+(\d+)$', ja)
            if m: ja, extra = m.group(1), int(m.group(2))
            t = tok(ja); got = [dw(struct.unpack_from('<H', d, o + 2*i)[0]) for i in range(len(t))]
            if got != t: errs.append((hex(o), ja, ''.join(got))); break
            n = len(t) + extra
            force = es.startswith('!'); es = es.lstrip('!')
            ws = None
            if not force:
                try:
                    ws = encode(es)
                    if len(ws) > n or any(w >= 0x600 for w in ws): ws = None
                except Exception: ws = None
            if ws is None:
                s = es + (' ' if len(es) % 2 else '')
                if len(s) // 2 > n: errs.append((hex(o), ja, 'largo: ' + es)); o += 2*(len(t)); continue
                ws = [0 if s[i:i+2] == '  ' else pk.pair(s[i], s[i+1]) for i in range(0, len(s), 2)]
            ws = ws + [0] * (n - len(ws))
            for i, w in enumerate(ws): struct.pack_into('<H', d, o + 2*i, w)
            o += 2 * n
        last = o
    import bsunits; print('unidades', bsunits.patch(d, encode, pk))
    import bscells; print('celdas', bscells.patch(d, pk, '/home/claude/bs/es/celdas.txt'))
    import bsjp; print('sueltos', bsjp.patch(d, encode, pk, '/home/claude/bs/jp_runs.json', '/home/claude/bs/es/sueltos.txt'))
    return errs, len(pk.cache)
