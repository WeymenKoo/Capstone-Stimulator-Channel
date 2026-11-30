"""Schematic side of the 2026-11-12 test-point change: every TestPoint that is not a scope loop gets the
1.2 mm pad footprint, is excluded from BOM / CPL, and says so in Description / Note. usage: sch_testpads.py *.kicad_sch"""
import sys, re
LOOPS = {"TP10", "TP11", "TP12", "TP14", "TP16", "TP17", "TP19", "TP20", "TP23", "TP25", "TP27", "TP28"}
done = []
for fn in sys.argv[1:]:
    t = open(fn, encoding="utf-8").read()
    out, i = [], 0
    for m in re.finditer(r'\n\t\(symbol\n\t\t\(lib_id "STIM_Rev1:TestPoint"\)', t):
        if m.start() < i:
            continue
        # find the end of this top-level symbol block
        depth, j = 0, m.start() + 1
        while True:
            c = t[j]
            if c == '"':
                j = t.index('"', j + 1) if t[j + 1] != '"' else j + 1
                while t[j - 1] == '\\':
                    j = t.index('"', j + 1)
            elif c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        blk = t[m.start():j + 1]
        ref = re.search(r'\(property "Reference" "([^"]+)"', blk).group(1)
        if ref not in LOOPS:
            nb = blk.replace('"STIM_Rev1:TestPoint_Keystone_5000-5004_Miniature"', '"STIM_Rev1:TestPoint_Pad_D1.2mm"')
            nb = re.sub(r'\(property "Description" "[^"]*"', '(property "Description" "test pad 1.2 mm (bare copper)"', nb)
            nb = re.sub(r'\(property "Note" "[^"]*"', '(property "Note" "bench probe pad"', nb)
            nb = nb.replace('(in_bom yes)', '(in_bom no)').replace('(in_pos_files yes)', '(in_pos_files no)')
            if nb != blk:
                done.append(ref)
            out.append(t[i:m.start()]); out.append(nb); i = j + 1
    out.append(t[i:])
    nt = "".join(out)
    if nt != t:
        open(fn, "w", encoding="utf-8").write(nt)
print(len(done), sorted(done, key=lambda r: int(r[2:])))
