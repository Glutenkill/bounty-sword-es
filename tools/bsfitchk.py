import sys; sys.path.insert(0,'/home/claude/tools')
import bsformat as F, bsfit
for a, ls in F.parse_file(sys.argv[1]).items():
    for l in ls:
        if l[0] in '>!~^': continue
        br = not l.startswith('=')
        try: n = len(F.box_lines(l if br else l[1:], br))
        except ValueError as e: n = 99
        if n > 3: print(a, n, l)
    try:
        if not bsfit.check(a, ls): print(a, 'CUADROS', F.build_msg(ls).count('<NEXT>'), bsfit.JA[a]['ja'].count('<NEXT>'))
    except ValueError as e: print(a, e)
