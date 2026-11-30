"""S4a: reorder J3 (FPGA DIO) and J4 (ISO test header) pins so the FPGA-side and ISO-side fans are planar.
Isolator channels are untouched (fail-safe polarity per isolator stays as designed). Only connector stub labels change in
the schematic, and pad nets on J3/J4 in the PCB.
usage: s4_swap.py in.kicad_pcb out.kicad_pcb sheet.kicad_sch(in-place)"""
import sys,re
from pcbio import *
PCB,OUT,SCH=sys.argv[1:4]
F='/[2] Interface - FPGA J3 & SPI Isolator/'
J3={3:'ENABLE',4:'SPI_MOSI',5:'SPI_SCLK',6:'FAULT_N',7:'SPI_CS_ADC',8:'SPI_LDAC',9:'SPI_CS_DAC',10:'SPI_MISO',12:'SPI_CLR',11:'SPI_CS_ADC_B',13:'ADC_CONVST',15:'ADC_RST',17:'ADC_BUSY'}
J4={1:'ISO_ENABLE',2:'ISO_MOSI',3:'ISO_SCLK',4:'ISO_FAULT_N',5:'ISO_CS_ADC',6:'ISO_LDAC',7:'ISO_CS_DAC',8:'ISO_MISO',9:'ISO_CLR',10:'ISO_CS_ADC_B',11:'ISO_CONVST',12:'ISO_ADC_RST',13:'ISO_BUSY',14:'ISO_EN2'}
# ---- schematic
s=open(SCH).read()
exec(open('/tmp/schq.py').read().replace("open('interface-spi-isolator.kicad_sch').read()","s"))
def relabel(lid,X,Y,M):
    global s
    P={n:(X+px,Y-py) for n,px,py in pins(lid)}
    for n,new in M.items():
        x,y=P[str(n)]; tgt=None
        for w in onw(x,y):
            for c,d in((w[0],w[1]),(w[2],w[3])):
                for l in labels:
                    if abs(l[1]-c)<.01 and abs(l[2]-d)<.01: tgt=l
        assert tgt,(lid,n)
        pat=re.compile(r'(\t\(label ")%s("\s*\(at %s %s )'%(re.escape(tgt[0]),re.escape(fmt(tgt[1])),re.escape(fmt(tgt[2]))))
        s,k=pat.subn(r'\g<1>%s\g<2>'%new,s,count=1); assert k==1,(n,tgt)
def fmt(v): return ('%.4f'%v).rstrip('0').rstrip('.')
relabel('Conn_02x13_Odd_Even',67.31,119.38,J3); relabel('Conn_01x15',370.84,124.46,J4)
open(SCH,'w').write(s)
# ---- pcb pad nets
T,tail=load(PCB)
full={}
for f in kids(T,'footprint'):
    for p in kids(f,'pad'):
        n=kid(p,'net')
        if n: full[str(n[1]).strip('"').split('/')[-1]]=n[1]
for f in kids(T,'footprint'):
    r=fp_prop(f,'Reference')
    M={'J3':J3,'J4':J4}.get(r)
    if not M: continue
    for p in kids(f,'pad'):
        k=int(str(p[1]).strip('"'))
        if k in M:
            kid(p,'net')[1]=full[M[k]]
save(OUT,T,tail); print('ok')
