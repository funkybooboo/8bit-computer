#!/usr/bin/env python3
"""
label_ics.py - stamp every IC in a CRUMB .cru save with its U-number.

The netlist tools (netlist.py) name ICs U1, U2, ... by sorting them
on (z, x) - useful in traces, invisible in the game. This script
writes a floating text label above each chip so the numbers you see
on the breadboards match the numbers the tools report.

- Uses netlist.py's own numbering, so a label can never disagree
  with a trace.
- Idempotent: labels whose text is exactly "U<n>" (only this script
  writes those) are removed before the fresh set is added, so
  re-running after a pull always leaves exactly one label per IC.
- Surgical edit: the file is read and written as bytes; existing
  content is never re-encoded, only whole label components are
  inserted or removed. The BOM and everything else stays untouched.

Usage:
  label_ics.py Computer.cru            # label in place
  label_ics.py Computer.cru --check    # report what would change
"""

import argparse
import os
import re
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import netlist

# A whole label SaveComponent (they never nest, so non-greedy is
# safe). Built per-file with the save's own line ending - CRUMB
# writes CRLF.
def component_re(eol):
    return re.compile(
        rb"    <SaveComponent>" + eol +
        rb"      <toolID>11</toolID>" + eol +
        rb".*?    </SaveComponent>" + eol,
        re.DOTALL)

ULABEL_RE = re.compile(rb'xsd:string">U\d+<')


def label_block(q, guid, x, z, num, eol):
    """One label component, byte-identical in shape to the ones CRUMB
    itself writes: guid, position, rotation, then the text."""
    lines = [
        "    <SaveComponent>",
        "      <toolID>11</toolID>",
        "      <data>",
        '        <anyType xmlns:q%d="http://microsoft.com/wsdl/types/"'
        " xsi:type=\"q%d:guid\">%s</anyType>" % (q, q, guid),
        "        <anyType xsi:type=\"Vector3S\">",
        "          <x>%s</x>" % x,
        "          <y>9</y>",
        "          <z>%s</z>" % z,
        "        </anyType>",
        "        <anyType xsi:type=\"QuaternionS\">",
        "          <w>1</w>",
        "          <x>-0</x>",
        "          <y>-0</y>",
        "          <z>-0</z>",
        "        </anyType>",
        "        <anyType xsi:type=\"xsd:string\">U%d</anyType>" % num,
        "      </data>",
        "    </SaveComponent>",
    ]
    return (eol.decode("ascii").join(lines)
            + eol.decode("ascii")).encode("ascii")


def close_re(eol):
    return re.compile(rb"  </components>" + eol)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Stamp every IC in a .cru save with its U-number label.")
    ap.add_argument("file", help=".cru save file to label (edited in place)")
    ap.add_argument("--check", action="store_true",
                    help="report what would change, edit nothing")
    args = ap.parse_args(argv)

    with open(args.file, "rb") as fh:
        data = fh.read()

    # CRUMB saves are CRLF; honor whatever this file uses
    eol = b"\r\n" if b"\r\n" in data[:100000] else b"\n"
    component_re_ = component_re(eol)
    close_re_ = close_re(eol)

    # 1. the U-labels this script owns, already in the file
    old = [m for m in component_re_.finditer(data)
           if ULABEL_RE.search(m.group())]
    for m in reversed(old):
        data = data[:m.start()] + data[m.end():]

    # 2. netlist.py's numbering (the same sort its reports use)
    parts = netlist.load(args.file)
    nl = netlist.Netlist(parts)
    ics = sorted((p for p in parts.values() if p.tool == 5),
                 key=lambda p: (p.pos[2], p.pos[0]))
    existing_guids = set(parts)
    labels = []
    for i, p in enumerate(ics, 1):
        # sanity: the name netlist.py gives must match our sort
        assert nl.names[p.guid].startswith("U%d(" % i), \
            (nl.names[p.guid], i)
        guid = str(uuid.uuid4())
        while guid in existing_guids:
            guid = str(uuid.uuid4())
        existing_guids.add(guid)
        labels.append(label_block(9000 + i, guid,
                                  repr(p.pos[0]), repr(p.pos[2]), i, eol))

    if args.check:
        print("%s: %d IC-label(s) present, %d to (re)write"
              % (args.file, len(old), len(labels)))
        return 0

    m = close_re_.search(data)
    if not m:
        sys.exit("error: no </components> found - not a .cru save?")
    data = data[:m.start()] + b"".join(labels) + data[m.start():]

    # 3. write, then prove the result still parses and still nets
    with open(args.file, "wb") as fh:
        fh.write(data)
    parts2 = netlist.load(args.file)
    netlist.Netlist(parts2).build()
    new_labels = [p for p in parts2.values()
                  if p.tool == 11 and re.fullmatch(r"U\d+", p.string or "")]
    ics2 = [p for p in parts2.values() if p.tool == 5]
    assert len(ics2) == len(ics), "IC count changed"
    assert len(new_labels) == len(ics), "label count mismatch"
    for p in new_labels:
        assert not p.ties, "label unexpectedly has tie points"
    print("%s: %d IC labels written (replaced %d stale), %d ICs unchanged"
          % (args.file, len(new_labels), len(old), len(ics2)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
