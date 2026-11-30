"""Read / write a .kicad_pcb: everything before (embedded_fonts ..) is parsed, the embedded-files tail is carried as raw text."""
import re,time
from ksx import *
def load(path):
    t=open(path).read(); i=t.rfind('\n\t(embedded_fonts')
    head,tail=(t[:i],t[i:]) if i>0 else (t[:t.rstrip().rfind(')')],'\n)\n')
    return parse(head+')'),tail
def save(path,tree,tail):
    s=dump(tree); assert s.rstrip().endswith(')'); s=s.rstrip()[:-1].rstrip()
    open(path,'w').write(s+tail)
def fp_prop(f,name):
    for p in kids(f,'property'):
        if p[1]==name: return str(p[2])
    return ''
