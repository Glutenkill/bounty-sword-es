import sys; sys.path.insert(0,'/home/claude/tools')
from bsfont import glyph
from PIL import Image, ImageDraw, ImageFont
def sheet(d,codes,out,cols=16,z=4):
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11) if True else None
    cw,ch=8*z+30,16*z+4
    rows=(len(codes)+cols-1)//cols
    im=Image.new('RGB',(cols*cw,rows*ch),(255,255,255)); dr=ImageDraw.Draw(im)
    pal={0:(255,255,255),1:(150,150,150),2:(255,255,255),3:(0,0,0)}
    for i,c in enumerate(codes):
        x0=(i%cols)*cw; y0=(i//cols)*ch
        dr.text((x0,y0+2),'%03x'%c,(200,0,0),font=f)
        g=glyph(d,c)
        for y,r in enumerate(g):
            for x,v in enumerate(r):
                dr.rectangle([x0+28+x*z,y0+y*z,x0+28+x*z+z-1,y0+y*z+z-1],fill=pal[v])
    im.save(out)
