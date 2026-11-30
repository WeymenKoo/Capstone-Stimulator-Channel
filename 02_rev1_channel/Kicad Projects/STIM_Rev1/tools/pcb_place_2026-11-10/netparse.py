"""Minimal KiCad s-expression netlist reader (no backslash literals: heredoc-safe)."""
BS = chr(92)
DQ = chr(34)


def parse(text):
    i = 0
    n = len(text)
    stack = [[]]
    while i < n:
        c = text[i]
        if c == "(":
            stack.append([])
            i += 1
        elif c == ")":
            done = stack.pop()
            stack[-1].append(done)
            i += 1
        elif c == DQ:
            i += 1
            buf = []
            while text[i] != DQ:
                if text[i] == BS:
                    i += 1
                    ch = text[i]
                    buf.append({"n": chr(10), "t": chr(9)}.get(ch, ch))
                else:
                    buf.append(text[i])
                i += 1
            i += 1
            stack[-1].append("".join(buf))
        elif c.isspace():
            i += 1
        else:
            j = i
            while j < n and not text[j].isspace() and text[j] not in "()":
                j += 1
            stack[-1].append(text[i:j])
            i = j
    return stack[0][0]


def kids(node, name):
    return [x for x in node if isinstance(x, list) and x and x[0] == name]


def kid(node, name):
    k = kids(node, name)
    return k[0] if k else None


def val(node, name, default=""):
    k = kid(node, name)
    return k[1] if k and len(k) > 1 else default


def load(path):
    root = parse(open(path, encoding="utf-8").read())
    comps = {}
    for c in kids(kid(root, "components"), "comp"):
        ref = val(c, "ref")
        sp = kid(c, "sheetpath")
        props = {}
        for p in kids(c, "property"):
            props[val(p, "name")] = val(p, "value")
        fields = {}
        fl = kid(c, "fields")
        if fl:
            for f in kids(fl, "field"):
                fields[val(f, "name")] = f[2] if len(f) > 2 else ""
        ts = kid(c, "tstamps")
        comps[ref] = dict(ref=ref, value=val(c, "value"), footprint=val(c, "footprint"), datasheet=val(c, "datasheet"),
                          desc=val(c, "description"), fields=fields, props=props,
                          sheetnames=val(sp, "names"), sheettstamps=val(sp, "tstamps"), tstamp=ts[1] if ts else "",
                          pins={})
        comps[ref]["path"] = comps[ref]["sheettstamps"].rstrip("/") + "/" + comps[ref]["tstamp"]
    nets = {}
    for nt in kids(kid(root, "nets"), "net"):
        name = val(nt, "name")
        nodes = []
        for nd in kids(nt, "node"):
            r, p = val(nd, "ref"), val(nd, "pin")
            nodes.append((r, p))
            comps[r]["pins"][p] = dict(net=name, func=val(nd, "pinfunction"), type=val(nd, "pintype"))
        nets[name] = nodes
    return comps, nets


if __name__ == "__main__":
    import sys
    comps, nets = load(sys.argv[1])
    print(len(comps), "components,", len(nets), "nets")
    for r in sorted(comps):
        c = comps[r]
        print(r, "|", c["value"], "|", c["footprint"], "|", c["sheetnames"], "|", c["path"], "|", c["props"], "|",
              ",".join("%s=%s" % (p, c["pins"][p]["net"]) for p in sorted(c["pins"])))
    print("NETS")
    for nname in sorted(nets):
        print(nname, ":", " ".join("%s.%s" % x for x in nets[nname]))
