"""Extrae el guion de Bounty Sword: mensajes de la tabla principal de punteros (3 bytes, 0x26D772)."""
import struct, json, sys
sys.path.insert(0,'/home/claude/tools')
from bstable import dec_word
TABLE=0x26d772; COUNT=2333
def ptrs(d):
    return [((d[TABLE+3*i+2]-0xc0)<<16)|d[TABLE+3*i]|d[TABLE+3*i+1]<<8 for i in range(COUNT)]
def valid(w): return w<0x600 or 0xff00<=w<=0xff40 or w==0xffff
def extract(d):
    P=ptrs(d); S=sorted(set(P)); msgs={}
    for i,p in enumerate(S):
        lim=S[i+1] if i+1<len(S) else p+4000
        ws=[]; o=p
        while o<lim and o+1<len(d):
            w=d[o]|d[o+1]<<8
            if not valid(w): break
            ws.append(w); o+=2
        msgs[p]=ws
    return P,S,msgs
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read()
    P,S,msgs=extract(d)
    out=[]
    for p in S:
        ids=[i for i,x in enumerate(P) if x==p]
        out.append({'addr':hex(p),'ids':ids,'words':len(msgs[p]),'ja':''.join(dec_word(w) for w in msgs[p])})
    json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
    print(len(out), sum(o['words'] for o in out))
