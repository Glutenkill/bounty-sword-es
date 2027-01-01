"""Inserta el guion traducido en Bounty Sword (SFC).
- Amplía la ROM a 4 MB y escribe los mensajes en 0x300000+ (bancos F0-FF).
- Mantiene el orden original de los mensajes (el motor corta cada mensaje al ver <SPK> = FF15).
- Graba la fuente latina en huecos libres de la fuente original.
Uso: python3 bsinsert.py rom_jp.sfc script_es.json salida.sfc
"""
import sys, json, struct, re
sys.path.insert(0, '/home/claude/tools')
from bsextract import extract, TABLE, COUNT
from bsfont import put
from latinfont import rows16, G
from bstable import DEC
REV = {}
for _c, _ch in DEC.items():
    if len(_ch) == 1 and _ch not in REV and _c not in range(0xd1, 0xeb) and _c not in range(0xf0, 0x100): REV[_ch] = _c

LOWER = 'abcdefghijklmnop'
CODES = {}
for i, ch in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ'): CODES[ch] = 0xd1 + i
for i, ch in enumerate(LOWER): CODES[ch] = 0x100 + i
for ch, c in zip('qrstuvw', range(0x42, 0x49)): CODES[ch] = c
CODES.update({'x': 0x4d, 'y': 0x4e, 'z': 0x4f,
              'á': 0x50, 'é': 0x51, 'í': 0x52, 'ó': 0x54, 'ú': 0x56, 'ñ': 0x57, 'ü': 0x58,
              '¡': 0x59, '¿': 0x5a, 'Á': 0x5b, 'É': 0x5c, 'Í': 0x5d, 'Ó': 0x5e, 'Ú': 0x5f, 'Ñ': 0x6d,
              '.': 0x30, ',': 0x31, "'": 0x32, '"': 0x33, '-': 0x34, ';': 0x35, ':': 0x3a, '…': 0x3b,
              '!': 0x0a, '?': 0x09})
for i in range(10): CODES[str(i)] = 0xc0 + i
CODES.update({' ': 0x000, '「': 0x36, '」': 0x37, '『': 0x405, '』': 0x406, '(': 0x401, ')': 0x402,
              '‥': 0x400, '+': 0x3c, '=': 0x41, '%': 0x53, '&': 0x55, '/': 0x1e, '×': 0x3f,
              '♂': 0x49, '♀': 0x4a, '〜': 0x409, '・': 0x1a})
TAGS = {'SPK': 0xff15, 'NEXT': 0xff18, 'N1': 0xff19, 'N2': 0xff1a, 'N3': 0xff1b, 'N4': 0xff1c, 'N5': 0xff1d, 'N6': 0xff1e}
NAME = [0xff19, 0xff1a, 0xff1b, 0xff1c, 0xff1d, 0xff1e]

def encode(text):
    """Texto castellano -> lista de palabras de 16 bits.
    Admite: <SPK> <NEXT> <NAME> (nombre del jugador) <N1>.. {xxxx} (código crudo) y salto de línea = FFFF."""
    out = []; i = 0
    while i < len(text):
        ch = text[i]
        if ch == '\n': out.append(0xffff); i += 1; continue
        if ch == '<':
            j = text.index('>', i); tag = text[i+1:j]; i = j + 1
            if tag == 'NAME': out += NAME
            else: out.append(TAGS[tag])
            continue
        if ch == '{':
            j = text.index('}', i); out.append(int(text[i+1:j], 16)); i = j + 1; continue
        if ch not in CODES and ch in REV: out.append(REV[ch]); i += 1; continue
        if ch not in CODES: raise ValueError('carácter sin código: %r en %r' % (ch, text[:40]))
        out.append(CODES[ch]); i += 1
    return out

def write_font(d):
    for ch, c in CODES.items():
        if ch in G and (c >= 0x100 or c in range(0x30, 0x70) or 0xd1 <= c <= 0xea or c in (0x09, 0x0a)):
            put(d, c, rows16(ch))

def build(src, script, dst, only=None):
    d = bytearray(open(src, 'rb').read())
    P, S, msgs = extract(bytes(d))
    tr = {int(m['addr'], 16): m for m in json.load(open(script))} if script else {}
    if len(d) < 0x400000: d += b'\xff' * (0x400000 - len(d))
    write_font(d)
    write_portrait_names(d)
    write_char_names(d)
    write_name_entry(d)
    write_items(d)
    import bsdesc; print('desc', bsdesc.patch(d, encode))
    import bsmonths; bsmonths.patch(d, encode)
    import bstitle; print('titulo', bstitle.patch(d))
    import bsguard; bsguard.patch(d)
    import bschapter; bschapter.patch(d)
    import bsepisode; bsepisode.patch(d)
    import bslevelup; bslevelup.patch(d)
    import bsmenu, json as _j
    _e, _n = bsmenu.apply(d, '/home/claude/bs/es/menus.txt', encode, _j.load(open('/home/claude/bs/narrow_pool.json')))
    print('menus', _n, 'pares', _e)
    out = 0x300000; newaddr = {}
    for k, p in enumerate(S):
        m = tr.get(p)
        if m and m.get('es'):
            ws = encode(m['es'])
            orig = msgs[p]
            if 0xffff in orig:
                tail = orig[len(orig) - orig[::-1].index(0xffff):]
                if tail and 0xffff not in tail: ws = ws + tail
        else:
            ws = msgs[p]
        end = p + 2 * len(msgs[p])
        nxt = S[k+1] if k + 1 < len(S) else None
        newaddr[p] = out
        data = struct.pack('<%dH' % len(ws), *ws)
        if nxt != end:  # no contiguo: copiar lo que seguía en el original (hace de terminador)
            data += bytes(d[end:end+8])
        if out + len(data) > 0x400000: raise SystemExit('No cabe el texto')
        d[out:out+len(data)] = data; out += len(data)
    for i in range(COUNT):
        p = P[i]; n = newaddr[p]
        d[TABLE+3*i:TABLE+3*i+3] = bytes([n & 0xff, (n >> 8) & 0xff, 0xc0 | (n >> 16)])
    import bsintro; bsintro.patch(d, encode)
    fix_checksum(d)
    open(dst, 'wb').write(d)
    return out - 0x300000

def fix_checksum(d):
    s = sum(d) & 0xffff
    # la suma con cabecera de checksum provisional
    d[0xffdc:0xffe0] = b'\xff\xff\x00\x00'
    s = sum(d) & 0xffff
    d[0xffde:0xffe0] = struct.pack('<H', s); d[0xffdc:0xffde] = struct.pack('<H', s ^ 0xffff)


# ---- nombres de hablantes (tabla de retratos en 0x25D6B, entradas de 16 bytes: tipo, nombre x6, retrato) ----
PORTRAIT_TABLE = 0x25d6b; PORTRAIT_COUNT = 33
SPEAKERS = {
 'ソ―ド':'Sword','ロジャ―':'Roger','ミランダ':'Mirand','ロブン':'Robun','マウザ―':'Mauser','シュタイア':'Steyr',
 'ファウスト':'Fausto','アテナ':'Atenea','リュウビ':'Ryubi','ツキカゲ':'Tsuki','ル―ネ':'Rune','アジャックス':'Ajax',
 '賢者':'Sabio','ヘンメリ―':'Hammer','コルツ':'Colts','ハリス':'Harris','ダニエル':'Daniel','ノルン':'Norn',
 'マクベス':'Macbet','テティス':'Thetis','デトニクス':'Deton.','大賢者':'Magno','商人':'Merca.','情報屋':'Soplón',
 '男':'Hombre','店主':'Dueño','連邦兵':'Tropa','船乗り':'Marino','声':'Voz','村長':'Jefe','少女':'Chica',
 '黄道十二神':'Dioses',
}
def write_portrait_names(d):
    import struct as _s
    for k in range(PORTRAIT_COUNT):
        o = PORTRAIT_TABLE + 16 * k
        ws = list(_s.unpack_from('<8H', d, o))
        ja = ''.join(DEC.get(w, '?') for w in ws[1:7] if w != 0)
        if ja in SPEAKERS:
            new = encode(SPEAKERS[ja]); new += [0] * (6 - len(new))
            _s.pack_into('<6H', d, o + 2, *new)


# ---- nombres en los registros de personajes (6 caracteres, delante de la fecha "1994....") ----
CHARNAMES = dict(SPEAKERS)
CHARNAMES.update({'ダグ':'Dag','マイア':'Maia','ボリス':'Boris','シ―ナ':'Sina','ジン':'Jin','ズ―ル':'Zool',
 'ド―ン':'Dorn','レナ':'Rena','バロン':'Barón','ジ―ン':'Jean','ミカ':'Mika','ザムス':'Zamus','リ―ザ':'Liza',
 'ビ―ン':'Bean','ベン':'Ben','マクベス':'Macbet','ミランダ':'Mirand'})
def write_char_names(d):
    import re as _re, struct as _s
    n = 0
    for m in _re.finditer(rb'1994[0-9]{3}', bytes(d[:0x200000])):
        for back in (12, 13):
            o = m.start() - back
            ws = _s.unpack_from('<6H', d, o)
            ja = ''.join(DEC.get(w, '?') for w in ws if w)
            if ws[0] and ja in CHARNAMES:
                new = encode(CHARNAMES[ja]); new += [0] * (6 - len(new))
                _s.pack_into('<6H', d, o, *new); n += 1
    return n


# ---- pantalla de nombre: nombre por defecto y cuadrícula ----
def write_name_entry(d):
    import struct as _s
    new = encode('Sword'); new += [0] * (6 - len(new))
    _s.pack_into('<6H', d, 0x6ef1a, *new)
    o = 0x1c285  # lista de la página 1 (hiragana): 81 casillas
    assert _s.unpack_from('<H', d, o)[0] == 0x112, hex(_s.unpack_from('<H', d, o)[0])
    # 96 casillas; cada posición 16k+15 es un separador (0) que no se muestra
    vis = 'ABCDEFGHIJKLMNOPQRSTUVWXY' + 'abcdefghijklmnopqrstuvwxy' + 'ZzÑñ.áéíóúÁÉÍÓÚü¡¿!?,-\'&+' + '0123456789' + '     '
    vw = encode(vis); assert len(vw) == 90, len(vw)
    ws = []; k = 0
    for slot in range(96):
        if slot % 16 == 15: ws.append(0)
        else: ws.append(vw[k]); k += 1
    _s.pack_into('<96H', d, o, *ws)
    # etiquetas "英字" -> "AZ" y "終わり" -> "Fin" en las tres páginas
    for a, ja, es in ((0x1c34b, '英字', 'AZ'), (0x1c421, '英字', 'AZ')):
        if _s.unpack_from('<2H', d, a) == tuple(encode(ja)): _s.pack_into('<2H', d, a, *encode(es))
    raw = bytes(d[0x1c200:0x1c600]); pat = _s.pack('<3H', *encode('終わり'))
    i = raw.find(pat)
    while i >= 0:
        _s.pack_into('<3H', d, 0x1c200 + i, *encode('Fin')); i = raw.find(pat, i + 1)


# ---- nombres de objetos: 176 casillas de 10 caracteres en 0x1ADFEF ----
def write_items(d):
    import struct as _s
    for l in open('/home/claude/bs/items_es.txt', encoding='utf-8'):
        i, n = l.rstrip('\n').split(' ', 1)
        w = encode(n); assert len(w) <= 10, n
        _s.pack_into('<10H', d, 0x1adfef + 20 * int(i), *(w + [0] * (10 - len(w))))

if __name__ == '__main__':
    n = build(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None, sys.argv[3] if len(sys.argv) > 3 else 'out.sfc')
    print('texto escrito: %d bytes' % n)
