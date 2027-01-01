"""Nombres de unidades (tabla de unidades 0x40000-0x48000): traducción in situ en cada aparición."""
import sys, struct
sys.path.insert(0, '/home/claude/tools')
from bstable import dec_word
U = {'連邦兵':'Federal','竜騎士団':'Cab. dragón','降下新兵':'Paracaidista','悪霊':'Espectro','黄道十二神':'Doce dioses',
'テティス':'Thetis','盗賊のボス':'Jefe bandido','少年':'Chico','村人':'Aldeano','盗賊':'Bandido','ジジイ':'Viejo',
'村むすめ':'Aldeana','老人':'Anciano','大賢者':'Gran sabio','ナイト':'Caballero','使い':'Enviado','守備隊長':'Jefe guardia',
'バアさん':'Abuela','ミランダ':'Miranda','むすめ':'Chica','小隊長':'Sargento','分隊長':'Cabo','中隊長':'Capitán',
'ダニエル':'Daniel','重葬騎士':'Cab. pesado','空挺部隊長':'Jefe aéreo','ラグガドル':'Raggadol','エレボス':'Érebo',
'ニュクス':'Nix','長老':'Patriarca','巨人部隊長':'Jefe gigante','狙撃隊長':'Jefe tirador','パラディン':'Paladín',
'しかいせん':'Shikaisen','マクベス':'Macbeth','商人':'Mercader','子供':'Niño','ロブン':'Robun','おばあさん':'Abuela',
'ファウスト':'Fausto','オヤジ':'Tío','山男':'Montañés','村長':'Alcalde','ジイさん':'Abuelo','敗残兵':'Desertor',
'海兵隊長':'Jefe marine','火賢者':'Sabio fuego','水賢者':'Sabio agua','土賢者':'Sabio tierra','風賢者':'Sabio viento',
'空将':'Jefe aéreo','シュタイア':'Steyr','魔導将軍':'General mago','魔導部隊長':'Jefe magos','ツキカゲ':'Tsukikage',
'ノルン':'Norn','反乱兵':'Rebelde','アテナ':'Atenea','少女':'Niña','リュウビ':'Ryubi'}
def patch(d, encode, packer):
    n = 0
    for al in (0, 1):
        o = 0x40000 + al
        while o < 0x48000:
            for ja, es in sorted(U.items(), key=lambda x: -len(x[0])):
                k = len(ja)
                if ''.join(dec_word(struct.unpack_from('<H', d, o + 2*i)[0]) if struct.unpack_from('<H', d, o + 2*i)[0] < 0x600 else '?' for i in range(k)) == ja \
                   and struct.unpack_from('<H', d, o + 2*k)[0] == 0:
                    z = 0
                    while z < 4 and struct.unpack_from('<H', d, o + 2*(k+z))[0] == 0: z += 1
                    cap = k + z
                    ws = encode(es)
                    if len(ws) > cap:
                        s = es + (' ' if len(es) % 2 else '')
                        s = s[:cap*2]
                        ws = [0 if s[i:i+2] == '  ' else packer.pair(s[i], s[i+1]) for i in range(0, len(s), 2)]
                    ws += [0] * (cap - len(ws))
                    for i, w in enumerate(ws): struct.pack_into('<H', d, o + 2*i, w)
                    n += 1; o += 2*k - 2; break
            o += 2
    return n
