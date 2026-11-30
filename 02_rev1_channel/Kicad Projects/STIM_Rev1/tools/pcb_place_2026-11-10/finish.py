"""Zones, isolation keep-out, silkscreen. usage: finish.py board_in board_out symbol_lib_dir"""
import sys, re, pcbnew
src, dst, symdir = sys.argv[1:4]
OX, OY, W, H = 150.0, 100.0, 138.0, 100.0
E = 8.0
BX = 22.0            # isolation barrier centre line (board x)
GAP = 7.1            # copper-free width; ISO7741 DW land pattern inner pad edges are 7.25 mm apart
b = pcbnew.LoadBoard(src)
MM, mm = pcbnew.FromMM, pcbnew.ToMM
FP = {f.GetReference(): f for f in b.GetFootprints()}


def P(x, y):
    return pcbnew.VECTOR2I(MM(x + OX), MM(y + OY))


def poly(z, pts):
    o = z.Outline()
    o.NewOutline()
    for x, y in pts:
        o.Append(MM(x + OX), MM(y + OY))


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ---------------- zones ----------------------------------------------------------------------------------
def zone(name, netname, layers, pts, prio=0, solid=False):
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
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(MM(0.3))
    z.SetThermalReliefSpokeWidth(MM(0.5))
    b.Add(z)
    return z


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
poly(k, rect(BX - GAP / 2, -1, BX + GAP / 2, H + 1))
b.Add(k)

zone("GND_FPGA_PLANE", "GND_FPGA", [pcbnew.In1_Cu], rect(0, 0, BX - GAP / 2, H))
zone("GND_PLANE", "GND", [pcbnew.In1_Cu], rect(BX + GAP / 2, 0, W, H))
# Q1 / Q2 collector pours (note on Q1/Q2: >= 300 mm^2 each); they also pick up the rail parts of the HV input block
zone("Q1_COLLECTOR_-HV", "-HV", [pcbnew.F_Cu], rect(88.8 + E, 17.0, 106.5 + E, 36.6), prio=1)
zone("Q2_COLLECTOR_+HV", "+HV", [pcbnew.F_Cu], rect(109.5 + E, 17.0, 127.2 + E, 36.6), prio=1)
for q in ("Q1", "Q2"):
    for pad in FP[q].Pads():
        if pad.GetNumber() == "2":
            pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

# ---------------- silkscreen helpers ---------------------------------------------------------------------
CW = 0.82   # JetBrains Mono advance per character at size 1.0 (measured on the existing render cache)
obst = []   # (x0, y0, x1, y1, owner)


def tbox(s, x, y, size, rot):
    w = CW * size * len(s) + 0.45
    h = 1.2 * size + 0.3
    if rot in (90, 270, -90):
        w, h = h, w
    return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)


def text(s, x, y, size=1.0, rot=0, just="c", bold=True):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(s)
    t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
    t.SetTextThickness(MM(0.15 * max(1.0, size)))
    t.SetBold(bold)
    t.SetTextAngleDegrees(rot)
    n = len(re.sub(r"\$\{[A-Z_]+\}", "2.1.0-dev", s))
    w = CW * size * n
    if just == "l":
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
        bx = (x, y - 0.6 * size, x + w, y + 0.6 * size)
    else:
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
        bx = tbox("x" * n, x, y, size, rot)
    t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    t.SetPosition(P(x, y))
    b.Add(t)
    obst.append(bx + ("text",))
    return t


def line(x0, y0, x1, y1, w=0.2, dash=False):
    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(x0, y0))
    s.SetEnd(P(x1, y1))
    s.SetLayer(pcbnew.F_SilkS)
    s.SetWidth(MM(w))
    if dash:
        try:
            s.SetLineStyle(pcbnew.LINE_STYLE_DASH)
        except Exception:
            pass
    b.Add(s)


def symbol(name, ref, x, y):
    f = pcbnew.FootprintLoad(symdir, name)
    f.SetFPID(pcbnew.LIB_ID("STIM_Rev1", name))
    f.SetReference(ref)
    f.SetValue(name)
    f.Reference().SetVisible(False)
    f.Value().SetVisible(False)
    f.SetBoardOnly(True)
    f.SetExcludedFromBOM(True)
    f.SetExcludedFromPosFiles(True)
    f.SetPosition(P(x, y))
    b.Add(f)
    bb = f.GetBoundingBox(False)
    obst.append((mm(bb.GetLeft()) - OX, mm(bb.GetTop()) - OY, mm(bb.GetRight()) - OX, mm(bb.GetBottom()) - OY, "sym"))


# ---------------- fixed silkscreen -----------------------------------------------------------------------
# isolation barrier
for x in (BX - GAP / 2, BX + GAP / 2):
    for y0, y1 in ((0.8, 39.9), (52.1, 54.9), (67.1, 99.2)):
        line(x, y0, x, y1, 0.2, dash=True)
obst.append((BX - GAP / 2 - 0.4, 0, BX + GAP / 2 + 0.4, H, "barrier"))
text("ISOLATION BARRIER", BX, 20.0, 1.5, 90)
text("ISOLATION BARRIER", BX, 83.5, 1.5, 90)
text("FPGA SIDE", 9.2, 24.6, 1.3)
text("ISOLATED: GND_FPGA", 9.2, 26.8, 1.0)
text("BOARD SIDE: GND", 34.6, 36.6, 1.0)
# J3 / J5 legends
for i, s in enumerate(("J3 FPGA IF 3V3", "1  +3V3_FPGA", "3  SCLK", "5  MOSI", "7  MISO", "9  CS_DAC",
                       "11 CS_ADC", "13 ENABLE", "15 CS_ADC2", "EVEN GND_FPGA")):
    text(s, 1.6, 75.6 + 1.7 * i, 1.0, 0, "l")
for i, s in enumerate(("J5 ISO BYPASS", "NOT ISOLATED", "JP7 ON, MOVE", "CABLE J3>J5", "3-15 AS J3", "1 NC EVEN GND")):
    text(s, 33.0, 70.6 + 1.7 * i, 1.0, 0, "l")
text("ISO BYP", 29.5, 76.6, 1.0)
# power entries
text("GND", 30.46, 12.45, 1.0)
text("+12V", 35.54, 12.45, 1.0)
text("-HV", 102.93 + E, 12.8, 1.0)
text("GND", 108.01 + E, 12.8, 1.0)
text("+HV", 113.09 + E, 12.8, 1.0)
symbol("Symbol_HighVoltage_Triangle_6x6mm_SilkScreen", "SYM1", 89.6 + E, 4.6)
text("HIGH VOLTAGE", 88.4 + E, 9.6, 1.0)
text("+/-110 V DC", 88.4 + E, 11.3, 1.0)
# output
text("J4 OUTPUT", 124.7 + E, 56.2, 1.0)
text("2 RET (TOP)", 124.7 + E, 58.1, 1.0)
text("1 STIM(BOT)", 124.7 + E, 60.0, 1.0)
text("JP5/JP6: SWITCH BYPASS", 108.6 + E, 76.6, 1.0)
text("LIM BYPASS: OPEN AT HV", 106.6 + E, 89.0, 1.0)
symbol("Symbol_HighVoltage_Triangle_6x6mm_SilkScreen", "SYM2", 114.2 + E, 94.6)
text("HIGH VOLTAGE", 103.6 + E, 93.6, 1.0)
text("+/-110 V ELECTRODES", 101.2 + E, 95.4, 1.0)
# bench-bias jumpers
text("BENCH", 125.6 + E, 33.2, 1.0)
text("BIAS", 125.6 + E, 34.9, 1.0)
text("BENCH BIAS", 86.3 + E, 41.6, 1.0, 90)
text("RAILS<50V", 84.6 + E, 41.6, 1.0, 90)
# title block
text("STIM REV 1 CHANNEL", 68.0, 90.8, 2.0)
text("JY063  UBC ELEC 491  REV ${REVISION}", 68.0, 93.6, 1.2)
text("BENCH PROTOTYPE: DUMMY LOADS ONLY", 68.0, 95.7, 1.0)
text("JLCJLCJLCJLC", 68.0, 97.8, 1.0)
symbol("ESD-Logo_6.6x6mm_SilkScreen", "SYM3", 37.0, 90.4)
text("ESD SENSITIVE", 37.0, 95.2, 1.0)

# ---------------- automatic reference / test-point labels -------------------------------------------------
def cbox(f):
    f.BuildCourtyardCaches()
    cy = f.GetCourtyard(pcbnew.F_CrtYd)
    bb = cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False)
    return (mm(bb.GetLeft()) - OX, mm(bb.GetTop()) - OY, mm(bb.GetRight()) - OX, mm(bb.GetBottom()) - OY)


for r, f in FP.items():
    obst.append(cbox(f) + (r,))
    for it in f.GraphicalItems():           # LABEL texts such as "PWR", "OUT EN"
        if it.GetClass() == "PCB_TEXT" and it.GetLayer() == pcbnew.F_SilkS and it.IsVisible():
            bb = it.GetBoundingBox()
            obst.append((mm(bb.GetLeft()) - OX, mm(bb.GetTop()) - OY, mm(bb.GetRight()) - OX, mm(bb.GetBottom()) - OY, "lbl"))


def overlap(a, c):
    w = min(a[2], c[2]) - max(a[0], c[0])
    h = min(a[3], c[3]) - max(a[1], c[1])
    return w * h if w > 0 and h > 0 else 0.0


def cost(bx, own):
    if bx[0] < 0.7 or bx[1] < 0.7 or bx[2] > W - 0.7 or bx[3] > H - 0.7:
        return 1e6
    return sum(overlap(bx, o) for o in obst if o[4] != own)


def choose(f, s, pref, size=1.0, g=0.3):
    """Nearest collision-free spot around the courtyard: preferred sides first, then a grid search."""
    c = cbox(f)
    mx, my = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2
    w = CW * size * len(s) + 0.15
    h = 1.2 * size
    cand = {
        "A": (mx, c[1] - g - h / 2, 0), "B": (mx, c[3] + g + h / 2, 0),
        "R": (c[2] + g + w / 2, my, 0), "L": (c[0] - g - w / 2, my, 0),
        "l": (c[0] - g - h / 2, my, 90), "r": (c[2] + g + h / 2, my, 90),
        "a": (mx, c[1] - g - w / 2, 90), "b": (mx, c[3] + g + w / 2, 90),
    }
    own = f.GetReference()
    best = None
    for key in pref:
        x, y, rot = cand[key]
        bx = tbox(s, x, y, size, rot)
        cst = cost(bx, own)
        if cst == 0:
            return (0, x, y, rot, bx, key)
        if best is None or cst < best[0]:
            best = (cst, x, y, rot, bx, key)
    found = None
    for rot in (0, 90):
        tw, th = (w, h) if rot == 0 else (h, w)
        x = c[0] - tw / 2 - 5.0
        while x <= c[2] + tw / 2 + 5.0:
            y = c[1] - th / 2 - 5.0
            while y <= c[3] + th / 2 + 5.0:
                bx = tbox(s, x, y, size, rot)
                if overlap(bx, c + (own,)) == 0 and cost(bx, own) == 0:
                    dx = max(c[0] - bx[2], bx[0] - c[2], 0)
                    dy = max(c[1] - bx[3], bx[1] - c[3], 0)
                    d = (dx * dx + dy * dy) ** 0.5 + 0.15 * (abs(x - mx) + abs(y - my)) + (0.4 if rot else 0)
                    if found is None or d < found[0]:
                        found = (d, x, y, rot, bx)
                y += 0.3
            x += 0.3
    if found and found[0] < 6.0:
        return (0, found[1], found[2], found[3], found[4], "grid")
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
    fld.SetPosition(P(x, y))


def key(r):
    m = re.match("([A-Za-z]+)([0-9]*)", r)
    order = {"J": 0, "U": 1, "Q": 2, "M": 2, "TP": 3, "JP": 4, "F": 5, "H": 9}
    return (order.get(m.group(1), 6), m.group(1), int(m.group(2) or 0))


SHORT = {"TP23": "E_STIM", "TP24": "E_RET"}
FIXREF = {"J2": (28.4, 14.4, 0), "J1": (94.0 + E, 12.9, 0)}
bad = []
for r in sorted(FP, key=key):
    f = FP[r]
    if r.startswith("H"):
        f.Reference().SetVisible(False)
        continue
    istp = r.startswith("TP")
    pref = ["A", "B", "R", "L", "l", "r"] if not istp else ["A", "R", "L", "B"]
    cst, x, y, rot, bx, k2 = choose(f, r, pref)
    if r in FIXREF:
        x, y, rot = FIXREF[r]
        cst, bx = 0, tbox(r, x, y, 1.0, rot)
    setfield(f.Reference(), x, y, rot)
    obst.append(bx + ("ref",))
    if cst > 0:
        bad.append((r, "ref", round(cst, 2)))
    if istp:
        v = SHORT.get(r, f.GetValue())
        cst, x, y, rot, bx, k2 = choose(f, v, ["B", "R", "L", "A"])
        if r in SHORT:
            f.Value().SetVisible(False)
            f.Value().SetLayer(pcbnew.F_Fab)
            text(v, x, y, 1.0, rot)
            obst.pop()
        else:
            setfield(f.Value(), x, y, rot)
        obst.append(bx + ("val",))
        if cst > 0:
            bad.append((r, "value " + v, round(cst, 2)))
print("labels with residual overlap:", bad)

# ---------------- title block, fill, save -----------------------------------------------------------------
tb = b.GetTitleBlock()
tb.SetTitle("STIM Rev 1 channel PCB (placed, unrouted)")
tb.SetDate("2026-11-10")
tb.SetRevision("2.1.0-dev")
tb.SetComment(2, "Placement 2026-11-10: FPGA island left of the 7.0 mm barrier (U43/U44), LV power top left, HV input top right, electrodes right")
filler = pcbnew.ZONE_FILLER(b)
filler.Fill(b.Zones())
pcbnew.SaveBoard(dst, b)
print("zones:", [(z.GetZoneName(), round(z.GetFilledArea() / 1e12, 1)) for z in b.Zones() if not z.GetIsRuleArea()])
