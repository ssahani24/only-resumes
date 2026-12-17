#!/usr/bin/env python3
"""
Builds fonts/resume-fonts.css: the resume's typeface as embedded static fonts.

Why this exists (PDF text extraction / ATS):
  Google Fonts serves Source Sans 3 as ONE variable font for every weight. Chrome cannot embed a
  variable font in a PDF, so it draws every glyph as a Type3 shape. PDF readers then guess words and
  lines from loose glyph boxes, which splits words ("I BM", "D esigned") and scrambles letter-spaced
  labels. This script makes static fonts that Chrome embeds as real TrueType (Type0) fonts.

What it does, without changing how anything looks:
  1. Downloads the variable font (latin + latin-ext subsets) from Google Fonts.
  2. Makes static instances at weights 400, 600, 700 (same outlines and metrics as the browser used).
  3. Caps the few kerning pairs tighter than -90/1000 em (P/T/L before , . T ...) at -90. Tighter
     overlaps make macOS Preview insert a space ("HTTP ,"). Max visual shift: 0.03 em on those pairs.
  4. Bakes CSS letter-spacing into two extra fonts, so extractors see no gaps between letters:
       "Resume Sans Heading" = weight 700 + 0.12em per glyph  (section headings)
       "Resume Sans Label"   = weight 600 + 0.06em per glyph  (skill row labels)
  5. Renames the family to "Resume Sans". Source Sans 3 is licensed under the SIL OFL with Reserved
     Font Name "Source", so modified versions must not use that name. See fonts/OFL.txt.
  6. Writes fonts/resume-fonts.css with the fonts as base64 data URIs (so they load from file://).

Run:  python3 tools/build_fonts.py      (needs: pip install fonttools brotli)
If you change letter-spacing on .rs h2 or .rs .skills .k in resume-editor.html, change TRACKED here
and rebuild.
"""
import base64
import io
import os
import re
import sys
import urllib.request

try:
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
except ImportError:
    sys.exit("Needs fontTools and brotli:  pip install fonttools brotli")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_CSS = os.path.join(ROOT, "fonts", "resume-fonts.css")
GOOGLE_CSS = "https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;600;700&display=swap"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/157.0.0.0 Safari/537.36"
SUBSETS = ("latin-ext", "latin")              # order matters: latin is declared last
KERN_FLOOR = -90                               # font units (1000/em)
FAMILY = "Resume Sans"
WEIGHT_NAMES = {400: "Regular", 600: "Semibold", 700: "Bold"}
# family name -> (weight, extra advance in em); applies to the latin subset only
TRACKED = {"Resume Sans Heading": (700, 0.12), "Resume Sans Label": (600, 0.06)}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def google_subsets():
    css = fetch(GOOGLE_CSS).decode()
    found = {}
    for sub, body in re.findall(r"/\* ([\w-]+) \*/\s*@font-face\s*\{(.*?)\}", css, re.S):
        if sub in SUBSETS and sub not in found:
            url = re.search(r"url\((https://[^)]+)\)", body).group(1)
            rng = re.search(r"unicode-range:\s*([^;]+);", body).group(1).strip()
            found[sub] = (url, rng)
    missing = set(SUBSETS) - set(found)
    if missing:
        sys.exit("Google Fonts CSS did not list subsets: %s" % ", ".join(sorted(missing)))
    return found


def clamp_kerning(font, floor=KERN_FLOOR):
    changed = 0
    for lookup in font["GPOS"].table.LookupList.Lookup:
        for st in lookup.SubTable:
            if lookup.LookupType == 9:
                st = st.ExtSubTable
            records = []
            if hasattr(st, "PairSet"):
                records = [r.Value1 for ps in st.PairSet for r in ps.PairValueRecord]
            elif hasattr(st, "Class1Record"):
                records = [c2.Value1 for c1 in st.Class1Record for c2 in c1.Class2Record]
            for v in records:
                if v is not None and getattr(v, "XAdvance", 0) and v.XAdvance < floor:
                    v.XAdvance = floor
                    changed += 1
    return changed


def add_tracking(font, em):
    add = round(font["head"].unitsPerEm * em)
    hmtx = font["hmtx"].metrics
    for g, (adv, lsb) in list(hmtx.items()):
        hmtx[g] = (adv + add, lsb)
    font["hhea"].advanceWidthMax += add


def rename(font, family, weight):
    style = WEIGHT_NAMES[weight]
    ps = family.replace(" ", "") + "-" + style
    name = font["name"]
    keep = {0, 7, 8, 9, 11, 12, 13, 14}          # copyright, trademark, vendor, designer, URLs, license
    name.names = [n for n in name.names if n.nameID in keep]
    for nid, val in {1: family, 2: "Regular", 3: ps, 4: family + " " + style, 5: "Version 1.000; built from Source Sans 3 (SIL OFL 1.1)", 6: ps}.items():
        name.setName(val, nid, 3, 1, 0x409)
    for tag in ("STAT",):
        if tag in font:
            del font[tag]
    font["OS/2"].usWeightClass = weight


def woff2_b64(font):
    font.flavor = "woff2"
    buf = io.BytesIO()
    font.save(buf)
    return base64.b64encode(buf.getvalue()).decode(), len(buf.getvalue())


def face(family, weight, b64, rng):
    return ("@font-face {\n  font-family: \"%s\";\n  font-style: normal;\n  font-weight: %d;\n  font-display: block;\n"
            "  src: url(data:font/woff2;base64,%s) format(\"woff2\");\n  unicode-range: %s;\n}\n" % (family, weight, b64, rng))


def main():
    subsets = google_subsets()
    blocks, report = [], []
    for sub in SUBSETS:
        url, rng = subsets[sub]
        raw = fetch(url)
        for weight in (400, 600, 700):
            f = instancer.instantiateVariableFont(TTFont(io.BytesIO(raw)), {"wght": weight}, updateFontNames=False)
            n = clamp_kerning(f)
            rename(f, FAMILY, weight)
            b64, size = woff2_b64(f)
            blocks.append(face(FAMILY, weight, b64, rng))
            report.append("%-20s %-9s %d  %6d bytes  kerning capped: %d" % (FAMILY, sub, weight, size, n))
            for fam, (tw, em) in TRACKED.items():
                if tw == weight and sub == "latin":
                    t = instancer.instantiateVariableFont(TTFont(io.BytesIO(raw)), {"wght": weight}, updateFontNames=False)
                    clamp_kerning(t)
                    add_tracking(t, em)
                    rename(t, fam, weight)
                    tb64, tsize = woff2_b64(t)
                    blocks.append(face(fam, weight, tb64, rng))
                    report.append("%-20s %-9s %d  %6d bytes  +%.2fem tracking" % (fam, sub, weight, tsize, em))
    header = ("/* Generated by tools/build_fonts.py — do not edit by hand.\n"
              "   \"Resume Sans\" is a modified build of Source Sans 3 (Copyright 2010-2020 Adobe), licensed\n"
              "   under the SIL Open Font License 1.1 (see OFL.txt). Static weights, kerning capped at %d/1000 em,\n"
              "   and two tracked variants; renamed because \"Source\" is a Reserved Font Name. */\n" % KERN_FLOOR)
    os.makedirs(os.path.dirname(OUT_CSS), exist_ok=True)
    with open(OUT_CSS, "w", encoding="utf-8") as fh:
        fh.write(header + "\n".join(blocks))
    print("\n".join(report))
    print("wrote %s (%d bytes)" % (os.path.relpath(OUT_CSS, ROOT), os.path.getsize(OUT_CSS)))


if __name__ == "__main__":
    main()
