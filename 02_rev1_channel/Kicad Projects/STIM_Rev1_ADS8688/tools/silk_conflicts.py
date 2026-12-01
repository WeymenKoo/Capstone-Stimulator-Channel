"""conflicts.py geo.pkl : hard conflicts of every visible silk text (other text, silk graphic, mask opening, edge) and soft (over another part's courtyard)."""
import pickle,sys,collections
from shapely.strtree import STRtree
G=pickle.load(open(sys.argv[1],'rb')); TX=[t for t in G['TX'] if not t['hidden']]
CLR=0.10; EDGE_IN=G['EDGE'].buffer(-0.5)
def check(G,TX,verbose=False):
    out={}
    for side in('F','B'):
        tx=[t for t in TX if t['side']==side]
        mk=G['MK'][side]; sg=G['SG'][side]
        tm=STRtree([g for _,g in mk]); ts=STRtree([g for _,g in sg]); tt=STRtree([t['box'] for t in tx])
        crt=[(r,d['crt']) for r,d in G['FP'].items() if d['crt'] is not None] if side=='F' else []
        tc=STRtree([c for _,c in crt]) if crt else None
        for i,t in enumerate(tx):
            b=t['box']; bb=b.buffer(CLR); hard=[]; soft=[]
            for j in tm.query(bb):
                if mk[j][1].intersects(bb): hard.append('pad '+mk[j][0])
            for j in ts.query(bb):
                if sg[j][1].intersects(bb): hard.append('silk '+sg[j][0])
            for j in tt.query(bb):
                if j!=i and tx[j]['box'].intersects(bb): hard.append('text '+tx[j]['owner'])
            if not EDGE_IN.contains(b): hard.append('edge')
            if tc is not None:
                for j in tc.query(b):
                    if crt[j][0]!=t['owner'] and crt[j][1].intersection(b).area>0.05*b.area: soft.append('crt '+crt[j][0])
            out[(t['owner'],t['kind'],t['text'])]=(sorted(set(hard)),sorted(set(soft)))
    return out
if __name__=='__main__':
    R=check(G,TX)
    hard={k:v for k,v in R.items() if v[0]}; soft={k:v for k,v in R.items() if not v[0] and v[1]}
    print('visible',len(R),'hard conflicts',len(hard),'soft only (over another courtyard)',len(soft))
    print('hard by movable:',collections.Counter(k[1]=='Reference' for k in hard))
    for k,v in sorted(hard.items()): print(' H',k[0],k[1][:10],repr(k[2][:20]),v[0][:6])
    for k,v in sorted(soft.items()): print(' S',k[0],repr(k[2][:20]),v[1][:4])
