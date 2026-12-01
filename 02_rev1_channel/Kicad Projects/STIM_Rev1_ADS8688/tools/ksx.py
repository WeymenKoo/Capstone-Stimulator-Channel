"""Round-trip S-expression codec for KiCad files. Atoms keep their raw token text."""
import re
TOK = re.compile(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()"]+')
class Q(str):   # quoted string, raw (with quotes) kept in .raw
    pass
def parse(text):
    stack=[[]]
    for m in TOK.finditer(text):
        t=m.group(0)
        if t=='(': stack.append([])
        elif t==')':
            l=stack.pop(); stack[-1].append(l)
        elif t[0]=='"':
            q=Q(t[1:-1]); q.raw=t; stack[-1].append(q)
        else: stack[-1].append(t)
    assert len(stack)==1
    return stack[0][0]
def q(s):
    x=Q(s); x.raw='"'+s.replace('\\','\\\\').replace('"','\\"')+'"'; return x
def _atom(a): return a.raw if isinstance(a,Q) else str(a)
def dump(n,ind=0):
    if not isinstance(n,list): return _atom(n)
    if all(not isinstance(x,list) for x in n): return '('+' '.join(_atom(x) for x in n)+')'
    out='('; i=0
    while i<len(n) and not isinstance(n[i],list):
        out+=(' ' if i else '')+_atom(n[i]); i+=1
    for x in n[i:]:
        out+='\n'+'\t'*(ind+1)+dump(x,ind+1)
    return out+'\n'+'\t'*ind+')'
def kids(n,k): return [x for x in n if isinstance(x,list) and x and x[0]==k]
def kid(n,k):
    r=kids(n,k); return r[0] if r else None
def prop(sym,name):
    for p in kids(sym,'property'):
        if p[1]==name: return p
    return None
def rawq(s):
    """Quoted atom from text that is already in file-escaped form (keeps \\n and \\" as they are)."""
    x=Q(s); x.raw='"'+s+'"'; return x
