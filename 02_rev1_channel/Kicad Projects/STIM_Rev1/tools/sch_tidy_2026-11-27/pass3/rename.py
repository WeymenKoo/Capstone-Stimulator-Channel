"""Make port names and net labels agree.  Net names change, membership must not."""
import sys,re
from kb import *
D=sys.argv[1]
def edit(f,exact=None,regex=None,tp=None):
    t=parse(open(D+'/'+f).read()); cnt=[0]
    def sub(s):
        for a,b in (regex or []): s=re.sub(a,b,s)
        return s
    def go(n):
        for x in n:
            if not isinstance(x,list) or not x: continue
            if x[0] in('label','hierarchical_label','global_label') or (x[0]=='pin' and kid(x,'at') is not None and len(x)>2 and x[2] in('input','output','bidirectional','passive','tri_state')):
                if exact and str(x[1]) in exact: x[1]=rawq(exact[str(x[1])]); cnt[0]+=1
            elif x[0] in('text','text_box'):
                s=str(x[1]); s2=sub(s)
                if s2!=s: x[1]=rawq(s2); cnt[0]+=1
            elif x[0]=='property' and str(x[1])=='Note':
                s=str(x[2]); s2=sub(s)
                if s2!=s: x[2]=rawq(s2); cnt[0]+=1
            elif x[0]=='property' and str(x[1])=='Value' and tp and str(x[2]) in tp:
                x[2]=rawq(tp[str(x[2])]); cnt[0]+=1
            go(x)
    go(t); open(D+'/'+f,'w').write(dump(t)+'\n'); print(f,'edits',cnt[0])
G1=[(r'\bI_SENSE([1-4])\b',r'I_MON\1'),(r'\bISO_ENABLE\b','ISO_EN_CH1')]
IM={'I_SENSE%d'%i:'I_MON%d'%i for i in range(1,5)}
edit('STIM_Rev1.kicad_sch',{'ISO_ENABLE':'ISO_EN_CH1','CMD_IN':'DAC_CMD','EN':'ISO_EN_CH',**IM},G1)
edit('interface-spi-isolator.kicad_sch',{'ISO_ENABLE':'ISO_EN_CH1','ENABLE':'EN_CH1'},G1+[(r'(?<![A-Z_])ENABLE\b','EN_CH1')])
edit('interface-adc-readback.kicad_sch',IM,G1)
edit('interface-adc-frontend.kicad_sch',None,G1)
edit('channel.kicad_sch',{'CMD_IN':'DAC_CMD','EN':'ISO_EN_CH','ENABLE':'ISO_EN_CH','V_ELEC_DIV':'V_MON'},None)
edit('output-limiter-photomos.kicad_sch',{'ENABLE':'ISO_EN_CH','V_ELEC_DIV':'V_MON'},None,tp={'ENABLE':'ISO_EN_CH'})
