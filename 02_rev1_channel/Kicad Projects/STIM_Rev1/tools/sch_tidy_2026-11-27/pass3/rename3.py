"""Pass 3 names: one enable net. Port name = net name = ISO_ENABLE everywhere; FPGA side back to ENABLE."""
import sys,re
from kb import *
D=sys.argv[1]
def edit(f,exact,regex=(),drop_pins=()):
    t=parse(open(D+'/'+f).read()); c=[0]
    def go(n):
        for x in list(n):
            if not isinstance(x,list) or not x: continue
            if x[0]=='sheet' and drop_pins:
                x[:]=[p for p in x if not(isinstance(p,list) and p[0]=='pin' and str(p[1]) in drop_pins)]
            if x[0] in('label','hierarchical_label') or (x[0]=='pin' and kid(x,'at') is not None and len(x)>2 and x[2] in('input','output','bidirectional','passive','tri_state')):
                if str(x[1]) in exact: x[1]=rawq(exact[str(x[1])]); c[0]+=1
            elif x[0] in('text','text_box') or (x[0]=='property' and str(x[1]) in('Note',)):
                i=1 if x[0]!='property' else 2; s=str(x[i]); s2=s
                for a,b in regex: s2=re.sub(a,b,s2)
                if s2!=s: x[i]=rawq(s2); c[0]+=1
            elif x[0]=='property' and str(x[1])=='Value' and str(x[2])=='ISO_EN_CH': x[2]=rawq('ISO_ENABLE'); c[0]+=1
            go(x)
    go(t); open(D+'/'+f,'w').write(dump(t)+'\n'); print(f,c[0])
edit('STIM_Rev1.kicad_sch',{'ISO_EN_CH':'ISO_ENABLE','ISO_EN_CH1':'ISO_ENABLE'},drop_pins=('ISO_EN_CH2','ISO_EN_CH3','ISO_EN_CH4'))
edit('channel.kicad_sch',{'ISO_EN_CH':'ISO_ENABLE'})
edit('output-limiter-photomos.kicad_sch',{'ISO_EN_CH':'ISO_ENABLE'})
edit('interface-spi-isolator.kicad_sch',{'ISO_EN_CH1':'ISO_ENABLE','EN_CH1':'ENABLE'},regex=[(r'\bISO_EN_CH1\b','ISO_ENABLE'),(r'(?<![A-Z_])EN_CH1\b','ENABLE')])
