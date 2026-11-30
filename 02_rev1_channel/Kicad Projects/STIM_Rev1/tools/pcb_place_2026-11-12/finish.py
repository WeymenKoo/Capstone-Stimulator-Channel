"""Planes, isolation keep-out, collector pours, silkscreen for the 2026-11-12 compact placement.
usage: finish.py board_in board_out fp_lib_dir.  Record only: do not re-run over a routed board."""
import sys, re, pcbnew

src, dst, symdir = sys.argv[1:4]
OX, OY, W, H = 150.0, 100.0, 100.0, 74.0
BX, YB, GAP = 19.0, 30.05, 7.1      # barrier: vertical leg x = BX, horizontal leg y = YB (must match place.py)
EDGE = 0.5                          # copper pull-back from the board edge, every layer, every pour
b = pcbnew.LoadBoard(src)

# SaveBoard() also rewrites <dst>.kicad_pro from the loaded board: the input board must have the project's
# .kicad_pro / .kicad_dru beside it (same basename) or the net classes are lost and DRC / zone fills ignore the HV rules.
assert len(b.GetDesignSettings().m_NetSettings.GetNetclasses()) > 1, "no net classes: put the .kicad_pro beside " + src
MM, mm = pcbnew.FromMM, pcbnew.ToMM
FP = {f.GetReference(): f for f in b.GetFootprints()}

ds = b.GetDesignSettings()
ds.m_CopperEdgeClearance = MM(EDGE)
b.SetLayerName(pcbnew.In1_Cu, "GND")
b.SetLayerName(pcbnew.In2_Cu, "GND2")
b.SetLayerType(pcbnew.In2_Cu, pcbnew.LT_POWER)


def poly(z, pts):
    o = z.Outline()
    o.NewOutline()
    for x, y in pts:
        o.Append(MM(x + OX), MM(y + OY))


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def zone(name, netname, layers, pts, prio=0, thermal=True):
    z = pcbnew.ZONE(b)
    z.SetZoneName(name)
    ls = pcbnew.LSET()
    for l in layers:
        ls.AddLayer(l)
    z.SetLayerSet(ls)
    z.SetNetCode(b.FindNet(netname).GetNetCode())
    poly(z, pts)
    z.SetAssignedPriority(prio)
    z.SetMinThickness(MM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL if thermal else pcbnew.ZONE_CONNECTION_FULL)
    z.SetThermalReliefGap(MM(0.3))
    z.SetThermalReliefSpokeWidth(MM(0.5))
    b.Add(z)
    return z


# ---------------- isolation barrier: L-shaped rule area around the FPGA island (bottom left) ---------------------
h = GAP / 2
L = [(-1, YB - h), (BX + h, YB - h), (BX + h, H + 1), (BX - h, H + 1), (BX - h, YB + h), (-1, YB + h)]
k = pcbnew.ZONE(b)
k.SetZoneName("ISOLATION_BARRIER")
k.SetIsRuleArea(True)
ls = pcbnew.LSET()
for l in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
    ls.AddLayer(l)
k.SetLayerSet(ls)
k.SetDoNotAllowTracks(True)
k.SetDoNotAllowVias(True)
k.SetDoNotAllowZoneFills(True)
k.SetDoNotAllowPads(False)
k.SetDoNotAllowFootprints(False)
poly(k, L)
b.Add(k)

# ---------------- L2 / L3: solid ground. Board GND everywhere, GND_FPGA on the island only ------------------------
INNER = [pcbnew.In1_Cu, pcbnew.In2_Cu]
zone("GND_PLANE", "GND", INNER, rect(-1, -1, W + 1, H + 1), prio=0)
zone("GND_FPGA_PLANE", "GND_FPGA", INNER, rect(-1, YB + h, BX - h, H + 1), prio=1)

# ---------------- MJD340 / MJD350 collector copper (SLYY054: DPAK into PCB copper, no heat sink) -----------------
# F.Cu under each tab plus a B.Cu mirror (to be stitched with vias when routing). Note on Q1/Q2: >= 300 mm^2.
QP = [(78.0, 10.2), (93.0, 10.2), (93.0, 8.0), (99.6, 8.0), (99.6, 19.6), (93.6, 19.6), (93.6, 27.6), (78.0, 27.6)]           # +HV: Q2 tab, RSP1/C2/R23 rail pads, R1
QN = [(61.4, 37.6), (86.6, 37.6), (86.6, 48.6), (61.4, 48.6)]           # -HV: Q1 tab
for nm, net, pts in (("Q2_COLLECTOR_+HV", "+HV", QP), ("Q1_COLLECTOR_-HV", "-HV", QN)):
    zone(nm, net, [pcbnew.F_Cu], pts, prio=2, thermal=False)
    zone(nm + "_B", net, [pcbnew.B_Cu], pts, prio=2, thermal=False)
for q in ("Q1", "Q2"):
    for p in FP[q].Pads():
        if p.GetNumber() == "2":
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

# ---------------- silkscreen helpers -----------------------------------------------------------------------------
CW = 0.82   # JetBrains Mono advance per character at size 1.0
obst = []   # (x0, y0, x1, y1, owner)


def B(x0, y0, x1, y1, own):
    obst.append((x0, y0, x1, y1, own))


def cbox(f):
    f.BuildCourtyardCaches()
    cy = f.GetCourtyard(pcbnew.F_CrtYd)
    bb = cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False)
    return (mm(bb.GetLeft()) - OX, mm(bb.GetTop()) - OY, mm(bb.GetRight()) - OX, mm(bb.GetBottom()) - OY)


def overlap(a, c):
    w = min(a[2], c[2]) - max(a[0], c[0])
    hh = min(a[3], c[3]) - max(a[1], c[1])
    return w * hh if w > 0 and hh > 0 else 0.0


def cost(bx, own=None):
    if bx[0] < 0.7 or bx[1] < 0.7 or bx[2] > W - 0.7 or bx[3] > H - 0.7:
        return 1e6
    # keep text out of the rounded corners (hole keep-outs are courtyards already)
    return sum(overlap(bx, o) for o in obst if o[4] != own)


def tbox(s, x, y, size, rot):
    w = CW * size * len(s) + 0.45
    hh = 1.2 * size + 0.3
    if rot in (90, 270, -90):
        w, hh = hh, w
    return (x - w / 2, y - hh / 2, x + w / 2, y + hh / 2)


def text(s, x, y, size=1.0, rot=0):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(s)
    t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
    t.SetTextThickness(MM(0.15 * max(1.0, size)))
    t.SetBold(True)
    t.SetTextAngleDegrees(rot)
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    t.SetPosition(pcbnew.VECTOR2I(MM(x + OX), MM(y + OY)))
    b.Add(t)
    n = len(re.sub(r"\$\{[A-Z_]+\}", "2.1.0-dev", s))
    B(*tbox("x" * n, x, y, size, rot), "text")


def line(x0, y0, x1, y1, w=0.2, dash=False):
    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pcbnew.VECTOR2I(MM(x0 + OX), MM(y0 + OY)))
    s.SetEnd(pcbnew.VECTOR2I(MM(x1 + OX), MM(y1 + OY)))
    s.SetLayer(pcbnew.F_SilkS)
    s.SetWidth(MM(w))
    if dash:
        try:
            s.SetLineStyle(1)     # LINE_STYLE::DASH
        except Exception:
            pass
    b.Add(s)


def block(lines, region, size=1.0, step=0.3, lh=None):
    """Place a centred block of text lines at the free spot in region (x0, y0, x1, y1) nearest its centre."""
    lh = lh or 1.6 * size
    wmax = max(CW * size * len(re.sub(r"\$\{[A-Z_]+\}", "2.1.0-dev", s)) + 0.45 for s in lines)
    hb = lh * len(lines)
    rx = (region[0] + region[2]) / 2
    ry = (region[1] + region[3]) / 2
    best = None
    y = region[1] + hb / 2
    while y <= region[3] - hb / 2 + 1e-6:
        x = region[0] + wmax / 2
        while x <= region[2] - wmax / 2 + 1e-6:
            bx = (x - wmax / 2, y - hb / 2, x + wmax / 2, y + hb / 2)
            if cost(bx) == 0:
                d = abs(x - rx) + abs(y - ry)
                if best is None or d < best[0]:
                    best = (d, x, y)
            x += step
        y += step
    if best is None:
        print("NO ROOM for", lines[0], "in", region)
        return False
    _, x, y = best
    for i, s in enumerate(lines):
        text(s, x, y - hb / 2 + lh * (i + 0.5), size)
    return True


def symbol(ref, x, y):
    f = FP[ref]
    f.SetPosition(pcbnew.VECTOR2I(MM(x + OX), MM(y + OY)))
    c = cbox(f)
    B(*c, "sym")


for r, f in FP.items():
    if r.startswith("SYM"):
        continue
    B(*(cbox(f) + (r,)))
    for it in f.GraphicalItems():           # LABEL texts such as "PWR", "OUT EN"
        if it.GetClass() == "PCB_TEXT" and it.GetLayer() == pcbnew.F_SilkS and it.IsVisible():
            bb = it.GetBoundingBox()
            B(mm(bb.GetLeft()) - OX, mm(bb.GetTop()) - OY, mm(bb.GetRight()) - OX, mm(bb.GetBottom()) - OY, "lbl")

# ---------------- fixed silkscreen -------------------------------------------------------------------------------
# barrier outline (dashed), both legs
# vertical leg: dashed lines broken where U43 / U44 straddle the barrier
ics = sorted((cbox(FP[u])[1], cbox(FP[u])[3]) for u in ("U43", "U44"))
for x in (BX - h, BX + h):
    y = YB + h if x == BX - h else YB - h
    for y0, y1 in ics + [(H - 0.8, H)]:
        if y0 - 0.3 > y:
            line(x, y, x, y0 - 0.3, 0.2, dash=True)
        y = y1 + 0.3
line(4.8, YB - h, BX + h, YB - h, 0.2, dash=True)       # starts right of the TP11 loop
line(0.8, YB + h, BX - h, YB + h, 0.2, dash=True)
B(-1, YB - h - 0.3, BX + h + 0.3, YB - h + 0.3, "barrier")
B(-1, YB + h - 0.3, BX - h + 0.3, YB + h + 0.3, "barrier")
B(BX - h - 0.3, YB + h, BX - h + 0.3, H, "barrier")
B(BX + h - 0.3, YB - h, BX + h + 0.3, H, "barrier")
# J3 pin legend inside the copper-free horizontal leg of the barrier
block(["J3 3V3 EVEN=GND_F 1 +3V3", "3 SCLK 5 MOSI 7 MISO", "9 CS_DAC 11 CS_ADC", "13 ENABLE 15 CS_ADC2"],
      (0.8, YB - h + 0.45, BX + h - 0.4, YB + h - 0.3), 1.0, 0.1, lh=1.45)
text("ISOLATION BARRIER", BX, 66.5, 1.0, 90)
text("FPGA SIDE", 7.0, 65.6, 1.0)
# terminal-block pin names on the block body, between the screw and the wire entry
for ref, names in (("J2", ("+12V", "GND")), ("J1", ("+HV", "GND", "-HV"))):
    for p in FP[ref].Pads():
        q = p.GetPosition()
        text(names[int(p.GetNumber()) - 1], mm(q.x) - OX, mm(q.y) - OY + 3.8, 1.0)
for p in FP["J4"].Pads():
    q = p.GetPosition()
    text(("STIM", "RET")[int(p.GetNumber()) - 1], mm(q.x) - OX - 3.8, mm(q.y) - OY, 1.0, 90)
# HV warnings
symbol("SYM1", 62.2, 3.9)
text("HV 110V", 62.2, 8.4, 1.0)
symbol("SYM2", 68.0, 43.6)
text("HV OUT", 68.0, 47.6, 1.0)
symbol("SYM3", 30.5, 68.9)                  # ESD logo
text("J5 ISO BYPASS: NOT ISOLATED", 39.2, 51.2, 1.0, 90)
text("JP7 ON, THEN CABLE J3 > J5", 40.8, 51.2, 1.0, 90)
text("STIM REV 1 CHANNEL", 45.2, 66.2, 1.2)
for i, t in enumerate(("JY063 UBC ELEC491 ${REVISION}", "BENCH PROTO, DUMMY LOADS", "JLCJLCJLCJLC")):
    text(t, 45.2, 68.4 + 1.5 * i, 1.0)
block(["JP4 LIM BYP", "JP5/6 SW BYP", "OPEN AT HV"], (56.0, 36.0, 92.0, 74.0), 1.0, 0.2)
for o in obst:
    if o[4] == "text":
        pass
bad = [o for o in obst if o[4] == "text" and cost(o[:4], "text") > 0]
print("fixed silkscreen with overlap:", len(bad))


# ---------------- automatic reference / test-point labels (as in the 2026-11-10 finish.py) -----------------------
def choose(f, s, pref, size=1.0, g=0.3):
    c = cbox(f)
    mx, my = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2
    w = CW * size * len(s) + 0.15
    hh = 1.2 * size
    cand = {
        "A": (mx, c[1] - g - hh / 2, 0), "B": (mx, c[3] + g + hh / 2, 0),
        "R": (c[2] + g + w / 2, my, 0), "L": (c[0] - g - w / 2, my, 0),
        "l": (c[0] - g - hh / 2, my, 90), "r": (c[2] + g + hh / 2, my, 90),
        "a": (mx, c[1] - g - w / 2, 90), "b": (mx, c[3] + g + w / 2, 90),
    }
    own = f.GetReference()
    best = None
    for key in pref:
        x, y, rot = cand[key]
        bx = tbox(s, x, y, size, rot)
        cst = cost(bx, own)
        if cst == 0:
            return (0, x, y, rot, bx)
        if best is None or cst < best[0]:
            best = (cst, x, y, rot, bx)
    found = None
    for rot in (0, 90):
        tw, th = (w, hh) if rot == 0 else (hh, w)
        x = c[0] - tw / 2 - 4.0
        while x <= c[2] + tw / 2 + 4.0:
            y = c[1] - th / 2 - 4.0
            while y <= c[3] + th / 2 + 4.0:
                bx = tbox(s, x, y, size, rot)
                if overlap(bx, c + (own,)) == 0 and cost(bx, own) == 0:
                    dx = max(c[0] - bx[2], bx[0] - c[2], 0)
                    dy = max(c[1] - bx[3], bx[1] - c[3], 0)
                    d = (dx * dx + dy * dy) ** 0.5 + 0.15 * (abs(x - mx) + abs(y - my)) + (0.4 if rot else 0)
                    if found is None or d < found[0]:
                        found = (d, x, y, rot, bx)
                y += 0.25
            x += 0.25
    if found and found[0] < 4.0:
        return (0,) + found[1:]
    return best


def setfield(fld, x, y, rot, size=1.0):
    fld.SetLayer(pcbnew.F_SilkS)
    fld.SetVisible(True)
    fld.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
    fld.SetTextThickness(MM(0.15))
    fld.SetBold(True)
    fld.SetKeepUpright(True)
    fld.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    fld.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    fld.SetTextAngleDegrees(rot)
    fld.SetPosition(pcbnew.VECTOR2I(MM(x + OX), MM(y + OY)))


def tofab(fld):
    fld.SetLayer(pcbnew.F_Fab)
    fld.SetVisible(True)


def key(r):
    m = re.match("([A-Za-z]+)([0-9]*)", r)
    order = {"J": 0, "U": 1, "Q": 2, "M": 2, "TP": 3, "JP": 4, "F": 5, "H": 9}
    return (order.get(m.group(1), 6), m.group(1), int(m.group(2) or 0))


SHORT = {"TP7": "12IN", "TP5": "+12V", "TP6": "-12V", "TP8": "+9V", "TP9": "-9V", "TP36": "+5V", "TP37": "+3V3", "TP23": "STIM", "TP24": "E_RET", "TP27": "I_RET_ADC", "TP28": "V_EL_ADC", "TP26": "LED_K",
         "TP30": "AIN", "TP39": "AIN", "TP31": "REF", "TP40": "REF", "TP13": "CMD", "TP15": "CLAMP",
         "TP32": "VREF", "TP33": "ALERT", "TP34": "+3V3F", "TP35": "GNDF", "TP38": "FAULT", "TP21": "I_SNS",
         "TP22": "LIM", "TP18": "REF", "TP29": "VMID", "TP16": "DAC_BUF", "TP17": "OUT",
         "TP19": "V+", "TP20": "V-", "TP25": "SHUNT", "TP14": "ENABLE"}
fab_only = []
for r in sorted(FP, key=key):
    f = FP[r]
    if r.startswith(("H", "SYM")):
        f.Reference().SetVisible(False)
        continue
    istp = r.startswith("TP")
    if istp:
        # test points: the net name is the useful label; the reference goes to F.Fab
        v = SHORT.get(r, f.GetValue())
        cst, x, y, rot, bx = choose(f, v, ["R", "B", "L", "A"] if mm(f.GetPosition().x) - OX < 3 else ["B", "R", "L", "A"])
        tofab(f.Reference())
        f.Value().SetVisible(False)
        f.Value().SetLayer(pcbnew.F_Fab)
        if cst == 0:
            text(v, x, y, 1.0, rot)
            obst.pop()
            B(*(bx + ("val",)))
        else:
            fab_only.append(r + ":" + v)
        continue
    if r == "J2":   # inside the block body, between the screw row and the wire-entry line
        p1 = [p for p in f.Pads() if p.GetNumber() == "1"][0].GetPosition()
        c = cbox(f)
        x, y, rot = (c[0] + c[2]) / 2, mm(p1.y) - OY - 3.35, 0
        cst, bx = 0, tbox(r, x, y, 1.0, 0)
    else:
        cst, x, y, rot, bx = choose(f, r, ["A", "B", "R", "L", "l", "r"])
    if cst == 0:
        setfield(f.Reference(), x, y, rot)
        B(*(bx + ("ref",)))
    else:
        tofab(f.Reference())
        fab_only.append(r)
print("labels moved to F.Fab (no free silkscreen spot):", len(fab_only), fab_only)

tb = b.GetTitleBlock()
tb.SetTitle("STIM Rev 1 channel PCB (placed, unrouted)")
tb.SetDate("2026-11-12")
tb.SetRevision("2.1.0-dev")
tb.SetComment(2, "Placement 2026-11-12: 100 x 74 mm, FPGA island bottom left (L barrier), pump per SLYY054 Fig. 4")
filler = pcbnew.ZONE_FILLER(b)
filler.Fill(b.Zones())
pcbnew.SaveBoard(dst, b)
for z in b.Zones():
    if not z.GetIsRuleArea():
        print("zone", z.GetZoneName(), [b.GetLayerName(l) for l in z.GetLayerSet().Seq()],
              round(z.GetFilledArea() / 1e12, 1), "mm^2")
