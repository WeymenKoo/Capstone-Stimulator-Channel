import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[2], b)
print("footprints", len(b.GetFootprints()), "zones", len(b.Zones()), "texts", sum(1 for d in b.GetDrawings() if d.GetClass() == "PCB_TEXT"))
