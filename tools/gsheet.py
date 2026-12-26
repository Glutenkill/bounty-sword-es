from PIL import Image
def sheet(tl,path,cols=32,sc=2):
    rows=(len(tl)+cols-1)//cols; im=Image.new('L',(cols*8,rows*8))
    for k,t in enumerate(tl):
        for r in range(8):
            for i in range(8):
                c=0
                for pl in range(4):
                    if t[(pl//2)*16+r*2+(pl%2)]&(0x80>>i): c|=1<<pl
                im.putpixel(((k%cols)*8+i,(k//cols)*8+r),c*17)
    im.resize((cols*8*sc,rows*8*sc),0).save(path)
