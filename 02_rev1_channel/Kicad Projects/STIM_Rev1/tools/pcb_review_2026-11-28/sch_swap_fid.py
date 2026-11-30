"""sch_swap_fid.py <dir> [libdir] : (1) reverse the DAC / ADC channel order (hierarchical-label names only, geometry untouched);
(2) add STIM_Rev1:Fiducial + FID1..3 to the root sheet; (3) with libdir, add the symbol and footprint to the project library."""
import sys,re,uuid,os
D=sys.argv[1]; LIB=sys.argv[2] if len(sys.argv)>2 else None
NS=uuid.UUID('6a0b3f0e-63aa-4c1e-9a55-0f1d63f1d063'); U=lambda s:str(uuid.uuid5(NS,s))
def relabel(fn,table,notes):
    t=open(f'{D}/{fn}').read(); n=0
    def rep(m):
        nonlocal n; key=(m.group(1),m.group(4))
        if key in table: n+=1; return m.group(0).replace('"%s"'%m.group(1),'"%s"'%table[key],1)
        return m.group(0)
    t2=re.sub(r'\(hierarchical_label "([^"]+)"(\s*\(shape \w+\))\s*\(at ([\d.]+) ([\d.]+) ',rep,t)
    assert n==len(table),(fn,n,len(table))
    for a,b in notes: assert t2.count(a)==1,(fn,a); t2=t2.replace(a,b)
    open(f'{D}/{fn}','w').write(t2); print(fn,'labels renamed',n,'notes',len(notes))
relabel('interface-dac-command.kicad_sch',{('DAC_CMD1','91.44'):'DAC_CMD4',('DAC_CMD2','93.98'):'DAC_CMD3',('DAC_CMD3','96.52'):'DAC_CMD2',('DAC_CMD4','99.06'):'DAC_CMD1'},
 [('OUT0-3 = DAC_CMD1-4 (+/-5 V = +/-5 mA).','OUT0-3 = DAC_CMD4-1, so OUT3 = CH1 ... OUT0 = CH4 (order reversed to uncross the layout; +/-5 V = +/-5 mA).')])
relabel('interface-adc-readback.kicad_sch',{('I_MON1','71.12'):'I_MON4',('V_ELEC1_MON','73.66'):'V_ELEC4_MON',('I_MON2','76.2'):'I_MON3',('V_ELEC2_MON','78.74'):'V_ELEC3_MON',
  ('I_MON3','81.28'):'I_MON2',('V_ELEC3_MON','83.82'):'V_ELEC2_MON',('I_MON4','86.36'):'I_MON1',('V_ELEC4_MON','88.9'):'V_ELEC1_MON',
  ('I_RET_SENSE','165.1'):'V_ISO5_MON',('V_RAILP_MON','167.64'):'V_RAILN_MON',('V_RAILN_MON','170.18'):'V_RAILP_MON',('V_ISO5_MON','172.72'):'I_RET_SENSE'},
 [('U15: 1-8 = I_MON1, V_ELEC1, I_MON2, V_ELEC2, ... (current and voltage of a channel are adjacent). U16: 1 = I_RET_SENSE, 2-3 = HV rails, 4 = 5 V, 5-8 spare',
   'U15: 1-8 = I_MON4, V_ELEC4, I_MON3, V_ELEC3, I_MON2, V_ELEC2, I_MON1, V_ELEC1 (channel order reversed to uncross the layout; current and voltage of a channel are adjacent). U16: 1 = 5 V, 2 = -HV rail, 3 = +HV rail, 4 = I_RET_SENSE, 5-8 spare')])
# ---- fiducials
def block(t,i):
    d=0
    for j in range(i,len(t)):
        if t[j]=='"':                      # skip strings
            pass
        d+= (t[j]=='(')-(t[j]==')')
        if d==0: return t[i:j+1]
def lib_symbol(src,prefix):
    s=src.replace('"%sMountingHole"'%prefix,'"%sFiducial"'%prefix,1)
    s=s.replace('(property "Reference" "H"','(property "Reference" "FID"').replace('(property "Value" "MountingHole"','(property "Value" "Fiducial"')
    s=s.replace('"STIM_Rev1:MountingHole_3.4mm_M3_Keepout6.5mm"','"STIM_Rev1:Fiducial_1mm_Mask2mm"')
    s=s.replace('"M3 mounting hole, 3.4 mm NPTH, 6.5 mm copper keep-out"','"Global fiducial: 1 mm copper dot, 2 mm mask opening"')
    s=s.replace('"mounting hole"','"fiducial marker"').replace('"MountingHole*"','"Fiducial*"').replace('(in_pos_files yes)','(in_pos_files no)')
    i=s.index('(symbol "MountingHole_0_1"'); old=block(s,i); ind=s[s.rfind('\n',0,i)+1:i]
    new=('(symbol "Fiducial_0_1"\n{0}\t(circle\n{0}\t\t(center 0 0)\n{0}\t\t(radius 1.27)\n{0}\t\t(stroke\n{0}\t\t\t(width 0.254)\n{0}\t\t\t(type default)\n{0}\t\t)\n{0}\t\t(fill\n{0}\t\t\t(type none)\n{0}\t\t)\n{0}\t)\n'
         '{0}\t(circle\n{0}\t\t(center 0 0)\n{0}\t\t(radius 0.508)\n{0}\t\t(stroke\n{0}\t\t\t(width 0)\n{0}\t\t\t(type default)\n{0}\t\t)\n{0}\t\t(fill\n{0}\t\t\t(type outline)\n{0}\t\t)\n{0}\t)\n{0})').format(ind)
    return s.replace(old,new)
fn=f'{D}/STIM_Rev1.kicad_sch'; t=open(fn).read(); assert 'STIM_Rev1:Fiducial' not in t
i=t.index('\t\t(symbol "STIM_Rev1:MountingHole"'); lb=block(t,i+2); t=t[:i]+'\t\t'+lib_symbol(lb,'STIM_Rev1:')+'\n'+t[i:]
m=re.search(r'\t\(symbol\n\t\t\(lib_id "STIM_Rev1:MountingHole"\)\n\t\t\(at 40\.64 264\.16 0\)',t); h2=block(t,m.start()+1); assert '"H2"' in h2
ins=''; ids={}
for k,(x,y) in enumerate([(25.4,276.86),(40.64,276.86),(55.88,276.86)],1):
    s=h2.replace('"STIM_Rev1:MountingHole"','"STIM_Rev1:Fiducial"').replace('40.64 264.16','%g %g'%(x,y)).replace('40.64 260.35','%g %g'%(x,y-3.81)).replace('40.64 267.97','%g %g'%(x,y+3.81))
    s=s.replace('(in_bom yes)','(in_bom no)').replace('(in_pos_files yes)','(in_pos_files no)').replace('"H2"','"FID%d"'%k).replace('"M3 3.4mm NPTH"','"Fiducial 1mm"')
    s=s.replace('"STIM_Rev1:MountingHole_3.4mm_M3_Keepout6.5mm"','"STIM_Rev1:Fiducial_1mm_Mask2mm"').replace('"mounting hole M3, 3.4 mm non-plated, 6.5 mm copper keep-out"','"global fiducial, 1 mm copper dot, 2 mm mask opening, top side"').replace('"four corners"','"three corners, top side"')
    ids[k]=U('FID%d'%k); s=re.sub(r'\(uuid "3c301491-2723-572d-8ca2-47a7430250aa"\)','(uuid "%s")'%ids[k],s); assert ids[k] in s
    ins+='\t'+s+'\n'
t=t[:m.start()]+ins+t[m.start():]; open(fn,'w').write(t); print('root: FID1-3 added',ids)
import json; json.dump(ids,open(f'{D}/fid_ids.json','w'))
if LIB:
    p=f'{LIB}/lib_sym/STIM_Rev1.kicad_sym'; t=open(p).read()
    if '(symbol "Fiducial"' not in t:
        i=t.index('\t(symbol "MountingHole"'); lb=block(t,i+1); t=t[:i]+'\t'+lib_symbol(lb,'')+'\n'+t[i:]; open(p,'w').write(t); print('lib symbol added')
    fp='''(footprint "Fiducial_1mm_Mask2mm"
	(version 20260206)
	(generator "pcbnew")
	(generator_version "10.0")
	(layer "F.Cu")
	(descr "Global fiducial: 1 mm copper dot, 2 mm solder-mask opening, pours held 0.6 mm off the dot (STIM Rev 1)")
	(tags "fiducial")
	(property "Reference" "REF**"
		(at 0 -2 0)
		(layer "F.SilkS")
		(hide yes)
		(uuid "%s")
		(effects
			(font
				(size 0.8 0.8)
				(thickness 0.15)
			)
		)
	)
	(property "Value" "Fiducial_1mm_Mask2mm"
		(at 0 2 0)
		(layer "F.Fab")
		(uuid "%s")
		(effects
			(font
				(size 0.8 0.8)
				(thickness 0.12)
			)
		)
	)
	(attr smd exclude_from_pos_files exclude_from_bom)
	(duplicate_pad_numbers_are_jumpers no)
	(fp_circle
		(center 0 0)
		(end 1 0)
		(stroke
			(width 0.1)
			(type solid)
		)
		(fill no)
		(layer "F.Fab")
		(uuid "%s")
	)
	(fp_circle
		(center 0 0)
		(end 1.25 0)
		(stroke
			(width 0.05)
			(type solid)
		)
		(fill no)
		(layer "F.CrtYd")
		(uuid "%s")
	)
	(pad "" smd circle
		(at 0 0)
		(size 1 1)
		(layers "F.Cu" "F.Mask")
		(solder_mask_margin 0.5)
		(clearance 0.6)
		(uuid "%s")
	)
	(embedded_fonts no)
)
'''%tuple(U('fp%d'%i) for i in range(5))
    open(f'{LIB}/lib_fp/STIM_Rev1.pretty/Fiducial_1mm_Mask2mm.kicad_mod','w').write(fp); print('lib footprint written')
