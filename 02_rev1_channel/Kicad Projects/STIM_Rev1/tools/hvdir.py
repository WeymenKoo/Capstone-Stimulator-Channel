"""hvdir.py dir : (1) net class directive labels for +HV_CH / -HV_CH on the pump sheet (one sheet file = all four channels);
(2) the same assignment cached in the project file (netclass_assignments), which is what eeschema writes on save."""
import sys,uuid,json,re
d=sys.argv[1]; fn=d+'/analog-current-pump.kicad_sch'; s=open(fn).read()
def flag(x,y,ang,cls,py):
    return f'''\t(netclass_flag ""
\t\t(length 2.54)
\t\t(shape round)
\t\t(at {x} {y} {ang})
\t\t(effects
\t\t\t(font
\t\t\t\t(face "JetBrains Mono")
\t\t\t\t(size 1.27 1.27)
\t\t\t)
\t\t\t(justify left bottom)
\t\t)
\t\t(uuid "{uuid.uuid4()}")
\t\t(property "Netclass" "{cls}"
\t\t\t(at {x+0.9} {py} 0)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(face "JetBrains Mono")
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t\t(italic yes)
\t\t\t\t)
\t\t\t\t(justify left)
\t\t\t)
\t\t)
\t)
'''
if 'netclass_flag' not in s:
    i=s.index('\t(label ')
    s=s[:i]+flag(207.01,55.88,0,'HV_POS',52.4)+flag(207.01,162.56,180,'HV_NEG',166.0)+s[i:]
    open(fn,'w').write(s); print('2 directive labels added to',fn.split('/')[-1])
p=json.load(open(d+'/STIM_Rev1.kicad_pro')); a=p['net_settings'].get('netclass_assignments') or {}
for k in '1234':
    a[f'/CH{k}/Howland Current Pump/+HV_CH']=['HV_POS']; a[f'/CH{k}/Howland Current Pump/-HV_CH']=['HV_NEG']
p['net_settings']['netclass_assignments']=a; json.dump(p,open(d+'/STIM_Rev1.kicad_pro','w'),indent=2); print('project netclass_assignments',len(a))
