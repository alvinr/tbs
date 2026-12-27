# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""ruby_tree.py — the assembly tree and motion of a generated model, read from its marked Ruby.

The parts are solids (backend.py).  What places and moves them is a short, regular set of Ruby statements: definitions,
instances, transforms, tags and Dynamic Component attributes.  read() turns those into nodes.
"""
import re

import backend as B
import rb_geometry as G

_ATTR = re.compile(r'(\w+)\.set_attribute\((?:"dynamic_attributes"|\w+), "(\w+)", (.+)\)$')


def _value(s):
    s = s.strip()
    return s[1:-1] if s[:1] in "\"'" else float(s)


def read(ruby):
    """→ (nodes, unmarked groups as (component, name)).  A node: name, parent (index or None), T (3×4 placement in its parent),
    tag, dc (Dynamic Component attributes), shift (offset applied to its contents) and parts [ids]."""
    defs, insts, named, alias = {}, [], {}, {}
    var_def, var_inst, cur = {}, {}, None
    pending, unmarked = None, []
    for raw in ruby.split("\n"):
        line = raw.strip()
        m = re.match(r"#@b3d:(\d+)$", line)
        if m:
            defs[cur]["parts"].append(int(m.group(1)))
            pending = None
            continue
        if line.endswith(".add_group"):
            if pending is not None:
                unmarked.append((defs[cur]["name"] if cur is not None else "", pending))
            pending = "?"
            continue
        m = re.match(r'grp\.name = "(.*)"$', line)
        if m:
            pending = m.group(1) if pending is not None else None
            continue
        m = re.match(r'(\w+) = model\.definitions\.add\("(.*)"\)$', line)
        if m:
            did = len(defs)
            defs[did] = {"name": m.group(2), "parts": [], "shift": G._IDENT}
            var_def[m.group(1)] = did
            continue
        m = re.match(r"(\w+) = (\w+)\.entities$", line)
        if m and m.group(2) in var_def:
            alias[m.group(1)] = var_def[m.group(2)]
            if m.group(1) == "ents":
                cur = alias["ents"]
            continue
        m = re.match(r"(\w+) = (Geom::Transformation\..*)$", line)
        if m:
            named[m.group(1)] = G._transform(m.group(2), named)
            continue
        m = re.match(r"(\w+) = (\w+)\.add_instance\((\w+), (.*)\)$", line)
        if m:
            parent = None if m.group(2) == "entities" else alias[m.group(2)]
            insts.append({"parent": parent, "def": var_def[m.group(3)], "T": G._transform(m.group(4), named),
                          "name": defs[var_def[m.group(3)]]["name"], "tag": "", "dc": {}})
            var_inst[m.group(1)] = insts[-1]
            continue
        m = re.match(r"(\w+)\.entities\.transform_entities\((\w+),", line)
        if m:
            did = var_def[m.group(1)]
            defs[did]["shift"] = G._compose(named[m.group(2)], defs[did]["shift"])
            for i in insts:
                if i["parent"] == did:
                    i["T"] = G._compose(named[m.group(2)], i["T"])
            continue
        m = re.match(r"\[(\w+), (\w+)\]\.each do \|e\|$", line)
        if m and m.group(2) in var_inst:
            var_inst["e"] = var_inst[m.group(2)]
            continue
        m = re.match(r'(\w+)\.name = "(.*)"$', line)
        if m and m.group(1) in var_inst:
            var_inst[m.group(1)]["name"] = m.group(2)
            continue
        m = re.match(r'(\w+)\.layer = model\.layers\["(.*)"\]$', line)
        if m and m.group(1) in var_inst:
            var_inst[m.group(1)]["tag"] = m.group(2)
            continue
        m = _ATTR.match(line)
        if m and m.group(1) in var_inst:
            var_inst[m.group(1)]["dc"][m.group(2)] = _value(m.group(3))
    if pending is not None:
        unmarked.append((defs[cur]["name"] if cur is not None else "", pending))

    nodes = []

    def place(i, parent):
        d = defs[i["def"]]
        k = len(nodes)
        nodes.append({"name": i["name"], "defn": d["name"], "parent": parent, "T": i["T"], "tag": i["tag"], "dc": i["dc"],
                      "shift": d["shift"], "parts": d["parts"]})
        for j in insts:
            if j["parent"] == i["def"]:
                place(j, k)
    for i in insts:
        if i["parent"] is None:
            place(i, None)
    return nodes, unmarked


def evaluate(nodes, k, attr, state):
    """Attribute `attr` of node k for `state` {(DC name, attribute): value}; None when it has no formula."""
    f = nodes[k]["dc"].get(f"_{attr}_formula")
    if f is None:
        return None
    if not re.fullmatch(r"[\w!.<>*+\-() ]+", f):
        raise ValueError(f"unsupported formula {f!r}")
    own = nodes[k]["dc"].get("_name")
    f = re.sub(r"(\w+)!(\w+)", lambda m: repr(state[m.group(1), m.group(2)]), f)
    f = re.sub(r"\b([a-z_]\w*)\b", lambda m: repr(state[own, m.group(1)]), f)
    return float(eval(f, {"__builtins__": {}}))
