#!/usr/bin/env python3
"""
cru.py - one CLI for CRUMB .cru save files.

Chains the netlist engine (netlist.py, same directory) and adds the
operations that make save files easy to work with between the game and
git:

  cru.py netlist Computer.cru [options]     everything netlist.py does
  cru.py diff OLD.cru NEW.cru               what changed between two saves
  cru.py diff OLD.cru NEW.cru --summary     just the counts
  cru.py stats Computer.cru                 build progress, module by module

diff answers the recurring question "what did I just build in-game?":
compare a git revision or the pre-pull copy against the current file and
see exactly which parts, wires and values changed:

  git show HEAD:crumb/Computer.cru > /tmp/old.cru
  python3 crumb/cru.py diff /tmp/old.cru crumb/Computer.cru

Both files must come from the same build (component GUIDs are CRUMB's
own; two independent builds share none, so everything shows as added).
"""

import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import netlist as nl  # crumb/netlist.py: the save-file engine


def cmd_netlist(args):
    return nl.main(["netlist"] + args.rest)


def part_signature(p):
    """Connectivity-relevant state of a part. Wire path points are left
    out: dragging a wire in-game changes its looks, not its circuit."""
    return (p.tool, p.pos, p.string, tuple(p.nums), tuple(p.ties))


def cmd_diff(args):
    try:
        old = nl.load(args.old)
        new = nl.load(args.new)
    except (nl.ET.ParseError, OSError) as e:
        print("cannot read: %s" % e, file=sys.stderr)
        return 2
    old_nl = nl.Netlist(old).build()
    new_nl = nl.Netlist(new).build()

    added = [g for g in new if g not in old]
    removed = [g for g in old if g not in new]
    changed = [g for g in new if g in old
               and part_signature(new[g]) != part_signature(old[g])]

    def kind(p):
        return nl.TOOL_NAMES.get(p.tool, "tool %d" % p.tool)

    print("== diff %s -> %s ==" % (os.path.basename(args.old),
                                   os.path.basename(args.new)))
    print("  added %d, removed %d, changed %d (of %d -> %d parts)"
          % (len(added), len(removed), len(changed), len(old), len(new)))
    if args.summary:
        from collections import Counter
        for label, guids in (("added", added), ("removed", removed),
                             ("changed", changed)):
            counts = Counter(kind(new[g]) if g in new else kind(old[g])
                             for g in guids)
            if counts:
                print("  %-8s %s" % (label,
                                     ", ".join("%s x%d" % kv
                                               for kv in sorted(counts.items()))))
        return 0

    def side(p, which):
        n = (new_nl if which == "new" else old_nl)
        return n.names.get(p.guid, p.guid[:8])

    for label, guids in (("added", added), ("removed", removed)):
        for g in sorted(guids, key=lambda g: (kind((new if label ==
                    "added" else old)[g]), g)):
            p = (new if label == "added" else old)[g]
            line = "  %-7s %-10s %s" % (label, kind(p), side(p, "new"
                    if label == "added" else "old"))
            if p.tool in (3, 4):
                line += "  %s" % (p.nums[0] if p.nums else "?")
            if p.tool == 11 and p.string:
                line += " '%s'" % p.string
            if p.pos:
                line += "  @(%.0f, %.0f)" % (p.pos[0], p.pos[2])
            if p.tool == 2 and len(p.ties) == 2:
                n = new_nl if label == "added" else old_nl
                (ida, ga), (idb, gb) = p.ties
                line += "\n            %s <-> %s" % (
                    n.describe((ga, ida)), n.describe((gb, idb)))
            print(line)
    for g in sorted(changed, key=lambda g: (kind(new[g]), g)):
        o, n = old[g], new[g]
        bits = []
        if o.pos != n.pos:
            bits.append("moved (%.0f,%.0f) -> (%.0f,%.0f)"
                        % (o.pos[0], o.pos[2], n.pos[0], n.pos[2]))
        if o.nums != n.nums:
            bits.append("params %s -> %s" % (o.nums, n.nums))
        if o.ties != n.ties:
            if o.tool == 2:
                (ida, ga), (idb, gb) = o.ties
                (nid_a, nga), (nid_b, ngb) = n.ties
                bits.append("%s <-> %s  becomes  %s <-> %s" % (
                    old_nl.describe((ga, ida)), old_nl.describe((gb, idb)),
                    new_nl.describe((nga, nid_a)),
                    new_nl.describe((ngb, nid_b))))
            else:
                bits.append("ties %s -> %s" % (o.ties, n.ties))
        if o.string != n.string:
            bits.append("'%s' -> '%s'" % (o.string, n.string))
        print("  changed %-10s %s: %s" % (kind(o), new_nl.names.get(g,
                  g[:8]), "; ".join(bits)))
    return 0


def cmd_stats(args):
    try:
        parts = nl.load(args.file)
    except (nl.ET.ParseError, OSError) as e:
        print("cannot read %s: %s" % (args.file, e), file=sys.stderr)
        return 2
    n = nl.Netlist(parts).build()
    labels = [p for p in parts.values() if p.tool == 11 and p.string]
    boards = sorted((p for p in parts.values() if p.tool == 0),
                    key=lambda p: (p.pos[2], p.pos[0]))

    def board_label(b):
        """The module label for a board: labels whose z sits inside the
        board's z span, preferring the y=0 module-column labels over the
        y=8.5 control labels floating above the board."""
        zlo, zhi = b.pos[2] - 14.6, b.pos[2] + 14.6
        cands = [l for l in labels if zlo <= l.pos[2] <= zhi]
        if not cands:
            return None
        return min(cands, key=lambda l: (l.pos[1] > 0.1,
                                         abs(l.pos[0] - b.pos[0])))

    print("== build progress: %s ==" % os.path.basename(args.file))
    for b in boards:
        lab = board_label(b)
        name = "'%s'" % lab.string if lab else "unlabelled"
        ics = len({g for (g, i), (pg, hid) in n.legs.items()
                   if pg == b.guid and parts[g].tool == 5})
        wires = passives = 0
        for p in parts.values():
            if p.tool in (2, 3, 4, 6) and len(p.ties) == 2:
                if any(pg == b.guid for _, pg in p.ties):
                    if p.tool == 2:
                        wires += 1
                    else:
                        passives += 1
        print("  BRD@(%.0f, %5.0f)  %-28s %2d ICs  %3d wires  %2d parts"
              % (b.pos[0], b.pos[2], name, ics, wires, passives))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")
    p_net = sub.add_parser("netlist", help="netlist extraction (netlist.py)")
    p_net.add_argument("rest", nargs=argparse.REMAINDER,
                       help="options passed through to netlist.py")
    p_diff = sub.add_parser("diff", help="compare two saves")
    p_diff.add_argument("old")
    p_diff.add_argument("new")
    p_diff.add_argument("--summary", action="store_true",
                        help="counts only, no per-part detail")
    p_stats = sub.add_parser("stats", help="build progress per board")
    p_stats.add_argument("file")
    args = ap.parse_args(argv)
    if args.cmd == "netlist":
        return cmd_netlist(args)
    if args.cmd == "diff":
        return cmd_diff(args)
    if args.cmd == "stats":
        return cmd_stats(args)
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
