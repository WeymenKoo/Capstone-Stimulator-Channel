"""Scripted equivalent of Update PCB from Schematic (kicad-cli has none).
usage: sync.py board_in netlist libdir board_out"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew, netparse

src, netfile, libdir, dst = sys.argv[1:5]
comps, nets = netparse.load(netfile)
b = pcbnew.LoadBoard(src)
FONT = "JetBrains Mono"
SKIP_FIELDS = {"Sheetname", "Sheetfile", "ki_keywords", "ki_fp_filters", "ki_description", "Footprint", "Datasheet",
               "Description"}

by_path = {}
by_ref = {}
for f in list(b.GetFootprints()):
    by_path[f.GetPath().AsString()] = f
    by_ref[f.GetReference()] = f

netcache = {}


def net(name):
    if name not in netcache:
        ni = b.FindNet(name)
        if ni is None:
            ni = pcbnew.NETINFO_ITEM(b, name)
            b.Add(ni)
        netcache[name] = ni
    return netcache[name]


def style(fp):
    for fld in fp.GetFields():
        bold = fld.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS)
        fld.SetUnresolvedFontName(FONT)
        fld.SetBold(bold)
    for it in fp.GraphicalItems():
        if it.GetClass() == "PCB_TEXT":
            bold = it.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS)
            it.SetUnresolvedFontName(FONT)
            it.SetBold(bold)


log = []
ALLPATHS = set(c['path'] for c in comps.values())
seen = set()
newx, newy = 60.0, 60.0
for ref in sorted(comps):
    c = comps[ref]
    lib, name = c["footprint"].split(":")
    fp = by_path.get(c["path"])
    if fp is None and ref in by_ref and by_ref[ref].GetPath().AsString() not in ALLPATHS:
        fp = by_ref[ref]
    if fp is not None and fp.GetFPID().GetUniStringLibItemName() != name:
        pos, rot = fp.GetPosition(), fp.GetOrientation()
        log.append("REPLACE %s %s -> %s" % (ref, fp.GetFPID().GetUniStringLibItemName(), name))
        b.Remove(fp)
        fp = pcbnew.FootprintLoad(libdir, name)
        fp.SetPosition(pos)
        fp.SetOrientation(rot)
        b.Add(fp)
        style(fp)
    elif fp is None:
        fp = pcbnew.FootprintLoad(libdir, name)
        if fp is None:
            raise SystemExit("missing footprint " + name)
        fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(newx), pcbnew.FromMM(newy)))
        newx += 12
        if newx > 160:
            newx, newy = 60.0, newy + 12
        b.Add(fp)
        style(fp)
        log.append("ADD %s %s" % (ref, name))
    seen.add(id(fp))
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    if fp.GetReference() != ref:
        log.append("REREF %s -> %s" % (fp.GetReference(), ref))
    fp.SetReference(ref)
    if fp.GetValue() != c["value"]:
        log.append("VALUE %s: %s -> %s" % (ref, fp.GetValue(), c["value"]))
    fp.SetValue(c["value"])
    fp.SetPath(pcbnew.KIID_PATH(c["path"]))
    fp.SetSheetname(c["props"].get("Sheetname", ""))
    fp.SetSheetfile(c["props"].get("Sheetfile", ""))
    fp.GetField(pcbnew.FIELD_T_DATASHEET).SetText(c["datasheet"] if c["datasheet"] != "~" else "")
    fp.SetDNP("dnp" in c["props"])
    fp.SetExcludedFromBOM("exclude_from_bom" in c["props"])
    for k, v in c["fields"].items():
        if k in SKIP_FIELDS or k in ("Reference", "Value"):
            continue
        if fp.HasField(k):
            fp.GetField(k).SetText(v)
        else:
            fp.SetField(k, v)
            fld = fp.GetField(k)
            fld.SetVisible(False)
            fld.SetLayer(pcbnew.F_Fab)
    for pad in fp.Pads():
        pin = c["pins"].get(pad.GetNumber())
        want = pin["net"] if pin else ""
        if pad.GetNetname() != want:
            log.append("NET %s.%s: %s -> %s" % (ref, pad.GetNumber(), pad.GetNetname(), want))
        if pin:
            pad.SetNet(net(want))
            pad.SetPinFunction(pin["func"])
            pad.SetPinType(pin["type"])
        else:
            pad.SetNetCode(0)

for f in list(b.GetFootprints()):
    if id(f) not in seen and f.GetReference() not in comps:
        log.append("REMOVE %s (%s)" % (f.GetReference(), f.GetValue()))
        b.Remove(f)

used = set(p.GetNetname() for f in b.GetFootprints() for p in f.Pads())
for name, ni in list(b.GetNetsByName().items()):
    nm = str(name)
    if nm and nm not in used:
        log.append("DROPNET " + nm)
        b.Remove(ni)

pcbnew.SaveBoard(dst, b)
print(chr(10).join(log))
print("footprints:", len(b.GetFootprints()), "components:", len(comps))
