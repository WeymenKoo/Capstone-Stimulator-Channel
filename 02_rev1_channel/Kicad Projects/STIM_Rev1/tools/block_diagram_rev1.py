"""STIM Rev 1 block diagram (datapath style) -> Documentation/rev1_block_diagram.{pdf,png}.

Content is taken from the kicad-cli netlist and the schematic design notes (2026-11-08,
after the power-rail simplification). Re-run after schematic changes:
    python tools/block_diagram_rev1.py
Tags: [DS] datasheet, [H] hand calc, [N] ngspice. Supply currents are typical unless marked max.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "Documentation", "rev1_block_diagram")

# ---- palette ---------------------------------------------------------------
C_FPGA = "#E3EEF9"   # FPGA side of the barrier
C_LV = "#F1F1F1"     # board low-voltage analog / digital
C_HV = "#FCE6D2"     # +/-HV floating analog
C_PWR = "#E5F3DF"    # power conversion
EDGE = "#333333"
SIG = "#111111"      # analog signal
BUS = "#1F5FA8"      # SPI bus
CTL = "#7A3FA0"      # control
PWR = "#B03030"      # power rails
MONO = "DejaVu Sans Mono"

fig = plt.figure(figsize=(16.54, 11.69))  # A3 landscape
ax = fig.add_axes([0.01, 0.01, 0.98, 0.98])
ax.set_xlim(0, 100)
ax.set_ylim(0, 70)
ax.axis("off")
fig.canvas.draw()
R = fig.canvas.get_renderer()


def _fits(texts, x0, x1, y0):
    for t in texts:
        bb = t.get_window_extent(R).transformed(ax.transData.inverted())
        if bb.x0 < x0 or bb.x1 > x1 or bb.y0 < y0:
            return False
    return True


def block(x0, y0, x1, y1, tag, title, lines, fill, fs=7.6, dashed=False):
    """Box with '[sheet]' tag, bold title and body lines. Lines starting with 'PWR' are drawn
    red; lines starting with '>' are drawn in monospace (net names). Font shrinks to fit."""
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0,
                                boxstyle="round,pad=0,rounding_size=0.6", fc=fill, ec=EDGE,
                                lw=1.3, ls="--" if dashed else "-", zorder=2))
    while True:
        drawn = []
        y = y1 - 0.9
        if tag:
            drawn.append(ax.text(x1 - 0.5, y, tag, ha="right", va="top", fontsize=fs - 0.6,
                                 color="#666", zorder=5))
        drawn.append(ax.text(x0 + 0.6, y, title, ha="left", va="top", fontsize=fs + 0.8,
                             weight="bold", zorder=5))
        y -= (fs + 0.8) * 0.175 + 0.55
        for ln in lines:
            kw = dict(ha="left", va="top", fontsize=fs, zorder=5)
            if ln.startswith("PWR"):
                kw.update(color=PWR, weight="bold")
            if ln.startswith(">"):
                ln = ln[1:]
                kw.update(family=MONO, fontsize=fs - 0.6)
            if ln.startswith("*"):
                ln = ln[1:]
                kw.update(weight="bold")
            if ln == "":
                y -= fs * 0.09
                continue
            drawn.append(ax.text(x0 + 0.6, y, ln, **kw))
            y -= fs * 0.168
        if _fits(drawn, x0 + 0.2, x1 - 0.2, y0 + 0.2) or fs < 5.0:
            return
        for t in drawn:
            t.remove()
        fs -= 0.2


def arrow(p0, p1, label="", color=SIG, ls="-", lw=1.6, both=False, lpos=0.5, loff=(0, 0.55),
          lha="center", lfs=7.0, width=None, mono=True):
    ax.annotate("", xy=p1, xytext=p0, zorder=3,
                arrowprops=dict(arrowstyle="<|-|>" if both else "-|>", color=color, lw=lw,
                                ls=ls, mutation_scale=11, shrinkA=0, shrinkB=0))
    mx = p0[0] + (p1[0] - p0[0]) * lpos
    my = p0[1] + (p1[1] - p0[1]) * lpos
    if label:
        ax.text(mx + loff[0], my + loff[1], label, ha=lha, va="bottom", fontsize=lfs,
                color=color, family=MONO if mono else None, zorder=6,
                bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.85))
    if width:  # datapath bus-width slash
        ax.plot([mx - 0.35, mx + 0.35], [my - 0.45, my + 0.45], color=color, lw=1.2, zorder=4)
        ax.text(mx + 0.2, my - 0.55, str(width), fontsize=6.5, color=color, va="top",
                ha="left", zorder=6)


def poly(pts, label="", color=SIG, ls="-", lw=1.6, lidx=0, loff=(0, 0.45), lha="center",
         lfs=7.0, mono=True):
    """Orthogonal wire through pts, arrow head on the last segment."""
    for a, b in zip(pts[:-2], pts[1:-1]):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw, ls=ls, zorder=3,
                solid_capstyle="butt")
    arrow(pts[-2], pts[-1], color=color, ls=ls, lw=lw)
    if label:
        a, b = pts[lidx], pts[lidx + 1]
        ax.text((a[0] + b[0]) / 2 + loff[0], (a[1] + b[1]) / 2 + loff[1], label, ha=lha,
                va="bottom", fontsize=lfs, color=color, family=MONO if mono else None,
                zorder=6, bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.85))


# ---- title -----------------------------------------------------------------
ax.text(1, 69.3, "STIM Rev 1 - single stimulator channel: block diagram", fontsize=15,
        weight="bold", va="top")
ax.text(1, 67.2, "JY063 / ELEC 491  |  KiCad schematic 2.1.0-dev, 2026-11-08 (after power-rail "
        "simplification)  |  [n] = schematic sheet  |  currents typical unless noted",
        fontsize=8.5, va="top", color="#444")

# ---- domain backgrounds ------------------------------------------------------
ax.add_patch(Rectangle((0.4, 11.6), 26.0, 34.4, fc="#F5F9FD", ec="none", zorder=0))
ax.add_patch(Rectangle((61.6, 11.6), 38.0, 34.4, fc="#FEF6EE", ec="none", zorder=0))
ax.text(0.9, 45.4, "FPGA SIDE (GND_FPGA)", fontsize=7.5, color="#1F5FA8", weight="bold")
ax.text(30.6, 45.4, "BOARD LOW-VOLTAGE SIDE (GND)", fontsize=7.5, color="#555", weight="bold")
ax.text(62.1, 45.4, "HIGH-VOLTAGE ANALOG (+/-100 V, floating pump rails)", fontsize=7.5,
        color="#B05A10", weight="bold")

# ---- isolation barrier -------------------------------------------------------
BX = 26.4
for ya, yb in ((10.6, 13.0), (44.0, 46.8)):
    ax.plot([BX, BX], [ya, yb], color="#1F5FA8", lw=2.2, ls=(0, (4, 2.5)), zorder=1)
ax.text(BX, 10.4, "ISOLATION BARRIER\n5 kVrms reinforced", ha="center", va="top", fontsize=7,
        color="#1F5FA8", weight="bold")

# ---- tall left/right blocks ---------------------------------------------------
block(1, 13, 9, 44, "ext.", "FPGA host", [
    "Red Pitaya", "(off-board)", "",
    "*Role", "SPI master:", "1 bus,", "3 chip selects", "(DAC, ADC1, ADC2)", "",
    "ENABLE out", "(low/open =", "output off)", "",
    "*Firmware", "DAC at 0 for", "3 ms after", "ENABLE;", "clear DAC when", "ENABLE drops;",
    "subtract VMID", "(TP29) in SW", "",
    "PWR: supplies", "PWR: +3V3_FPGA", "PWR: (iso side 1)",
], C_FPGA, dashed=True)

block(11, 13, 18.6, 44, "[5]", "J3", [
    "2x8 IDC", "ribbon", "header", "",
    "*Pinout", ">1 +3V3_FPGA", ">3 SCLK", ">5 MOSI", ">7 MISO", ">9 CS_DAC",
    ">11 CS_ADC", ">13 ENABLE", ">15 CS_ADC2", ">even GND_FPGA", "",
    "3.3 V logic", "", "No analog", "on J3 any", "more", "",
    "PWR: passes", "PWR: +3V3_FPGA",
], C_FPGA)

# isolator: split fill (side 1 blue / side 2 grey)
ax.add_patch(Rectangle((21, 13), BX - 21, 31, fc=C_FPGA, ec="none", zorder=1.9))
ax.add_patch(Rectangle((BX, 13), 32.2 - BX, 31, fc=C_LV, ec="none", zorder=1.9))
block(21, 13, 32.2, 44, "[10]", "Digital isolators", [
    "*U43 ISO7741FDWR", "3 fwd + 1 rev, default LOW", ">ENABLE  SCLK  MOSI  ->", ">FAULT_N <- (spare, TP38)", "",
    "*U44 ISO7741DWR", "3 fwd + 1 rev, default HIGH", ">CS_DAC CS_ADC CS_ADC2 ->", ">MISO    <-", "",
    "J3 unplugged: ENABLE low", "(switches open), all CS high", "(nothing selected)", "",
    "*J5 + JP7: bypass", "board-side twin of J3;", "JP7 disables side-2 outputs", "so FPGA can drive the", "converters directly", "",
    "PWR: side 1 +3V3_FPGA", "PWR: side 2 +3V3",
    "PWR: 0.9-1.45 mA/ch [DS]", "PWR: (~4-6 mA per IC)",
], "none")

block(91.6, 13, 99.4, 44, "[8]", "J4", [
    "ELECTRODES", "2P 5.08 mm", "HV rated", "",
    "load =", "tissue /", "test resistor", "",
    ">STIM", "(pin 1)", "", "", "", "", "", "", "", "", "", "", "",
    ">RET", "(pin 2)", "",
    "D5 TVS", "SMBJ100CA", "on STIM",
], C_HV)

# ---- forward row (command path) ------------------------------------------------
FY0, FY1 = 30, 44
block(35, FY0, 46.6, FY1, "[11]", "DAC", [
    "*U40 AD5761RBRUZ", "16-bit, range +/-5 V", "internal 2.5 V ref", "1 LSB = 153 uV",
    "= 0.15 uA at G = 1 [H]", "",
    "PWR: +9V  <= 6.5 mA [DS]", "PWR: -9V  <= 3 mA [DS]", "PWR: DVCC +3V3",
], C_LV)
block(49.4, FY0, 60.6, FY1, "[6]", "Clamp + buffer", [
    "*RS1 + D3/D4 BZX84C6V2", "clamp +/-6.3-7.4 V", "*U3 OPA192 non-inverting",
    "G = 1   RG3 DNP (DAC)", "G = 5.02 RG3 fit (+/-1 V)", "rails cap out at ~+/-9 V",
    "-> ceiling ~9 mA (D-01)", "",
    "PWR: +/-9V  1 mA [DS]",
], C_LV)
block(63.4, FY0, 75.4, FY1, "[7]", "Howland current pump", [
    "*U2 INA149 diff amp", "*U1 OPA192 REF buffer", "R7 1.00k 0.1% -> 1 mA/V",
    "*Q2 MJD340 / Q1 MJD350", "emitter followers make the", "floating rails PUMP_V+/-",
    "5 mA into >= 13.1k @ 90 V [N]", "",
    "PWR: PUMP_V+/- 1.8 mA [DS]", "PWR: +/-HV bias ~1 mA/rail [H]",
], C_HV)
block(78.2, FY0, 89.4, FY1, "[8]", "Limiter + stim switch", [
    "*M1/M2 DN2540N8 + RLIM1", "bidirectional current limit", "7.6 mA (6.4-8.8 mA)",
    "*U4 AQY214S PhotoMOS", "400 V, opens on ENABLE low", "*Q20 2N7002 LED driver",
    "D6 OUT EN LED lit = live", "",
    "PWR: +12V_IN LED string", "PWR: ~10 mA (RLED1 750R)",
], C_HV)

# ---- return row (read-back path) ------------------------------------------------
RY0, RY1 = 13, 26.4
block(35, RY0, 46.6, RY1, "[12]", "ADCs (I and V)", [
    "*U41 ADS8689 <- I_RETURN", "*U42 ADS8689 <- V_ELEC", "16-bit SAR, 100 kSPS",
    "0-5.12 V, int. 4.096 V ref", "sampled at the same instant", "",
    "PWR: +5V AVDD 21 mW ea [DS]", "PWR: (~4 mA each [H])", "PWR: +3V3 DVDD",
], C_LV)
block(50.5, RY0, 72.2, RY1, "[9]", "Sense / feedback amplifiers", [
    "*U22 OPA4192 quad op-amp", "  A: shunt amp x20.1   (10 mV/mA -> 0.2 V/mA)",
    "  B: + VMID adder (R72-R75 0.1 %)", "  C: V_elec buffer (divider 20M / 200k = 1/101)",
    "  D: VMID buffer", "*U29 LM4040 4.096 V 0.1 % -> VMID = 1.658 V", "",
    "PWR: +/-9V  4 x 1 mA [DS]", "PWR: +9V  U29 bias ~1 mA [H]",
], C_LV)
block(78.2, RY0, 89.4, RY1, "[8]", "Return switch + shunt", [
    "*U5 AQY214S PhotoMOS", "(same LED string as U4:", "one fault opens both)",
    "*RSHR1 10R 0.1 % -> GND", "10 mV/mA, Kelvin to U22", "",
    "PWR: none (passive)",
], C_HV)

# ---- datapath wires -----------------------------------------------------------
arrow((9, 30), (11, 30), color=BUS, width=7)
arrow((18.6, 36), (21, 36), "", color=BUS, width=6)
arrow((21, 21), (18.6, 21), "", color=BUS)
ax.text(19.8, 21.6, "MISO", fontsize=6.0, color=BUS, ha="center", family=MONO)
# isolator -> DAC (SPI)
arrow((32.2, 39.5), (35, 39.5), color=BUS, width=3)
ax.text(33.6, 40.3, "ISO_SCLK\nISO_MOSI\nISO_CS_DAC", fontsize=5.6, family=MONO, color=BUS,
        ha="center", va="bottom", zorder=6, bbox=dict(fc="white", ec="none", pad=0.4))
arrow((35, 33), (32.2, 33), color=BUS)
ax.text(33.6, 33.5, "MISO", fontsize=5.8, family=MONO, color=BUS, ha="center")
# isolator <-> ADC
arrow((32.2, 22.5), (35, 22.5), color=BUS, width=4)
ax.text(33.6, 23.3, "ISO_SCLK\nISO_MOSI\nISO_CS_ADC\nISO_CS_ADC2", fontsize=5.6, family=MONO,
        color=BUS, ha="center", va="bottom", zorder=6, bbox=dict(fc="white", ec="none", pad=0.4))
arrow((35, 16), (32.2, 16), color=BUS)
ax.text(33.6, 16.5, "MISO", fontsize=5.8, family=MONO, color=BUS, ha="center")
ax.text(33.6, 14.3, "shared,\ntri-state", fontsize=5.2, color=BUS, ha="center", va="top")

# forward analog chain
arrow((46.6, 37), (49.4, 37), color=SIG)
ax.text(48.0, 37.5, "DAC_CMD\n+/-5 V", fontsize=6.0, family=MONO, ha="center", va="bottom",
        zorder=6, bbox=dict(fc="white", ec="none", pad=0.4))
arrow((60.6, 37), (63.4, 37), color=SIG)
ax.text(62.0, 37.5, "DAC_BUF\n+/-5 V", fontsize=6.0, family=MONO, ha="center", va="bottom",
        zorder=6, bbox=dict(fc="white", ec="none", pad=0.4))
arrow((75.4, 37), (78.2, 37), color=SIG, lw=2.2)
ax.text(76.8, 37.5, "I_SENSE\n+/-5 mA", fontsize=6.0, family=MONO, ha="center", va="bottom",
        zorder=6, bbox=dict(fc="white", ec="none", pad=0.4))
arrow((89.4, 37), (91.6, 37), color=SIG, lw=2.2)
ax.text(90.5, 37.5, "ELEC_\nSTIM", fontsize=5.8, family=MONO, ha="center", va="bottom",
        zorder=6, bbox=dict(fc="white", ec="none", pad=0.3))
# return analog chain (right to left)
arrow((91.6, 20), (89.4, 20), color=SIG, lw=2.2)
ax.text(90.5, 20.5, "ELEC_\nRET", fontsize=5.8, family=MONO, ha="center", va="bottom",
        zorder=6, bbox=dict(fc="white", ec="none", pad=0.3))
arrow((78.2, 19), (72.2, 19), color=SIG)
ax.text(75.2, 19.5, "RET_SHUNT\n10 mV/mA", fontsize=6.0, family=MONO, ha="center",
        va="bottom", zorder=6, bbox=dict(fc="white", ec="none", pad=0.4))
# electrode voltage divider (stim node -> sense)
poly([(90.5, 35.6), (90.5, 28.2), (70.5, 28.2), (70.5, 26.4)], color=SIG, ls=(0, (5, 2)), lw=1.2)
ax.text(80.5, 28.6, "V_ELEC_DIV  (R20A1/R20B1 10M+10M, R21 200k)", fontsize=6.0, family=MONO,
        ha="center", va="bottom", zorder=6, bbox=dict(fc="white", ec="none", pad=0.3))
# sense -> ADCs
arrow((50.5, 22.0), (46.6, 22.0), color=SIG)
ax.text(48.55, 22.4, "I_RETURN_ADC", fontsize=5.6, family=MONO, ha="center", va="bottom",
        zorder=6, bbox=dict(fc="white", ec="none", pad=0.3))
ax.text(48.55, 21.6, "VMID+0.2 V/mA", fontsize=5.2, ha="center", va="top", zorder=6)
arrow((50.5, 17.0), (46.6, 17.0), color=SIG)
ax.text(48.55, 17.4, "V_ELEC_ADC", fontsize=5.6, family=MONO, ha="center", va="bottom",
        zorder=6, bbox=dict(fc="white", ec="none", pad=0.3))
ax.text(48.55, 16.6, "VMID+V/101", fontsize=5.2, ha="center", va="top", zorder=6)

# ENABLE control line over the top of the forward row
poly([(29.5, 44), (29.5, 46.1), (83.8, 46.1), (83.8, 44)], color=CTL, ls=(0, (6, 2.5)), lw=1.5)
ax.text(56.5, 46.5, "ISO_ENABLE  (low/open = PhotoMOS U4+U5 open, R22 pull-down)",
        fontsize=6.6, family=MONO, color=CTL, ha="center", va="bottom", zorder=6,
        bbox=dict(fc="white", ec="none", pad=0.3))

# ---- power band -----------------------------------------------------------------
PY0, PY1 = 49.0, 64.6
ax.add_patch(Rectangle((0.4, PY0 - 0.6), 99.2, PY1 - PY0 + 1.2, fc="#FAFCF8", ec="#9DBF8E",
                       lw=1, ls="--", zorder=0))
ax.text(0.9, PY1 + 0.1, "POWER TREE", fontsize=7.5, color="#3B7A2A", weight="bold", va="bottom")

block(1, 52.2, 9.4, 63.6, "[4]", "J2 AUX IN", [
    "2P screw", "+12V_IN", "12 V bench", "supply", "",
    "PWR: U32 in", "PWR: + U46/U47", "PWR: + LED ~10 mA",
], C_PWR)
block(13, 56.6, 25.6, 63.6, "[4]", "Isolated DC-DC", [
    "*U32 A1212S-2WR3", "12 V -> +/-12 V, 2 W", "83 mA/rail, 10 % min load",
    "PWR: load ~14 / ~9 mA [H]",
], C_PWR)
block(29.6, 56.6, 42.2, 63.6, "[4]", "+/-9 V LDOs", [
    "*U30 TPS7A4901 (+9V)", "*U31 TPS7A3001 (-9V)", "9.09 V = safety ceiling D-01",
    "PWR: load ~14 / ~9 mA [H]",
], C_PWR)
block(29.6, 49.6, 42.2, 55.6, "[13]", "Logic LDOs", [
    "*U46 TPS7A4901 (+5V)", "*U47 TPS7A4901 (+3V3)", "from +12V_IN, not U32",
], C_PWR)
block(66.4, 49.6, 82.0, 63.6, "[3]", "HV input + fusing", [
    "*J1 3P: +HV / GND / -HV", "+/-100 V (bench +/-30 V)", "*F1/F2 500 mA fast, 125 V",
    "RSP/RSN 10R: 10 mV per mA", "C2/C3 + R23/R24 bleeders", "(tau 0.2 s)", "",
    "PWR: per rail ~1 mA bias", "PWR: + stim current <= 7.6 mA",
], C_PWR)

# power wires
arrow((9.4, 60), (13, 60), color=PWR)
ax.text(11.2, 60.4, "+12V_IN", fontsize=5.8, family=MONO, color=PWR, ha="center")
arrow((25.6, 60), (29.6, 60), color=PWR)
ax.text(27.6, 60.4, "+/-12V", fontsize=5.8, family=MONO, color=PWR, ha="center")
poly([(9.4, 53.5), (29.6, 53.5)], color=PWR)
ax.text(19.5, 53.9, "+12V_IN (raw, same GND)", fontsize=5.8, family=MONO, color=PWR, ha="center")
# rail fan-out labels
arrow((42.2, 60.8), (46.0, 60.8), color=PWR)
ax.text(46.4, 60.8, "+9V / -9V  ->  [6] U3, [9] U22 + U29, [11] U40, D8",
        fontsize=6.6, family=MONO, color=PWR, va="center")
arrow((42.2, 54.3), (46.0, 54.3), color=PWR)
ax.text(46.4, 54.3, "+5V  ->  [12] ADC AVDD", fontsize=6.6, family=MONO, color=PWR,
        va="center")
arrow((42.2, 51.3), (46.0, 51.3), color=PWR)
ax.text(46.4, 51.3, "+3V3 ->  [10] iso side 2, [11] DVCC,\n          [12] DVDD",
        fontsize=6.6, family=MONO, color=PWR, va="center")
arrow((82.0, 58.5), (85.0, 58.5), color=PWR)
ax.text(85.4, 58.5, "+/-HV -> [7] Q1/Q2\ncollectors + bias\nstring (pump)", fontsize=6.6,
        family=MONO, color=PWR, va="center")

# ---- legend + rail budget ----------------------------------------------------------
ax.text(1, 8.0, "LEGEND", fontsize=7.5, weight="bold", va="top")
lg = [(BUS, "-", "SPI / digital (slash n = bus width)"), (SIG, "-", "analog signal"),
      (CTL, (0, (6, 2.5)), "control (ENABLE)"), (PWR, "-", "power rail")]
for i, (c, ls, txt) in enumerate(lg):
    yy = 6.3 - i * 1.45
    ax.plot([1.2, 4.2], [yy, yy], color=c, ls=ls, lw=1.8)
    ax.text(4.8, yy, txt, fontsize=6.8, va="center")
for i, (c, txt) in enumerate([(C_FPGA, "FPGA side"), (C_LV, "board LV"), (C_HV, "HV analog"),
                              (C_PWR, "power")]):
    xx = 20 + i * 7.2
    ax.add_patch(Rectangle((xx, 5.6), 1.4, 1.0, fc=c, ec=EDGE, lw=0.6))
    ax.text(xx + 1.8, 6.1, txt, fontsize=6.8, va="center")
ax.text(20, 3.8, "[DS] datasheet typ.   [H] hand calc   [N] ngspice   "
        "Dashed box = off-board", fontsize=6.6, va="center", color="#444")

tbl = [
    ("Rail", "Source", "Loads", "Current"),
    ("+12V_IN", "J2 (bench 12 V)", "U32, U46, U47, D6 LED string", "U32 in + <=40 mA"),
    ("+/-12V", "U32 iso DC-DC", "U30 / U31 only", "~14 / ~9 mA"),
    ("+9V / -9V", "U30 / U31 LDO", "U3, U22, U29, U40, D8", "~14 / ~9 mA [H]"),
    ("+5V", "U46 LDO", "U41, U42 AVDD", "~8 mA [H]"),
    ("+3V3", "U47 LDO", "iso side 2, DAC/ADC logic", "few mA"),
    ("+3V3_FPGA", "FPGA via J3", "iso side 1", "few mA"),
    ("+/-HV", "J1 (+/-100 V)", "pump Q1/Q2 + bias", "~1 mA + I_stim"),
]
cx = [50.0, 59.0, 70.5, 88.0]
ax.text(50.0, 9.6, "RAIL BUDGET", fontsize=7.5, weight="bold", va="top")
for r, row in enumerate(tbl):
    yy = 7.9 - r * 1.0
    for c, cell in enumerate(row):
        ax.text(cx[c], yy, cell, fontsize=6.4, va="center",
                weight="bold" if r == 0 else None,
                family=MONO if (c == 0 and r > 0) else None,
                color=PWR if (c == 0 and r > 0) else "#222")
ax.plot([50, 99.4], [7.35, 7.35], color="#999", lw=0.6)

fig.savefig(OUT + ".pdf")
fig.savefig(OUT + ".png", dpi=200)
print("wrote", OUT + ".pdf/.png")
