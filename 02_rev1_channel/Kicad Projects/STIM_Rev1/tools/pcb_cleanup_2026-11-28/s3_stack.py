"""S3a: 4 -> 6 layer conversion and rail pours.
L1 F / L2 In1 GND+guard / L3 In2 +3V3_FPGA, +3V3, +9V (+12V spine) / L4 In3 VBAT, +5V, -9V (-12V spine) / L5 In4 GND+guard / L6 B
usage: s3_stack.py in.kicad_pcb out.kicad_pcb"""
import sys,uuid,copy
from pcbio import *
from kb import fm
SRC,DST=sys.argv[1:3]; T,tail=load(SRC); fl=float; U=lambda:q(str(uuid.uuid4()))
# ---- layers
L=kid(T,'layers')
L[:]=[x for x in L if not(isinstance(x,list) and len(x)>1 and str(x[1]).strip('"') in('In1.Cu','In2.Cu'))]
L[2:2]=[['4',q('In1.Cu'),'power',q('GND')],['6',q('In2.Cu'),'power',q('PWR_POS')],['8',q('In3.Cu'),'power',q('PWR_NEG')],['10',q('In4.Cu'),'power',q('GND2')]]
# ---- stackup: JLC 6L 1.6 mm, 1 oz outer / 0.5 oz inner, 7628 prepreg (check against the JLC stackup picked at order time)
st=kid(kid(T,'setup'),'stackup')
keep_top=[x for x in st[1:] if isinstance(x,list) and x[0]=='layer' and str(x[1]).strip('"') in('F.SilkS','F.Paste','F.Mask')]
keep_bot=[x for x in st[1:] if isinstance(x,list) and x[0]=='layer' and str(x[1]).strip('"') in('B.Mask','B.Paste','B.SilkS')]
rest=[x for x in st[1:] if not(isinstance(x,list) and x[0]=='layer')]
cu=lambda n,t:['layer',q(n),['type',q('copper')],['thickness',t]]
di=lambda k,typ,t,mat,er:['layer',q('dielectric %d'%k),['type',q(typ)],['thickness',t],['material',q(mat)],['epsilon_r',er],['loss_tangent','0.02']]
mid=[cu('F.Cu','0.035'),di(1,'prepreg','0.2104','FR4 7628','4.4'),cu('In1.Cu','0.0152'),di(2,'core','0.4','FR4','4.6'),cu('In2.Cu','0.0152'),
     di(3,'prepreg','0.2104','FR4 7628','4.4'),cu('In3.Cu','0.0152'),di(4,'core','0.4','FR4','4.6'),cu('In4.Cu','0.0152'),
     di(5,'prepreg','0.2104','FR4 7628','4.4'),cu('B.Cu','0.035')]
st[1:]=keep_top+mid+keep_bot+rest
kid(kid(T,'general'),'thickness')[1]='1.6012'
tb=kid(T,'title_block')
for c in kids(tb,'comment'):
    if c[1]=='1': c[2]=q('JLCPCB 6-layer, 1.6 mm FR4 7628, 1 oz outer / 0.5 oz inner, HASL lead-free, green mask')
    if c[1]=='2': c[2]=q('L1 sig / L2 GND+guard / L3 +3V3_FPGA,+3V3,+9V,+12V / L4 VBAT,+5V,-9V,-12V / L5 GND+guard / L6 sig')
# ---- footprint-level rule areas (mounting holes) on all copper
for f in kids(T,'footprint'):
    for z in kids(f,'zone'):
        ly=kid(z,'layers')
        if ly and 'In1.Cu' in [str(l).strip('"') for l in ly[1:]]: ly[1:]=[q(x) for x in('F.Cu','B.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu')]
# ---- existing zones
GU=[]
for z in kids(T,'zone'):
    nm=kid(z,'name'); nm=str(nm[1]).strip('"') if nm else ''
    ly=kid(z,'layers')
    if nm in('GND_FPGA_L2_L3','ISO_GND_L2_L3'): ly[1:]=[q('In1.Cu'),q('In4.Cu')]; kid(z,'name')[1]=q(nm.replace('L2_L3','L2_L5'))
    if nm=='ISOLATION_BARRIER': ly[1:]=[q(x) for x in('F.Cu','B.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu')]
    if nm.startswith('GUARD_') and nm.endswith('_In2'): kid(z,'layer')[1]=q('In4.Cu'); kid(z,'name')[1]=q(nm[:-3]+'In4')
    if nm.startswith('GUARD_') and nm.endswith('_In1'): GU.append((nm,[(fl(p[1]),fl(p[2])) for p in kids(kid(kid(z,'polygon'),'pts'),'xy')]))
    for fp in kids(z,'filled_polygon'): z.remove(fp)
P=lambda pts:['polygon',['pts']+[['xy',fm(x),fm(y)] for x,y in pts]]
# rule areas: no rail pour under the floating pump (L3, L4)
for nm,pts in GU:
    T.append(['zone',['layers',q('In2.Cu'),q('In3.Cu')],['uuid',U()],['name',q(nm.replace('GUARD','NORAIL').replace('_In1',''))],['hatch','edge','0.5'],
      ['connect_pads',['clearance','0']],['min_thickness','0.25'],
      ['keepout',['tracks','not_allowed'],['vias','allowed'],['pads','allowed'],['copperpour','not_allowed'],['footprints','allowed']],
      ['placement',['enabled','no'],['sheetname','""']],['fill',['thermal_gap','0.5'],['thermal_bridge_width','0.5'],['island_removal_mode','0']],P(pts)])
def pour(net,layers,name,pts,prio,thermal=True):
    z=['zone',['net',q(net)],['net_name',q(net)],['layers']+[q(l) for l in layers],['uuid',U()],['name',q(name)],['hatch','edge','0.5']]
    if prio: z.append(['priority',str(prio)])
    z+=[['connect_pads','yes',['clearance','0.3']],['min_thickness','0.25'],['filled_areas_thickness','no'],
        ['fill','yes',['thermal_gap','0.3'],['thermal_bridge_width','0.4'],['island_removal_mode','1']],P(pts)]
    T.append(z)
R=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
LV=[(99.6,52.5),(133,52.5),(133,148),(118,148),(118,170),(99.6,170)]
CHR=[(133,52.5),(236.5,52.5),(236.5,170),(118,170),(118,148),(133,148)]
pour('ISO_GND',['In2.Cu','In3.Cu'],'ISO_GND_FILL_L3_L4',R(99.1,52.5,236.5,189.5),0)
pour('GND',['In2.Cu','In3.Cu'],'GND_FPGA_FILL_L3_L4',R(72.5,52.5,92.1,189.5),0)
pour('+3V3_FPGA',['In2.Cu'],'P3V3_FPGA_L3',R(72.5,86,91.6,144),2)
pour('VBAT',['In3.Cu'],'VBAT_L4',R(72.5,160,91.6,189.5),2)
pour('+3V3',['In2.Cu'],'P3V3_L3',LV,2); pour('+9V',['In2.Cu'],'P9V_L3',CHR,2)
pour('+5V',['In3.Cu'],'P5V_L4',LV,2);   pour('-9V',['In3.Cu'],'N9V_L4',CHR,2)
save(DST,T,tail); print('ok guards',len(GU))
