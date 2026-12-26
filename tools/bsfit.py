"""Regla de no pasarse: cada mensaje en castellano no puede usar más cuadros que el japonés.
python3 bsfit.py dump N   -> vuelca los N siguientes mensajes que se pasan en /home/claude/bs/fit/todo.txt
python3 bsfit.py apply fichero -> sustituye esos mensajes en es/b*.txt (formato @addr) y valida"""
import sys, glob, json, re
sys.path.insert(0, '/home/claude/tools')
import bsformat as F
ES = '/home/claude/bs/es/b*.txt'
JA = {m['addr']: m for m in json.load(open('/home/claude/bs/script_ja.json'))}
def boxes_ja(t):
    out = []
    for seg in t.split('<NEXT>'):
        for part in seg.split('<SPK>'):
            pass
    return t
def check(a, ls):
    es = F.build_msg(ls)
    return es.count('<NEXT>') <= JA[a]['ja'].count('<NEXT>')
def bad_list():
    r = []
    for f in sorted(glob.glob(ES)):
        for a, ls in F.parse_file(f).items():
            try: ok = check(a, ls)
            except ValueError: ok = False
            if not ok: r.append((f, a, ls))
    return r
def dump(n):
    b = bad_list(); out = ['# quedan %d' % len(b)]
    for f, a, ls in b[:n]:
        segs = [x.count('<NEXT>') + 1 for x in JA[a]['ja'].split('<SPK>')[1:]] or [JA[a]['ja'].count('<NEXT>') + 1]
        out.append('@' + a); out.append('#' + ','.join(map(str, segs)))
        out += ls; out.append('')
    import os; os.makedirs('/home/claude/bs/fit', exist_ok=True)
    open('/home/claude/bs/fit/todo.txt', 'w').write('\n'.join(out))
def apply(path):
    new = F.parse_file(path); err = []
    for a, ls in new.items():
        try:
            if not check(a, ls): err.append((a, F.build_msg(ls).count('<NEXT>'), JA[a]['ja'].count('<NEXT>')))
        except ValueError as e: err.append((a, str(e)))
    for f in sorted(glob.glob(ES)):
        src = open(f, encoding='utf-8').read().split('\n'); res = []; i = 0
        while i < len(src):
            l = src[i]
            if l.startswith('@') and l[1:].strip() in new:
                a = l[1:].strip(); res.append(l); res += new[a]; res.append('')
                i += 1
                while i < len(src) and not src[i].startswith('@'): i += 1
                continue
            res.append(l); i += 1
        open(f, 'w', encoding='utf-8').write('\n'.join(res))
    print('aplicados', len(new), 'errores', err)
if __name__ == '__main__':
    if sys.argv[1] == 'dump': dump(int(sys.argv[2]))
    else: apply(sys.argv[2])
