#!/usr/bin/env python3
"""
netlist.py - extract electrical netlists from CRUMB .cru save files.

CRUMB (https://crumb.breadboard.cc/) saves are XML: a flat list of
components, each with a GUID, a tool ID, and typed data fields. Wires
and two-terminal parts reference "tie points" - holes of breadboards
and rail strips, or pins of ICs - by (id, parent GUID). This tool turns
that into a readable netlist so wiring can be checked outside the game.

Usage:
  netlist.py Computer.cru                     # inventory + module tables
  netlist.py Computer.cru --module "A Register"   # one module (by label
                                              # or board "x,z")
  netlist.py Computer.cru --nets             # every net, member by member
  netlist.py Computer.cru --pins U3          # one IC's pin table
  netlist.py Computer.cru --check            # flag suspicious wiring
  netlist.py Computer.cru --rails block      # rail continuity model

Save-format facts baked in below (all verified against
Computer-Mike-Bushell.cru, the CRUMB creator's reference build, and the
repo's own working clock module):

- toolID 0 = breadboard, 1 = rail strip, 2 = wire, 3 = resistor (ohms,
  W), 4 = capacitor (F, V?, polarity), 5 = IC (data[3] = CRUMB's chip
  index), 6 = LED, 7 = power supply (on, volts), 8 = push button,
  9 = switch, 10 = potentiometer, 11 = text label. The IC chip index is
  per game version; KNOWN_ICS lists the ones this repo uses.
- A breadboard's 630 holes: id = 5*C + R + 315*B. C = 0..62 columns at
  x = cx - 78.74 + 2.54*C. B = 0 is the +z row block (zrel = +3.81 ..
  +13.97), B = 1 the -z block (zrel = -13.97 .. -3.81), R = 0..4 within
  a block at 2.54 pitch. Holes in the same column and block form one
  5-hole strip.
- An IC's tie[] lists the breadboard holes its pins occupy, in DIP pin
  order (pin 1 first, at the -z row's west end, counterclockwise).
- A rail strip has two lines 2.54 apart (line 0 on the +offset side);
  holes every 2.54 along it. Tie id = 2*k + line - 2*(k//6) - ids come
  in 12-hole blocks of 6 pitches per line. Whether a line is one
  electrical net end to end is a game-runtime question the save cannot
  answer; see --rails.
- Buttons, switches, pots and the PSU plug in like ICs: their tie[]
  entries are (hole id, board or strip GUID) per leg.
"""

import argparse
import math
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict

# CRUMB units are millimetres; hole pitch 2.54.
PITCH = 2.54
# Breadboard geometry (verified: 1223 wire endpoints across both .cru files).
BB_X0_OFF = 78.74          # column 0 sits this far -x of the board centre
BB_ZROWS = (3.81, 13.97)   # first/last row offset of the +z block
# Rail strips: first hole this far -x of the strip centre (k = 0 anchor).
RAIL_X0_OFF = 73.66

# IC chip index -> (name, {pin: role}). Index is per game version; entries
# here are the ones verified in this repo's build.
KNOWN_ICS = {
    "0": ("NE555", {1: "GND", 2: "TRIG", 3: "OUT", 4: "RESET", 5: "CTRL",
                    6: "THRESH", 7: "DISCH", 8: "VCC"}),
    "3": ("74LS245", {1: "DIR", 10: "GND", 19: "~OE", 20: "VCC"}),
    "14": ("74LS173", {1: "~OE", 2: "~OE", 7: "CLK", 8: "GND", 9: "~DE",
                       10: "~DE", 15: "~MR", 16: "VCC"}),
}

TOOL_NAMES = {
    0: "breadboard", 1: "rail", 2: "wire", 3: "resistor", 4: "capacitor",
    5: "IC", 6: "LED", 7: "PSU", 8: "button", 9: "switch", 10: "pot",
    11: "label",
}


def _xsi_type(el):
    for k, v in el.attrib.items():
        if k.endswith("}type"):
            return v.split(":")[-1]
    return None


class Part:
    """One SaveComponent, with the fields we care about pulled out."""

    def __init__(self, guid, tool, data):
        self.guid = guid
        self.tool = tool
        self.pos = None
        self.quat = (1.0, 0.0, 0.0, 0.0)
        self.string = None
        self.nums = []          # remaining scalar params, in file order
        self.ties = []          # [(id, parent guid)] as saved
        self.vecs = []          # wire/passive path points, if any
        for at in data:
            t = _xsi_type(at)
            if t == "guid":
                guid = at.text  # first anyType is the component's own id
            elif t == "string":
                self.string = at.text
            elif t == "Vector3S":
                self.pos = (float(at.find("x").text),
                            float(at.find("y").text),
                            float(at.find("z").text))
            elif t == "QuaternionS":
                self.quat = tuple(float(at.find(c).text)
                                  for c in ("w", "x", "y", "z"))
            elif t == "ArrayOfVector3S":
                for v in at:
                    if v.tag.endswith("Vector3S"):
                        self.vecs.append((float(v.find("x").text),
                                          float(v.find("y").text),
                                          float(v.find("z").text)))
            elif t == "ArrayOfTiePointID":
                for v in at:
                    if v.tag.endswith("TiePointID"):
                        self.ties.append((int(v.find("id").text),
                                          v.find("parentIdentifier").text))
            elif t in ("int", "float", "double", "boolean"):
                self.nums.append(at.text)


def load(path):
    """Parse a .cru file -> {guid: Part}. Raises on unreadable XML."""
    root = ET.parse(path).getroot()
    parts = {}
    for sc in root.iter("SaveComponent"):
        tool = int(sc.find("toolID").text)
        guid = None
        data = list(sc.find("data"))
        for at in data:
            if _xsi_type(at) == "guid":
                guid = at.text
                break
        if guid is None:
            continue
        parts[guid] = Part(guid, tool, data)
    return parts


def board_hole(part, hid):
    """Breadboard hole id -> world (x, z). None if the id is out of range."""
    blk, rem = divmod(hid, 315)
    col, row = divmod(rem, 5)
    if blk > 1 or col > 62:
        return None
    x = part.pos[0] - BB_X0_OFF + PITCH * col
    zrel = (BB_ZROWS[0] + PITCH * row) if blk == 0 \
        else (-BB_ZROWS[1] + PITCH * row)
    return (round(x, 2), round(part.pos[2] + zrel, 2))


def board_hole_id(part, x, z):
    """World (x, z) -> hole id on this breadboard, or None."""
    col = round((x - (part.pos[0] - BB_X0_OFF)) / PITCH)
    if not 0 <= col <= 62:
        return None
    zrel = z - part.pos[2]
    for blk, z0, z1 in ((0, BB_ZROWS[0] - 1.3, BB_ZROWS[1] + 1.3),
                        (1, -BB_ZROWS[1] - 1.3, -BB_ZROWS[0] + 1.3)):
        if z0 <= zrel <= z1:
            row = round((zrel - (BB_ZROWS[0] if blk == 0
                                 else -BB_ZROWS[1])) / PITCH)
            if 0 <= row <= 4:
                return 315 * blk + 5 * col + row
    return None


def strip_hole(part, pos):
    """Rail-strip hole position -> (line, pitch k, block k//6) or None."""
    rotated = abs(part.quat[2]) > 0.5     # 90 deg about y: length along z
    if rotated:
        along, across = pos[2], pos[0]
        c_along, c_across = part.pos[2], part.pos[0]
    else:
        along, across = pos[0], pos[2]
        c_along, c_across = part.pos[0], part.pos[2]
    k = round((along - (c_along - RAIL_X0_OFF)) / PITCH)
    if k < 0 or k > 59:
        return None
    off = across - c_across
    line = 0 if off > 0 else 1
    return (line, k, k // 6)


def strip_hole_from_id(hid):
    """Rail-strip tie id -> (line, pitch k, block k//6) or None.

    Each line is 50 holes in 5-hole groups; pitch k = 5 mod 6 is a gap
    with no hole. id = 2*(k - (k+1)//6) + line, counting real holes;
    inverse: k = 6*(h//5) + h%5 with h = (id - line)//2. Verified
    against every wired rail hole in both project .cru files.
    """
    line = hid % 2
    h = (hid - line) // 2
    if 0 <= h <= 49:
        k = 6 * (h // 5) + h % 5
        return (line, k, k // 6)
    return None


def ic_info(nl, tie):
    """(chip name, pin role) for an IC tie point, or (None, None)."""
    p = nl.parts.get(tie[0])
    if p is None or p.tool != 5 or not p.nums:
        return None, None
    chip = KNOWN_ICS.get(p.nums[0])
    if not chip:
        return None, None
    return chip[0], chip[1].get(tie[1], "")


class Netlist:
    """Components plus union-find nets over tie points."""

    def __init__(self, parts, rails="line"):
        self.parts = parts
        self.rails = rails
        self.parent = {}

        # Friendly, stable names: U1.. for ICs, BRD.. boards, RAIL.. strips,
        # then everything else by tool.
        self.ics = sorted((p for p in parts.values() if p.tool == 5),
                          key=lambda p: (p.pos[2], p.pos[0]))
        self.names = {}
        for i, p in enumerate(self.ics, 1):
            chip = KNOWN_ICS.get(p.nums[0] if p.nums else None)
            self.names[p.guid] = f"U{i}({chip[0] if chip else 'IC' + str(p.nums[0])})"
        for i, p in enumerate(sorted((p for p in parts.values()
                                      if p.tool == 0),
                                     key=lambda p: (p.pos[2], p.pos[0])), 1):
            self.names[p.guid] = f"BRD{i}@{p.pos[0]:.0f},{p.pos[2]:.0f}"
        for i, p in enumerate(sorted((p for p in parts.values()
                                      if p.tool == 1),
                                     key=lambda p: (p.pos[2], p.pos[0])), 1):
            self.names[p.guid] = f"RAIL{i}@{p.pos[0]:.0f},{p.pos[2]:.0f}"
        for p in parts.values():
            self.names.setdefault(p.guid, TOOL_NAMES.get(p.tool, "t%d" % p.tool))
            if p.string:
                self.names[p.guid] = f"label '{p.string}'"

        # Pin occupancy for plugged-in parts: (guid, leg index 1-based)
        # -> (parent guid, hole id).
        self.legs = {}
        for p in parts.values():
            if p.tool in (5, 7, 8, 9, 10):
                for i, (hid, pg) in enumerate(p.ties, 1):
                    self.legs[(p.guid, i)] = (pg, hid)

        # World positions of every tie point a wire or passive touches.
        self.tpos = {}
        for p in parts.values():
            if p.tool in (2, 3, 4, 6) and len(p.ties) == 2 and len(p.vecs) >= 2:
                for (hid, pg), v in zip(p.ties, (p.vecs[0], p.vecs[-1])):
                    self.tpos.setdefault((pg, hid), v)

    # -- union-find --------------------------------------------------------

    def find(self, x):
        self.parent.setdefault(x, x)
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[ra] = rb

    def build(self):
        parts = self.parts
        # 1. wires join their two tie points. Resistors, capacitors and
        # LEDs are two-terminal PARTS spanning two nets, not jumpers -
        # merging through them would short VCC to GND through the
        # decoupling cap and weld RC nodes to rails.
        for p in parts.values():
            if p.tool == 2 and len(p.ties) == 2:
                (ida, ga), (idb, gb) = p.ties
                self.union((ga, ida), (gb, idb))
        # 2. plugged-in legs occupy holes.
        for (g, i), (pg, hid) in self.legs.items():
            self.union((g, i), (pg, hid))
        # 3. breadboard: each column x block is one 5-hole strip.
        for g, p in parts.items():
            if p.tool == 0:
                for col in range(63):
                    for blk in (0, 1):
                        base = 315 * blk + 5 * col
                        for r in range(1, 5):
                            self.union((g, base), (g, base + r))
        # 4. rail strips, per the chosen continuity model. Holes enter
        # from wires/passives (position known) and from plugged-in legs
        # (id only - PSU and button legs have no wire path).
        for g, p in parts.items():
            if p.tool != 1:
                continue
            holes = defaultdict(list)   # (line, block) -> [(id, k)]
            for (hg, hid), pos in self.tpos.items():
                if hg != g:
                    continue
                lh = strip_hole(p, pos)
                if lh:
                    holes[(lh[0], lh[2])].append((hid, lh[1]))
            for (lg, _), (pg, hid) in self.legs.items():
                if pg != g:
                    continue
                lh = strip_hole_from_id(hid)
                if lh:
                    holes[(lh[0], lh[2])].append((hid, lh[1]))
            groups = []
            if self.rails == "line":
                lines = defaultdict(list)
                for (line, blk), lst in holes.items():
                    lines[line].extend(lst)
                groups = list(lines.values())
            elif self.rails == "block":
                groups = list(holes.values())
            # "hole": no grouping; every wired hole is its own junction.
            for lst in groups:
                for hid, _ in lst[1:]:
                    self.union((g, lst[0][0]), (g, hid))
        self.nets = defaultdict(list)
        for tie in self.parent:
            self.nets[self.find(tie)].append(tie)
        return self

    # -- reporting ---------------------------------------------------------

    def describe(self, tie, depth=0):
        """One-line description of a tie point (guid, id)."""
        g, hid = tie
        p = self.parts.get(g)
        if p is None:
            return "unknown %s#%s" % (g[:6], hid)
        n = self.names.get(g, g[:6])
        if p.tool == 0:
            pos = board_hole(p, hid)
            return "%s hole(%s)" % (n, "%.1f,%.1f" % pos if pos else hid)
        if p.tool == 1:
            pos = self.tpos.get(tie)
            lh = strip_hole(p, pos) if pos else strip_hole_from_id(hid)
            if lh:
                return "%s L%d k%d" % (n, lh[0], lh[1])
            return "%s #%d" % (n, hid)
        if p.tool == 5:
            chip = KNOWN_ICS.get(p.nums[0] if p.nums else None)
            role = chip[1].get(hid, "") if chip else ""
            return "%s pin%d%s" % (n, hid, "(" + role + ")" if role else "")
        if p.tool == 2:
            return "wire#%d" % hid
        if p.tool == 3:
            return "R(%s)%s" % (fmt_si(p.nums[0] if p.nums else "?"), hid)
        if p.tool == 4:
            return "C(%s)%s" % (fmt_si(p.nums[0] if p.nums else "?"), hid)
        if p.tool == 6:
            return "LED%s" % hid
        if p.tool == 7:
            return "PSU leg%d" % hid
        return "%s#%s" % (n, hid)

    def net_of(self, tie):
        return self.find(tie) if tie in self.parent else None

    def net_members(self, tie):
        r = self.net_of(tie)
        return self.nets.get(r, [])

    def net_label(self, root):
        """A short label for a net: PSU rail, named pins, or member count."""
        members = self.nets.get(root, [])
        for m in members:
            p = self.parts.get(m[0])
            if p is not None and p.tool == 7:
                return "PSU leg%d rail" % m[1]
        named = []
        for m in sorted(members):
            p = self.parts.get(m[0])
            if p is not None and p.tool in (5, 8, 9, 10):
                named.append(self.describe(m))
        if named:
            return " / ".join(named[:3]) + (" +more" if len(named) > 3 else "")
        return "%d holes" % len(members)


def fmt_si(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return str(v)
    for div, suf in ((1e6, "M"), (1e3, "k"), (1.0, ""), (1e-3, "m"),
                     (1e-6, "u"), (1e-9, "n"), (1e-12, "p")):
        if x >= div:
            return ("%g" % (x / div)).rstrip(".") + suf
    return "%g" % x


# ---------------------------------------------------------------------------
# report generators
# ---------------------------------------------------------------------------

def inventory(nl, out):
    counts = defaultdict(int)
    for p in nl.parts.values():
        counts[TOOL_NAMES.get(p.tool, "tool %d" % p.tool)] += 1
    print("== inventory ==", file=out)
    for k in sorted(counts):
        print("  %-12s %d" % (k, counts[k]), file=out)
    print(file=out)
    print("== ICs ==", file=out)
    for p in nl.ics:
        chip = KNOWN_ICS.get(p.nums[0] if p.nums else None)
        what = chip[0] if chip else "chip index %s" % p.nums[0]
        print("  %-12s %-10s %2d pins  @(%.0f, %.0f)"
              % (nl.names[p.guid], what, len(p.ties), p.pos[0], p.pos[2]),
              file=out)


def module_boards(nl, selector):
    """Selector 'x,z' -> that board; a name -> nearest board to a label."""
    m = re.match(r"^\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*$", selector)
    if m:
        x, z = float(m.group(1)), float(m.group(2))
        return [min((p for p in nl.parts.values() if p.tool == 0),
                    key=lambda p: (p.pos[0] - x) ** 2 + (p.pos[2] - z) ** 2)]
    labels = [p for p in nl.parts.values()
              if p.tool == 11 and p.string
              and selector.lower() in p.string.lower()]
    if not labels:
        return []
    lab = labels[0]
    return [min((p for p in nl.parts.values() if p.tool == 0),
                key=lambda p: (p.pos[0] - lab.pos[0]) ** 2 +
                (p.pos[2] - lab.pos[2]) ** 2)]


def module_dump(nl, board, out):
    print("== module %s (board @%.0f,%.0f) ==" %
          (nl.names[board.guid], board.pos[0], board.pos[2]), file=out)
    on_board = defaultdict(list)      # ic guid -> [(pin, hole id)]
    for (g, i), (pg, hid) in nl.legs.items():
        if pg == board.guid and nl.parts[g].tool == 5:
            on_board[g].append((i, hid))
    for g in sorted(on_board, key=lambda g: nl.parts[g].pos[0]):
        p = nl.parts[g]
        chip = KNOWN_ICS.get(p.nums[0] if p.nums else None)
        print(file=out)
        print("%s  %s  %d pins  @(%.0f, %.0f)" %
              (nl.names[g], chip[0] if chip else "chip %s" % p.nums[0],
               len(p.ties), p.pos[0], p.pos[2]), file=out)
        for pin, hid in sorted(on_board[g]):
            pos = board_hole(board, hid)
            members = [m for m in nl.net_members((g, pin)) if m != (g, pin)]
            roles = []
            holes_seen = 0
            for m in sorted(members):
                mp = nl.parts.get(m[0])
                if mp is None:
                    continue
                if mp.tool == 0:
                    holes_seen += 1      # collapse same-board strip holes
                    continue
                roles.append(nl.describe(m))
            desc = "  pin %-2d -> hole(%s)" % (pin,
                         "%.1f,%.1f" % pos if pos else str(hid))
            if holes_seen:
                desc += " +%d holes" % holes_seen
            if roles:
                desc += "  NET: " + "; ".join(roles[:5])
                if len(roles) > 5:
                    desc += " +%d more" % (len(roles) - 5)
            print(desc, file=out)
    # wires and passives that touch this board
    print(file=out)
    print("-- wires and parts touching this board --", file=out)
    for p in sorted(nl.parts.values(), key=lambda p: (p.tool, p.guid)):
        if p.tool not in (2, 3, 4, 6) or len(p.ties) != 2:
            continue
        if not any(pg == board.guid for _, pg in p.ties):
            continue
        (ida, ga), (idb, gb) = p.ties
        what = {2: "wire", 3: "R " + (fmt_si(p.nums[0]) if p.nums else "?"),
                4: "C " + (fmt_si(p.nums[0]) if p.nums else "?"),
                6: "LED"}[p.tool]
        print("  %-8s %-38s <-> %s" %
              (what, nl.describe((ga, ida)), nl.describe((gb, idb))), file=out)


def nets_dump(nl, out, min_size=2):
    print("== nets (>= %d members) ==" % min_size, file=out)
    for root in sorted(nl.nets, key=lambda r: -len(nl.nets[r])):
        members = nl.nets[root]
        if len(members) < min_size:
            continue
        print(file=out)
        print("NET %s  [%d ties]" % (nl.net_label(root), len(members)), file=out)
        for m in sorted(members):
            print("   " + nl.describe(m), file=out)


def pins_dump(nl, sel, out):
    for p in nl.ics:
        if sel.lower() in nl.names[p.guid].lower():
            chip = KNOWN_ICS.get(p.nums[0] if p.nums else None)
            print("== %s  %s ==" % (nl.names[p.guid],
                                    chip[0] if chip else "?"), file=out)
            for i in range(1, len(p.ties) + 1):
                role = chip[1].get(i, "") if chip else ""
                pg, hid = nl.legs.get((p.guid, i), (None, None))
                bp = nl.parts.get(pg)
                where = ""
                if bp is not None and bp.tool == 0:
                    pos = board_hole(bp, hid)
                    where = "hole(%s)" % ("%.1f,%.1f" % pos if pos else hid)
                elif bp is not None:
                    where = nl.describe((pg, hid))
                members = [m for m in nl.net_members((p.guid, i))
                           if m != (p.guid, i)]
                tail = ""
                if members:
                    others = [nl.describe(m) for m in sorted(members)
                              if nl.parts.get(m[0]) and
                              nl.parts[m[0]].tool != 0]
                    if others:
                        tail = "  NET: " + "; ".join(others[:5])
                print("  pin %-2d %-6s %-24s%s" % (i, role, where, tail),
                      file=out)
            return
    print("no IC matches %r" % sel, file=sys.stderr)


# Which rail level breaks each control pin, and why. Tying the other
# way - or to a real driver - is normal design and is not flagged.
RAIL_HAZARDS = {
    ("74LS245", "~OE"): ("high", "outputs permanently disabled - the bus "
                                  "never sees the register"),
    ("74LS173", "~OE"): ("high", "outputs never drive"),
    ("74LS173", "~DE"): ("high", "loads on every clock edge - the control "
                                 "is not gating anything"),
    ("74LS173", "~MR"): ("low", "permanent reset - the register cannot hold "
                                "a value (if CRUMB models it active-low)"),
}


def psu_polarity(nl):
    """{psu guid: {leg: '+' or '-'}} - decided by which rail each leg's
    net reaches, via the VCC/GND pins riding it."""
    out = {}
    for g, p in nl.parts.items():
        if p.tool != 7:
            continue
        legs = {}
        for i in range(1, len(p.ties) + 1):
            vcc = gnd = 0
            for m in nl.net_members((g, i)):
                _, role = ic_info(nl, m)
                if role == "VCC":
                    vcc += 1
                elif role == "GND":
                    gnd += 1
            legs[i] = "+" if vcc > gnd else ("-" if gnd > vcc else "?")
        out[g] = legs
    return out


def check(nl, out):
    """Heuristic wiring checks. Each finding is a lead, not a verdict."""
    print("== check (rails model: %s) ==" % nl.rails, file=out)
    findings = 0

    def note(msg):
        nonlocal findings
        findings += 1
        print("  [%d] %s" % (findings, msg), file=out)

    polarity = psu_polarity(nl)

    def net_level(members):
        """'+', '-' or None: a rail level this net demonstrably reaches."""
        level = set()
        for m in members:
            _, role = ic_info(nl, m)
            if role == "VCC":
                level.add("+")
            elif role == "GND":
                level.add("-")
            mp = nl.parts.get(m[0])
            if mp is not None and mp.tool == 7:
                level.add(polarity.get(m[0], {}).get(m[1], "?"))
        level.discard("?")
        return level or None

    # Control pins welded to a power rail.
    for p in nl.ics:
        chip = KNOWN_ICS.get(p.nums[0]) if p.nums else None
        if not chip:
            continue
        for pin, role in chip[1].items():
            hazard = RAIL_HAZARDS.get((chip[0], role))
            if not hazard:
                continue
            members = nl.net_members((p.guid, pin))
            level = net_level(members)
            bad = "+" if hazard[0] == "high" else "-"
            if level and bad in level:
                note("%s pin %d (%s) is tied to the %s rail: %s"
                     % (nl.names[p.guid], pin, role,
                        "+5V" if bad == "+" else "ground",
                        hazard[1]))
            if level and len(level) > 1:
                note("%s pin %d (%s) sits on a net that reaches BOTH "
                     "rails - a dead short" % (nl.names[p.guid], pin, role))
    # Tie points that are all alone: nothing drives them.
    for tie in sorted(nl.parent):
        if len(nl.nets[nl.find(tie)]) < 2:
            p = nl.parts.get(tie[0])
            if p is not None and p.tool in (5, 7, 8, 9, 10):
                note("%s is unconnected" % nl.describe(tie))
    # Rail lines carrying several different IC control pins: fine for
    # GND-style nets, a hazard otherwise (one line, many intentions).
    for g, p in nl.parts.items():
        if p.tool != 1:
            continue
        by_line = defaultdict(set)
        for (hg, hid), pos in nl.tpos.items():
            if hg != g:
                continue
            lh = strip_hole(p, pos)
            if lh:
                by_line[lh[0]].add((hg, hid))
        for line, ties in by_line.items():
            pins = defaultdict(list)
            for m in ties:
                for tie in nl.nets.get(nl.find(m), []):
                    mp = nl.parts.get(tie[0])
                    if mp is not None and mp.tool == 5:
                        pins[nl.find(tie)].append(nl.describe(tie))
            if len(pins) > 1:
                note("%s line %d carries %d separate nets - check that is "
                     "intended: %s" % (nl.names[g], line, len(pins),
                                       " | ".join(sorted(set(
                                           d for lst in pins.values()
                                           for d in lst))[:8])))
    if findings == 0:
        print("  nothing flagged", file=out)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Netlist extractor for CRUMB .cru save files.")
    ap.add_argument("file", help=".cru save file to read")
    ap.add_argument("--module", metavar="SEL",
                    help="dump one module: a label text or a board 'x,z'")
    ap.add_argument("--nets", action="store_true",
                    help="dump every net member by member")
    ap.add_argument("--pins", metavar="IC",
                    help="pin table for one IC (name substring, e.g. U3)")
    ap.add_argument("--check", action="store_true",
                    help="flag suspicious wiring (leads, not verdicts)")
    ap.add_argument("--rails", choices=("line", "block", "hole"),
                    default="line",
                    help="rail-strip continuity model: whole line is one "
                         "net (default), 6-pitch id blocks are separate, "
                         "or every wired hole is isolated. The save file "
                         "cannot tell; verify in-game with the multimeter.")
    args = ap.parse_args(argv)

    try:
        parts = load(args.file)
    except (ET.ParseError, OSError) as e:
        print("cannot read %s: %s" % (args.file, e), file=sys.stderr)
        return 2
    nl = Netlist(parts, rails=args.rails).build()

    inventory(nl, sys.stdout)
    print(file=sys.stdout)
    if args.module:
        boards = module_boards(nl, args.module)
        if not boards:
            print("no module matches %r" % args.module, file=sys.stderr)
            return 1
        for b in boards:
            module_dump(nl, b, sys.stdout)
    if args.pins:
        pins_dump(nl, args.pins, sys.stdout)
    if args.check:
        check(nl, sys.stdout)
    if args.nets:
        nets_dump(nl, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
