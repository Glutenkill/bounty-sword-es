import sys; sys.path.insert(0,'/home/claude/tools')
from bsfont import glyph
from PIL import Image, ImageDraw, ImageFont
def sheet(d,codes,out,cols=16,z=5):
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
    cw,ch=8*z+14,16*z+18
    rows=(len(codes)+cols-1)//cols
    im=Image.new('RGB',(cols*cw,rows*ch),(255,255,255)); dr=ImageDraw.Draw(im)
    pal={0:(255,255,255),1:(140,140,140),2:(255,255,255),3:(0,0,0)}
    for i,c in enumerate(codes):
        x0=(i%cols)*cw; y0=(i//cols)*ch
        dr.text((x0+2,y0),'%03x'%c,(220,0,0),font=f)
        g=glyph(d,c)
        for y,r in enumerate(g[2:15]):
            for x,v in enumerate(r):
                if v in (1,3): dr.rectangle([x0+4+x*z,y0+16+y*z,x0+4+x*z+z-1,y0+16+y*z+z-1],fill=pal[v])
        dr.rectangle([x0+cw-3,y0,x0+cw-2,y0+ch],fill=(230,230,255))
    im.save(out)
