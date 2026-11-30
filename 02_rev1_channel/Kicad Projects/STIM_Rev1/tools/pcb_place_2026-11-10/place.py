"""Placement for STIM Rev 1. usage: place.py board_in board_out
Board coordinates: origin = board top-left, mm. Page = board + (OX, OY)."""
import sys, pcbnew
src, dst = sys.argv[1:3]
OX, OY = 150.0, 100.0
W, H = 138.0, 100.0
E = 8.0      # east blocks (buffer, read-back, pump, HV input, output) sit 8 mm further right than the first pass
b = pcbnew.LoadBoard(src)
FP = {f.GetReference(): f for f in b.GetFootprints()}
MM = pcbnew.FromMM
placed = set()


def put(ref, x, y, rot=None, page=False):
    f = FP[ref]
    if not page:
        x, y = x + OX, y + OY
    f.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
    if rot is not None:
        f.SetOrientationDegrees(rot)
    placed.add(ref)


def shift(refs, dx, dy):
    for r in refs:
        f = FP[r]
        p = f.GetPosition()
        f.SetPosition(pcbnew.VECTOR2I(p.x + MM(dx), p.y + MM(dy)))
        placed.add(r)


# ---- user's groups, moved as groups ------------------------------------------------------------------
# HV input (top right). C2/C3, R23/R24, TP2/TP4 trade places so +HV stays right and -HV left (no crossover).
shift(["J1", "TP10"], 18 + E, 0)
shift(["F2", "RSN1"], 17.4 + E, 0)   # 0.6 mm wider: fused-rail pad to the C2/C3 GND pad was 1.0 mm (< 1.5 mm rule)
shift(["F1", "RSP1"], 18.6 + E, 0)
put("C3", 252.0 + E, 116.4, 90, page=True)
put("R24", 255.6 + E, 116.4, 90, page=True)
put("R23", 260.4 + E, 116.4, 90, page=True)
put("C2", 264.0 + E, 116.4, 90, page=True)
put("TP4", 252.0 + E, 122.8, page=True)
put("TP2", 264.0 + E, 122.8, page=True)
# Aux input, DC-DC, +/-9 V LDOs (top left of the board side)
shift(["J2", "U32", "C38", "D8", "R62", "TP7", "U30", "U31", "C32", "C33", "C34", "C35", "C36", "C37",
       "R30", "R31", "R32", "R33"], -5, 0)
# Clamp + buffer
shift(["RS1", "D3", "D4", "U3", "C30", "C31", "RF3", "RG3"], 42.6 + E, 15)
# Output: PhotoMOS, bypass headers, J4, TVS, divider
shift(["J4", "U4", "U5", "JP5", "JP6", "RSHR1", "Q20", "R22", "D5", "R20A1", "R20B1", "R21", "C21"], 10 + E, 32.46)

# ---- [13] +5V / +3V3 LDOs: same cluster shape as U30 ---------------------------------------------------
for u, cin, cout, cnr, rt, rb, x in (("U46", "C120", "C122", "C121", "R91", "R92", 218.2),
                                     ("U47", "C123", "C125", "C124", "R93", "R94", 225.4)):
    put(u, x, 116.6, 90, page=True)
    put(cin, x - 3.0, 114.8, -90, page=True)
    put(cout, x - 3.0, 118.4, 90, page=True)
    put(cnr, x + 0.8, 112.4, 0, page=True)
    put(rt, x - 2.4, 121.0, 0, page=True)
    put(rb, x + 0.78, 121.0, 0, page=True)
# rail test loops in one row under the regulators
for ref, x in (("TP6", 46.0), ("TP9", 51.0), ("TP5", 56.0), ("TP8", 61.0), ("TP36", 68.2), ("TP37", 75.4)):
    put(ref, x, 26.6, 0)

# ---- [5]/[10] FPGA island, isolators, bypass header ----------------------------------------------------
BX = 22.0  # barrier centre line
put("U43", BX, 46.0, 0)
put("U44", BX, 61.0, 0)
put("J3", BX - 15.54, 44.61, 0)
put("J5", BX + 14.5, 44.61, 0)
put("C100", BX - 7.6, 42.2, -90)
put("C102", BX - 7.6, 57.2, -90)
put("C101", BX + 7.6, 42.2, -90)
put("C103", BX + 7.6, 57.2, -90)
put("R86", BX + 8.4, 47.91, 180)
put("R95", BX + 8.4, 62.91, 180)
put("JP7", BX + 7.5, 70.5, 0)
put("TP34", 4.9, 36.3, 0)
put("TP35", 13.0, 36.3, 0)
put("TP38", 13.5, 70.3, 0)

# ---- [11] DAC ------------------------------------------------------------------------------------------
put("U40", 52.0, 37.0, 180)
put("C107", 57.7, 33.2, 0)
put("C108", 61.2, 33.2, 0)
put("C109", 57.7, 36.6, 180)
put("C110", 61.2, 36.6, 180)
put("C106", 57.9, 39.4, 0)
put("C111", 47.2, 41.6, 180)
put("R81", 50.0, 43.4, 90)
put("R80", 52.0, 43.4, 90)
put("R82", 54.0, 43.4, 90)
for ref, x in (("TP33", 48.5), ("TP32", 57.5), ("TP13", 66.5), ("TP15", 75.5), ("TP16", 84.5)):
    put(ref, x, 48.0, 0)

# ---- [12] ADCs -----------------------------------------------------------------------------------------
for u, y, ain, refio, refcap10, refcap1, av1, av10, dv, tpa, tpr in (
        ("U41", 62.0, "C112", "C113", "C114", "C115", "C116", "C117", "C118", "TP30", "TP31"),
        ("U42", 79.0, "C119", "C126", "C127", "C128", "C129", "C130", "C131", "TP39", "TP40")):
    x = 52.0
    put(u, x, y, 180)
    put(ain, x + 4.0, y - 4.8, 0)
    put(refcap1, x + 5.5, y - 0.9, 0)
    put(refcap10, x + 7.9, y - 3.1, 0)
    put(refio, x + 6.4, y + 1.5, 0)
    put(av1, x + 4.3, y + 4.8, 180)
    put(av10, x + 8.0, y + 4.8, 0)
    put(dv, x - 4.3, y + 4.8, 0)
    put(tpr, x + 11.4, y + 1.6, 0)
    put(tpa, x + 10.4, y - 6.3, 0)
put("R85", 46.8, 57.6, 0)

# ---- [9] sense / read-back amplifier -------------------------------------------------------------------
SX, SY = E, 6.0
put("U22", 76.0 + SX, 66.0 + SY, -90)
put("R75", 70.5 + SX, 59.4 + SY, -90)
put("R72", 72.7 + SX, 59.4 + SY, -90)
put("R73", 74.9 + SX, 59.4 + SY, 90)
put("R70", 78.6 + SX, 59.4 + SY, 90)
put("R71", 80.9 + SX, 59.4 + SY, 90)
put("R74", 70.5 + SX, 55.6 + SY, -90)
put("R54", 67.6 + SX, 62.2 + SY, 180)
put("TP27", 75.0, 57.4, 0)
put("C94", 81.4 + SX, 64.6 + SY, 0)
put("C95", 81.4 + SX, 67.4 + SY, 0)
put("R55", 70.4 + SX, 70.6 + SY, 180)
put("TP28", 76.4, 81.4, 0)
put("R52", 76.6 + SX, 72.8 + SY, -90)
put("R51", 78.8 + SX, 72.8 + SY, 90)
put("U29", 79.8 + SX, 77.4 + SY, 0)
put("R50", 76.2 + SX, 76.6 + SY, 0)
put("R53", 82.6 + SX, 71.6 + SY, 0)
put("TP29", 93.0, 81.6, 0)

# ---- [7] Howland pump (HV) -----------------------------------------------------------------------------
put("Q1", 98.5 + E, 32.3, 90)
put("Q2", 117.5 + E, 32.3, 90)
put("R6", 93.0 + E, 39.6, 90)
put("R5", 93.0 + E, 45.2, 90)
put("JP2", 89.5 + E, 41.0, 180)
put("RB2", 89.5 + E, 45.4, -90)
put("R1", 123.0 + E, 39.6, -90)
put("R2", 123.0 + E, 45.2, -90)
put("JP1", 126.5 + E, 38.46, 0)
put("RB1", 126.5 + E, 45.4, -90)
put("C1", 107.0 + E, 41.9, 180)
put("R4", 98.6 + E, 46.3, 180)
put("D2", 102.6 + E, 46.3, 180)
put("TP17", 107.0 + E, 46.3, 0)
put("D1", 111.4 + E, 46.3, 180)
put("R3", 115.4 + E, 46.3, 180)
put("U2", 107.0 + E, 52.6, 0)
put("R7", 112.8 + E, 53.24, 0)
put("U1", 113.8 + E, 57.6, 0)
put("C40", 117.6 + E, 54.0, 90)
put("TP19", 120.6 + E, 50.6, 0)
put("TP20", 97.5 + E, 51.0, 0)
put("TP18", 108.6 + E, 58.6, 0)

# ---- [8] limiter, LED drive ----------------------------------------------------------------------------
put("M1", 103.5 + E, 80.5, 180)
put("RLIM1", 107.5 + E, 80.5, -90)
put("M2", 111.5 + E, 80.5, 0)
put("TP22", 116.0 + E, 81.0, 0)
put("TP21", 98.6 + E, 80.5, 0)
put("JP4", 106.2 + E, 86.0, 90)
put("D6", 91.5 + E, 64.0, 0)
put("RLED1", 91.5 + E, 67.9, 0)
put("TP14", 89.5 + E, 72.5, 0)
put("TP26", 94.0 + E, 72.5, 0)
put("TP23", 119.0 + E, 86.0, 0)   # ELECTRODE_STIM
put("TP24", 118.0 + E, 58.6, 0)   # ELECTRODE_RET
put("TP25", 104.0 + E, 60.0, 0)   # RET_SHUNT

# ---- ground loops, holes -------------------------------------------------------------------------------
put("TP11", 30.0, 83.0, 0)
put("TP12", 96.5, 91.5, 0)
put("H1", 5.0, 5.0, 0)
put("H2", W - 5.0, 5.0, 0)
put("H3", 5.0, H - 5.0, 0)
put("H4", W - 5.0, H - 5.0, 0)

missing = sorted(set(FP) - placed)
print("not placed:", missing)

# ---- board outline -------------------------------------------------------------------------------------
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts and d.GetClass() == "PCB_SHAPE":
        d.SetStart(pcbnew.VECTOR2I(MM(OX), MM(OY)))
        d.SetEnd(pcbnew.VECTOR2I(MM(OX + W), MM(OY + H)))
pcbnew.SaveBoard(dst, b)
