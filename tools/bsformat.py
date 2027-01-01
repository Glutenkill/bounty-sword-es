"""Formato de trabajo para traducir Bounty Sword.

Volcado (dump) y archivo de traducción usan bloques:
@0x24fabe
>Thetis            (cambio de hablante: <SPK> + nombre a 6 caracteres; >{ff1f} etc. para códigos)
¡<NAME>!          (cada línea = un cuadro de diálogo 「...」; se corta solo a 20 columnas y 3 líneas)
=Texto            (narración sin 「」)
!<NEXT>           (línea cruda: se copia tal cual + salto)
Cuadros del mismo hablante se separan con <NEXT> automáticamente.
"""
import re, json, sys
sys.path.insert(0, '/home/claude/tools')
W = 20      # columnas por línea (incluye 「 y 」)
LINES = 3   # líneas por cuadro
CONT = ''   # sangría de líneas de continuación (el japonés no sangra)

def vlen(s):
    s = re.sub(r'<NAME>', 'XXXXXX', s)
    s = s.replace('{ff2b}', 'XX')
    s = re.sub(r'\{ff[0-9a-f]{2}\}', '', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = re.sub(r'\{[0-9a-f]+\}', 'X', s)
    return len(s)

def wrap_words(text, first_prefix, cont_prefix, closing):
    words = [w for w in text.split(' ') if w != '']
    lines = []; cur = first_prefix; empty = True
    for w in words:
        cand = cur + w if empty else cur + ' ' + w
        empty = False
        if vlen(cand) <= W: cur = cand
        else:
            lines.append(cur); cur = cont_prefix + w
            if vlen(cur) > W: raise ValueError('palabra demasiado larga: %r' % w)
    if vlen(cur + closing) <= W: lines.append(cur + closing)
    else: lines.append(cur); lines.append(cont_prefix + closing)
    return lines

def box_lines(utt, bracket=True):
    m = re.match(r'^((?:\{ff[0-9a-f]{2}\})+)', utt)
    pre = m.group(1) if m else ''
    utt = utt[len(pre):]
    if bracket:
        ls = wrap_words(utt, '「', CONT, '」')
    else:
        ls = wrap_words(utt, '', '', '')
    ls[0] = pre + ls[0]
    return ls

def build_msg(block_lines):
    out = []; first_box_of_speaker = True
    for ln in block_lines:
        if ln.startswith('>'):
            name = ln[1:]
            if name.startswith('{'): out.append('<SPK>' + name + '\n')
            else:
                if vlen(name) > 6: raise ValueError('nombre largo: ' + name)
                out.append('<SPK>' + name + '{0}' * (6 - vlen(name)) + '\n')
            first_box_of_speaker = True; continue
        if ln.startswith('^'):
            out.append('\n'.join(box_lines(ln[1:], True)) + '\n'); continue
        if ln == '!':
            out.append('\n'); continue
        if ln.startswith('~'):
            out.append('\n'.join(wrap_words(ln[1:], '', '', '')) + '\n'); continue
        if ln.startswith('!'):
            if vlen(ln[1:]) > W: raise ValueError('línea cruda larga (%d): %r' % (vlen(ln[1:]), ln))
            out.append(ln[1:] + '\n'); continue
        bracket = not ln.startswith('=')
        utt = ln if bracket else ln[1:]
        ls = box_lines(utt, bracket)
        boxes = [ls[i:i+LINES] for i in range(0, len(ls), LINES)]
        for b in boxes:
            if not first_box_of_speaker: out.append('<NEXT>\n')
            out.append('\n'.join(b) + '\n'); first_box_of_speaker = False
    return ''.join(out)

def parse_file(path):
    msgs = {}; cur = None
    for raw in open(path, encoding='utf-8').read().split('\n'):
        if raw.startswith('@'):
            cur = raw[1:].strip(); msgs[cur] = []; continue
        if cur is None or raw.strip() == '' or raw.startswith('#'): continue
        msgs[cur].append(raw.rstrip())
    return msgs

# ------- volcado japonés -------
def dump_ja(msg_ja):
    """Convierte texto japonés decodificado a la vista por bloques."""
    out = []
    t = msg_ja.replace('　', ' ')
    for chunk in t.split('\n'):
        out.append(chunk)
    s = '\n'.join(out)
    s = s.replace('<N1><N2><N3><N4><N5><N6>', '<NAME>')
    s = re.sub(r'<SPK>([^\n]*)', lambda m: '>' + m.group(1).strip(), s)
    s = s.replace('<NEXT>\n', '')
    # unir líneas de un mismo cuadro
    s = re.sub(r'\n (?=\S)', '', s)
    return s

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'dump':
        M = json.load(open(sys.argv[2])); a, b = int(sys.argv[3]), int(sys.argv[4])
        for m in M[a:b]:
            print('@' + m['addr']); print(dump_ja(m['ja']).strip()); print()
    elif cmd == 'build':
        # build script_es.json desde archivos de traducción
        M = json.load(open(sys.argv[2])); out = {m['addr']: dict(m) for m in M}
        for path in sys.argv[4:]:
            for addr, lines in parse_file(path).items():
                try: out[addr]['es'] = build_msg(lines)
                except Exception as ex: print('ERROR', path, addr, ex)
        tm = {}
        for v in out.values():
            if v.get('es'): tm.setdefault(v['ja'], v['es'])
        filled = 0
        for v in out.values():
            if not v.get('es') and v['ja'] in tm: v['es'] = tm[v['ja']]; filled += 1
        print('rellenados por memoria:', filled)
        json.dump(list(out.values()), open(sys.argv[3], 'w'), ensure_ascii=False, indent=0)
        print(sum(1 for v in out.values() if v.get('es')), 'mensajes traducidos de', len(out))

def todo(script_ja, es_files, n, out):
    import glob
    M = json.load(open(script_ja)); done = set(); tmja = set()
    for path in es_files:
        for addr in parse_file(path): done.add(addr)
    for m in M:
        if m['addr'] in done: tmja.add(m['ja'])
    junk = lambda t: sum(t.count(c) for c in '叢奨想収車') > 10
    k = 0
    with open(out, 'w') as f:
        for m in M:
            if m['addr'] in done or m['ja'] in tmja or junk(m['ja']): continue
            f.write('@' + m['addr'] + '\n' + dump_ja(m['ja']).strip() + '\n\n'); k += 1
            tmja.add(m['ja'])
            if k >= n: break
    rest = sum(1 for m in M if m['addr'] not in done and m['ja'] not in tmja and not junk(m['ja']))
    print('volcados', k, 'pendientes después:', rest)
