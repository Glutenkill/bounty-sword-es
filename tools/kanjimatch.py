import numpy as np, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0,'/home/claude/tools')
from bsfont import glyph
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def jis_kanji(levels=(1,2)):
    out=[]
    rows=range(0xB0,0xD0) if levels==(1,) else range(0xB0,0xF5)
    for r in rows:
        for c in range(0xA1,0xFF):
            try: ch=bytes([r,c]).decode('euc_jp')
            except: continue
            out.append(ch)
    return out
def render(ch,font,W=8,H=13):
    im=Image.new('L',(64,64),0); dr=ImageDraw.Draw(im); dr.text((4,4),ch,255,font=font)
    bb=im.getbbox()
    if not bb: return None
    im=im.crop(bb).resize((W,H),Image.BILINEAR)
    return np.asarray(im,dtype=np.float32)/255
def gl_arr(d,c):
    g=np.array(glyph(d,c)); ink=((g==3)*1.0+(g==1)*0.5)
    ys,xs=np.nonzero(ink)
    if len(ys)==0: return None
    ink=ink[ys.min():ys.max()+1, xs.min():xs.max()+1]
    im=Image.fromarray((ink*255).astype(np.uint8)).resize((8,13),Image.BILINEAR)
    return np.asarray(im,dtype=np.float32)/255
def prep(a):
    im=Image.fromarray((a*255).astype(np.uint8)).resize((16,26),Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.2))
    v=np.asarray(im,dtype=np.float32).ravel(); v=v-v.mean(); n=np.linalg.norm(v)
    return v/n if n else v
class Matcher:
    def __init__(self,chars=None):
        font=ImageFont.truetype(FONT,48,index=0)
        self.chars=[]; vs=[]
        for ch in (chars or jis_kanji()):
            r=render(ch,font)
            if r is None: continue
            self.chars.append(ch); vs.append(prep(r))
        self.M=np.stack(vs)
    def top(self,d,c,k=5):
        g=gl_arr(d,c)
        if g is None: return []
        s=self.M@prep(g); idx=np.argsort(-s)[:k]
        return [(self.chars[i],float(s[i])) for i in idx]
