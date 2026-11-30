"""pcb_swap_fid.py in out fid_ids.json : U8/U15/U16 pad nets follow the reversed channel order; FID1..3 placed."""
import sys,json,uuid; sys.path.insert(0,'.')
from pcbio import *
from ksx import q,parse
T,tail=load(sys.argv[1]); ids=json.load(open(sys.argv[3]))
NEW={'U8':{'5':'/DAC_CMD4','6':'/DAC_CMD3','7':'/DAC_CMD2','8':'/DAC_CMD1'},
     'U15':{'49':'/I_MON4','51':'/V_ELEC4_MON','53':'/I_MON3','55':'/V_ELEC3_MON','57':'/I_MON2','59':'/V_ELEC2_MON','61':'/I_MON1','63':'/V_ELEC1_MON'},
     'U16':{'49':'/V_ISO5_MON','51':'/V_RAILN_MON','53':'/V_RAILP_MON','55':'/I_RET_SENSE'}}
n=0
for fp in kids(T,'footprint'):
    r=fp_prop(fp,'Reference')
    if r in NEW:
        for p in kids(fp,'pad'):
            if str(p[1]) in NEW[r]: kid(p,'net')[1]=q(NEW[r][str(p[1])]); n+=1
print('pad nets set',n)
POS={'1':(81,58),'2':(228,58),'3':(81,184)}
U=lambda:str(uuid.uuid4())
for k,(x,y) in POS.items():
    s=f'''(footprint "STIM_Rev1:Fiducial_1mm_Mask2mm" (layer "F.Cu") (uuid "{U()}") (at {x} {y})
 (descr "Global fiducial: 1 mm copper dot, 2 mm solder-mask opening, pours held 0.6 mm off the dot (STIM Rev 1)") (tags "fiducial")
 (property "Reference" "FID{k}" (at 0 -2 0) (layer "F.SilkS") (hide yes) (uuid "{U()}") (effects (font (size 0.8 0.8) (thickness 0.15))))
 (property "Value" "Fiducial 1mm" (at 0 2 0) (layer "F.Fab") (uuid "{U()}") (effects (font (size 0.8 0.8) (thickness 0.12))))
 (property "Datasheet" "" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "{U()}") (effects (font (size 1.27 1.27) (thickness 0.15))))
 (property "Description" "global fiducial, 1 mm copper dot, 2 mm mask opening, top side" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "{U()}") (effects (font (size 1.27 1.27) (thickness 0.15))))
 (property "Note" "three corners, top side" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "{U()}") (effects (font (size 1.27 1.27) (thickness 0.15))))
 (path "/{ids[k]}") (sheetname "/") (sheetfile "STIM_Rev1.kicad_sch")
 (units (unit (name "A") (pins)))
 (attr smd exclude_from_pos_files exclude_from_bom) (duplicate_pad_numbers_are_jumpers no)
 (fp_circle (center 0 0) (end 1 0) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab") (uuid "{U()}"))
 (fp_circle (center 0 0) (end 1.25 0) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd") (uuid "{U()}"))
 (pad "" smd circle (at 0 0) (size 1 1) (layers "F.Cu" "F.Mask") (solder_mask_margin 0.5) (clearance 0.6) (uuid "{U()}"))
 (embedded_fonts no))'''
    last=max(i for i,x in enumerate(T) if isinstance(x,list) and x and x[0]=='footprint'); T.insert(last+1,parse(s))
    print('FID'+k,(x,y))
save(sys.argv[2],T,tail)
