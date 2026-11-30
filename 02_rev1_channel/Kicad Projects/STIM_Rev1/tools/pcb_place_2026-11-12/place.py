"""Compact re-placement of STIM Rev 1 (2026-11-12). usage: place.py board_in board_out fp_lib_dir
Board coordinates: origin = board top-left, mm, y down. Page = board + (OX, OY).
Record only: do not re-run over a routed board."""
import sys, math, pcbnew

src, dst, fplib = sys.argv[1:4]
OX, OY = 150.0, 100.0
W, H = 100.0, 74.0
RC = 4.0                      # corner radius = mounting-hole offset (fillet concentric with the M3 hole)
BX = 19.0                     # isolation barrier centre line (vertical leg)
GAP = 7.1
YB = 30.05                    # isolation barrier centre line (horizontal leg, above the FPGA island)
b = pcbnew.LoadBoard(src)

# SaveBoard() also rewrites <dst>.kicad_pro from the loaded board: the input board must have the project's
# .kicad_pro / .kicad_dru beside it (same basename) or the net classes are lost and DRC / zone fills ignore the HV rules.
assert len(b.GetDesignSettings().m_NetSettings.GetNetclasses()) > 1, "no net classes: put the .kicad_pro beside " + src
FP = {f.GetReference(): f for f in b.GetFootprints()}
MM, mm = pcbnew.FromMM, pcbnew.ToMM
placed = set()


def put(ref, x, y, rot=0):
    """Place footprint origin at board (x, y)."""
    f = FP[ref]
    f.SetOrientationDegrees(rot)
    f.SetPosition(pcbnew.VECTOR2I(MM(x + OX), MM(y + OY)))
    placed.add(ref)


def putc(ref, x, y, rot=0):
    """Place so the courtyard centre lands on board (x, y)."""
    put(ref, x, y, rot)
    f = FP[ref]
    f.BuildCourtyardCaches()
    cy = f.GetCourtyard(pcbnew.F_CrtYd)
    bb = cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False)
    cx, cyy = mm(bb.Centre().x) - OX, mm(bb.Centre().y) - OY
    put(ref, 2 * x - cx, 2 * y - cyy, rot)


def pad(ref, num):
    f = FP[ref]
    for p in f.Pads():
        if p.GetNumber() == num:
            q = p.GetPosition()
            return mm(q.x) - OX, mm(q.y) - OY
    raise KeyError(ref + "." + num)


# ---------------- test points: loops only where a scope hook is needed -----------------------------------------
LOOPS = {"TP10", "TP11", "TP12",            # GND clips for the scope
         "TP14",                            # ISO_ENABLE (trigger)
         "TP16", "TP17", "TP19", "TP20",    # DAC_BUF, PUMP_OUT, bootstrapped PUMP_V+ / PUMP_V-
         "TP23", "TP25",                    # ELECTRODE_STIM, RET_SHUNT (10 ohm: current waveform)
         "TP27", "TP28"}                    # I_RETURN_ADC, V_ELEC_ADC (read-back vs ADC sampling)
PADFP = "TestPoint_Pad_D1.2mm"
for r in sorted(FP):
    if not r.startswith("TP") or r in LOOPS:
        continue
    old = FP[r]
    new = pcbnew.FootprintLoad(fplib, PADFP)
    new.SetFPID(pcbnew.LIB_ID("STIM_Rev1", PADFP))
    new.SetParent(b)
    new.SetPath(old.GetPath())
    new.SetSheetname(old.GetSheetname())
    new.SetSheetfile(old.GetSheetfile())
    new.SetReference(r)
    new.SetValue(old.GetValue())
    for fld in old.GetFields():
        n = fld.GetName()
        if n in ("Reference", "Value", "Footprint"):
            continue
        new.SetField(n, fld.GetText())
        nf = new.GetField(n)
        if nf:
            nf.SetVisible(False)
    new.SetField("Description", "test pad 1.2 mm (bare copper)")
    new.SetField("Note", "bench probe pad")
    new.SetExcludedFromBOM(True)
    new.SetExcludedFromPosFiles(True)
    new.SetPosition(old.GetPosition())
    netcode = list(old.Pads())[0].GetNetCode()
    for p in new.Pads():
        p.SetNetCode(netcode)
    b.Remove(old)
    b.Add(new)
    FP[r] = new

# ================= FPGA island (bottom left) and isolators ======================================================
put("J3", 4.78, 39.94, 0)                 # courtyard x 0.8..10.8, y 34.3..63.4
put("U43", BX, 40.6, 0)
put("U44", BX, 52.3, 0)
putc("C100", 12.06, 37.4, 90)
putc("C102", 12.06, 49.1, 90)
putc("TP34", 12.9, 59.8)                  # +3V3_FPGA
putc("TP38", 12.9, 62.4)                  # FAULT_N (spare reverse channel, no J3 pin)
putc("TP35", 12.9, 65.0)                  # GND_FPGA
# board side of the isolators
putc("C101", 26.3, 36.8, 90)
putc("R86", 26.3, 42.2, 90)
putc("C103", 26.3, 48.5, 90)
putc("R95", 26.3, 53.9, 90)
putc("JP7", 24.7, 62.0, 0)
put("J5", 31.6, 40.64, 0)                 # courtyard x 27.9..37.9, y 35.0..64.1

# ================= LV power (top left) ==========================================================================
put("J2", 16.48, 5.74, 180)               # +12 V aux in, wire entry from the top edge
put("U32", 22.24, 2.14, 0)                # A1212S, courtyard x 20.4..41.0
putc("C38", 22.6, 10.4, 0)
for u, cin, cout, cnr, rt, rb, x in (("U31", "C35", "C36", "C37", "R32", "R33", 12.4),
                                     ("U30", "C32", "C33", "C34", "R30", "R31", 19.4),
                                     ("U46", "C120", "C122", "C121", "R91", "R92", 26.4),
                                     ("U47", "C123", "C125", "C124", "R93", "R94", 33.4)):
    yu = 17.3
    put(u, x, yu, 90)
    put(cin, x - 3.0, yu - 1.8, -90)
    put(cout, x - 3.0, yu + 1.8, 90)
    put(cnr, x + 0.8, yu - 4.2, 0)
    put(rt, x - 2.4, yu + 4.4, 0)
    put(rb, x + 0.78, yu + 4.4, 0)
putc("D8", 38.4, 13.6, 90)
putc("R62", 38.4, 18.2, 90)
# rail test pads in one row, GND loop at the end
# rail test pads: one column on the left edge, labels to the right, GND loop at the bottom
for i, ref in enumerate(("TP7", "TP5", "TP6", "TP8", "TP9", "TP36", "TP37")):
    putc(ref, 1.9, 9.2 + 2.2 * i)
putc("TP11", 2.6, 25.3)

# ================= DAC (top middle, between the LV supplies and the HV input) ======================================
XD, YD = 47.0, 6.0
put("U40", XD, YD, 180)                   # SPI pins left, DAC_CMD / rails right
put("C107", XD + 5.7, YD - 3.8, 0)       # same pattern as the 2026-11-10 placement
put("C108", XD + 9.2, YD - 3.8, 0)
put("C109", XD + 5.7, YD - 0.4, 180)
put("C110", XD + 9.2, YD - 0.4, 180)
put("C106", XD + 5.9, YD + 2.4, 0)
put("C111", XD - 4.8, YD + 4.6, 180)
put("R81", XD - 2.0, YD + 6.4, 90)
put("R80", XD, YD + 6.4, 90)
put("R82", XD + 2.0, YD + 6.4, 90)
putc("TP32", XD + 9.8, YD + 2.6)          # DAC_VREF
putc("TP33", XD + 4.6, YD + 6.2)          # DAC_ALERT

# ================= ADCs (column under the DAC) ===================================================================
XA = 45.0
for u, y, ain, refio, refcap10, refcap1, av1, av10, dv, tpa, tpr in (
        ("U41", 22.0, "C112", "C113", "C114", "C115", "C116", "C117", "C118", "TP30", "TP31"),
        ("U42", 34.0, "C119", "C126", "C127", "C128", "C129", "C130", "C131", "TP39", "TP40")):
    put(u, XA, y, 180)
    put(ain, XA + 4.0, y - 4.8, 0)
    put(refcap1, XA + 5.5, y - 0.9, 0)
    put(refcap10, XA + 7.9, y - 3.1, 0)
    put(refio, XA + 6.4, y + 1.5, 0)
    put(av1, XA + 4.3, y + 4.8, 180)
    put(av10, XA + 8.0, y + 4.8, 0)
    put(dv, XA - 4.3, y + 4.8, 0)
    putc(tpr, XA + 10.9, y + 1.6)
    putc(tpa, XA + 10.6, y - 5.2)
putc("R85", XA - 4.3, 29.0, 0)

# ================= input clamp + buffer (between DAC and pump) ===================================================
XB, YBUF = 64.2, 27.0
put("U3", XB, YBUF, 0)
putc("RS1", XB - 5.6, YBUF + 3.0, 90)
putc("D3", XB - 2.6, YBUF + 3.6, 180)
putc("D4", XB + 1.6, YBUF + 3.6, 0)
putc("RF3", XB + 3.3, YBUF - 0.4, 90)
putc("RG3", XB + 5.1, YBUF - 0.4, 90)
putc("C30", XB - 0.2, YBUF - 3.0, 0)
putc("C31", XB - 4.2, YBUF - 0.2, 90)
putc("TP13", XB - 4.0, YBUF - 3.4)        # DAC_CMD pad
putc("TP15", XB - 2.6, YBUF + 6.4)        # DAC_CLAMP pad
putc("TP16", XB + 6.0, YBUF + 4.8)        # DAC_BUF loop

# ================= HV input (top right), user's group geometry kept, -HV left / +HV right =====================
DX = -36.5
put("J1", 121.08 + DX, 5.8, 180)
put("F2", 105.0 + DX, 7.0, -90)
put("F1", 127.0 + DX, 7.0, -90)
put("RSN1", 105.0 + DX, 15.6, 90)
put("RSP1", 127.0 + DX, 15.6, -90)
put("C3", 110.0 + DX, 16.4, 90)
put("R24", 113.6 + DX, 16.4, 90)
put("R23", 118.4 + DX, 16.4, 90)
put("C2", 122.0 + DX, 16.4, 90)
putc("TP4", 64.8, 16.0)                  # -HV pad
putc("TP2", 94.4, 14.4)                  # +HV pad
putc("TP10", 73.2, 22.4)                  # GND loop (scope ground for the pump)

# ================= Howland pump, SLYY054 Fig. 4 arrangement ======================================================
# MJD340 (Q2, +HV) above the INA149, MJD350 (Q1, -HV) below it, collector tabs facing out into the pours,
# emitter legs on the INA149 V+ (pin 7) and V- (pin 4) pins. Bias string in one column to the right,
# top to bottom: R1 R2 [Q2 base] R3 D1 [PUMP_OUT] D2 R4 [Q1 base] R5 R6, as drawn in the app note.
XU, YU = 82.0, 34.6
put("U2", XU, YU, 0)
put("Q2", XU + 1.2, YU - 9.3, 90)         # legs down: base (XU-1.08), emitter (XU+3.48) over pin 7
put("Q1", XU - 1.2, YU + 9.3, 270)        # legs up: emitter (XU-3.48) under pin 4, base (XU+1.08)
XC = XU + 9.8
# row pitch 3.3 mm where an HV_POS / HV_NEG pad sits over an HV_OUT pad (1.75 mm pads + 1.5 mm rule)
putc("R1", XC, YU - 13.4, 0)
putc("R2", XC, YU - 10.1, 0)
putc("R3", XC, YU - 6.8, 0)
putc("D1", XC, YU - 3.6, 90)
putc("R7", XC, YU + 0.0, 0)               # 1.00k sense, PUMP_OUT -> I_SENSE
putc("D2", XC, YU + 3.6, 90)
putc("R4", XC, YU + 6.8, 0)
putc("R5", XC, YU + 10.1, 0)
putc("R6", XC, YU + 13.4, 0)
# second column: bench-bias jumpers / resistors vertical (pads >= 1.5 mm from the HV_OUT column), U1, C40, C1
XC2 = XU + 14.6
putc("JP1", XC2, 23.0, 0)                 # pin 1 +HV top, pin 2 BENCH_BIAS_P
putc("RB1", XC2 - 0.2, 28.75, 270)        # BENCH_BIAS_P top, Q2_BASE bottom
putc("U1", XC2 - 0.4, 33.05, 0)
putc("C40", XC2 - 0.4, 35.8, 0)
putc("C1", XC2 - 0.2, 38.0, 0)
putc("RB2", XC2 - 0.2, 41.75, 90)         # Q1_BASE top, BENCH_BIAS_N bottom
putc("JP2", XC2, 47.4, 180)               # BENCH_BIAS_N top, -HV bottom
putc("TP17", XU + 5.6, YU + 0.64)         # PUMP_OUT loop, on U2 pin 6
putc("TP19", XU - 5.6, YU - 7.0)          # PUMP_V+ loop
putc("TP20", XU - 7.4, YU + 5.0)          # PUMP_V- loop
putc("TP18", XU + 5.6, YU + 4.0)          # PUMP_REF pad

# ================= output: PhotoMOS aligned with J4, limiter under them (bottom right) ==========================
put("J4", 94.3, 59.1, 90)                 # pin 2 RET y 53.72, pin 1 STIM y 58.8; wires exit the right edge
put("U5", 83.5, 55.3, 0)                  # RET switch: pin 4 on J4.2
put("U4", 83.5, 60.37, 0)                 # STIM switch: pin 4 on J4.1
putc("JP6", 82.8, 50.95, 90)              # RET-RET_SHUNT bypass, over U5
putc("TP24", 87.1, 49.9)                  # ELECTRODE_RET pad
putc("D5", 88.4, 67.0, 90)                # TVS STIM-GND beside J4.1
putc("TP23", 92.8, 64.0)                  # ELECTRODE_STIM loop
YL = 66.3
putc("M2", 82.4, YL, 180)
putc("RLIM1", 78.6, YL, 90)
putc("M1", 74.4, YL, 0)
putc("JP4", 75.6, 71.2, 90)               # limiter bypass I_SENSE-LIM_OUT
putc("JP5", 82.4, 71.2, 90)               # switch bypass LIM_OUT-STIM
putc("TP22", 88.4, 72.0)                  # LIM_OUT pad
putc("TP21", 70.4, 70.0)                  # I_SENSE pad
# return shunt (LV side of U5)
putc("RSHR1", 76.6, 52.6, 0)
putc("TP25", 72.0, 51.0)                  # RET_SHUNT loop
# V_ELEC divider from STIM back to the read-back amp
putc("R20A1", 68.2, 66.4, 180)            # in line: STIM | R20A1 | VDIV_MID | R20B1 | V_ELEC_DIV | R21 | VMID
putc("R20B1", 63.4, 66.4, 180)
putc("R21", 58.6, 66.4, 180)
putc("C21", 58.6, 69.6, 0)
# PhotoMOS LED drive (LV) on the LED side of U4 / U5
putc("D6", 76.2, 58.0, 0)
putc("RLED1", 76.4, 61.2, 0)
putc("Q20", 71.2, 60.6, 0)
putc("R22", 68.2, 60.6, 90)
putc("TP26", 66.0, 63.0)                  # PMOS_LED_K pad
putc("TP14", 67.6, 56.4)                  # ENABLE loop
putc("TP12", 64.6, 71.2)                  # GND loop (output / read-back side)

# ================= read-back amplifier and VMID reference (middle, under the ADCs) ==============================
XS, YS = 53.0, 50.0
put("U22", XS, YS, -90)
putc("R75", XS - 5.5, YS - 6.6, 90)
putc("R72", XS - 3.3, YS - 6.6, 90)
putc("R73", XS - 1.1, YS - 6.6, 90)
putc("R70", XS + 2.6, YS - 6.6, 90)
putc("R71", XS + 4.9, YS - 6.6, 90)
putc("R74", XS - 5.5, YS - 2.8, 90)
putc("R54", XS - 6.0, YS + 0.6, 0)
putc("C94", XS + 5.4, YS - 1.4, 0)
putc("C95", XS + 5.4, YS + 1.4, 0)
putc("R55", XS - 5.0, YS + 4.6, 0)
putc("R52", XS + 1.0, YS + 6.6, 90)
putc("R51", XS + 2.8, YS + 6.6, 90)
putc("U29", XS + 3.8, YS + 11.0, 0)
putc("R50", XS - 0.2, YS + 10.6, 0)
putc("R53", XS + 6.6, YS + 5.6, 0)
putc("TP27", XS - 9.0, YS + 10.0)         # I_RETURN_ADC loop
putc("TP28", XS - 5.0, YS + 10.0)         # V_ELEC_ADC loop
putc("TP29", XS + 8.4, YS + 11.0)         # VMID_REF pad

# ================= mounting holes, silkscreen symbols (moved by finish.py) =======================================
put("H1", RC, RC)
put("H2", W - RC, RC)
put("H3", RC, H - RC)
put("H4", W - RC, H - RC)

missing = sorted(r for r in FP if r not in placed and not r.startswith("SYM"))
print("not placed:", missing)

# ---------------- outline: rectangle with corner fillets concentric to the holes ---------------------------------
for d in list(b.GetDrawings()):
    if d.GetLayer() == pcbnew.Edge_Cuts:
        b.Remove(d)


def edge_seg(x0, y0, x1, y1):
    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pcbnew.VECTOR2I(MM(x0 + OX), MM(y0 + OY)))
    s.SetEnd(pcbnew.VECTOR2I(MM(x1 + OX), MM(y1 + OY)))
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(MM(0.1))
    b.Add(s)


def edge_arc(cx, cy, a0):
    """quarter arc of radius RC centred on the hole, from angle a0 (deg, y down) through a0+45 to a0+90"""
    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_ARC)
    pts = []
    for a in (a0, a0 + 45, a0 + 90):
        t = math.radians(a)
        pts.append(pcbnew.VECTOR2I(MM(cx + RC * math.cos(t) + OX), MM(cy + RC * math.sin(t) + OY)))
    s.SetArcGeometry(*pts)
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(MM(0.1))
    b.Add(s)


edge_seg(RC, 0, W - RC, 0)
edge_seg(W, RC, W, H - RC)
edge_seg(W - RC, H, RC, H)
edge_seg(0, H - RC, 0, RC)
edge_arc(W - RC, RC, 270)        # top right
edge_arc(W - RC, H - RC, 0)      # bottom right
edge_arc(RC, H - RC, 90)         # bottom left
edge_arc(RC, RC, 180)            # top left

# remove the old zones (finish.py redraws them) and the old silkscreen graphics/text
for z in list(b.Zones()):
    b.Remove(z)
for d in list(b.GetDrawings()):
    if d.GetLayer() == pcbnew.F_SilkS:
        b.Remove(d)
pcbnew.SaveBoard(dst, b)
