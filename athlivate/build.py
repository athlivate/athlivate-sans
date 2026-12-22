#!/usr/bin/env python3
"""Build Athlivate Sans static TTFs from the Allo variable font.

Usage: python build.py path/to/AlloVariable.ttf [out_dir]

Cuts four static instances at ROND 0 (sharp), opsz 14 (text), wght 400/500/600/700,
renames them to "Athlivate Sans", and drops every variation table.
Needs fontTools (tested with 4.60.1).
"""
import copy
import hashlib
import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

FAMILY = "Athlivate Sans"
PS_FAMILY = "AthlivateSans"
VERSION = "1.000"  # our own version; source version is recorded in FONTLOG.txt
EXPECTED_SHA256 = "57288cb3d84ea5646abbe4b0402baa81bfab62f83b41dfd9819e0b8b4746bb0e"  # Allo v1.2.5
COPYRIGHT = (
    "Copyright 2026 Athlivate. "
    "Based on Allo, Copyright 2026 Josh Puckett (https://joshpuckett.me). "
    "Portions Copyright (c) 2016 The Inter Project Authors (https://github.com/rsms/inter)"
)
# ROND 0 draws square dots (checked by rendering). SF Pro has round dots, so bake in
# ss05 (round dots) as the default shapes.
FREEZE_SS05 = True

# style name, wght, usWeightClass, bold flag
WEIGHTS = [
    ("Regular", 400, 400, False),
    ("Medium", 500, 500, False),
    ("SemiBold", 600, 600, False),
    ("Bold", 700, 700, True),
]
VARIATION_TABLES = ("fvar", "gvar", "STAT", "avar", "HVAR", "MVAR", "cvar")


def freeze_feature(font, tag):
    """Bake one GSUB single-substitution feature into the default glyphs.

    Copies each substitute's outline and metrics onto the glyph it replaces, so
    every path to that glyph (cmap, other features, composites) gets the new shape.
    """
    gsub = font["GSUB"].table
    mapping = {}
    for rec in gsub.FeatureList.FeatureRecord:
        if rec.FeatureTag != tag:
            continue
        for idx in rec.Feature.LookupListIndex:
            lookup = gsub.LookupList.Lookup[idx]
            for sub in lookup.SubTable:
                sub = getattr(sub, "ExtSubTable", sub)
                if not hasattr(sub, "mapping"):
                    sys.exit(f"{tag} has a non-single substitution; cannot freeze.")
                mapping.update(sub.mapping)
    glyf, hmtx = font["glyf"], font["hmtx"]
    for base, alt in mapping.items():
        new = copy.deepcopy(glyf[alt])
        if new.isComposite() and base in {c.glyphName for c in new.components}:
            sys.exit(f"{alt} references {base}; freezing would make a loop.")
        if hmtx[base][0] != hmtx[alt][0]:
            sys.exit(f"{alt} width differs from {base}; refusing to freeze.")
        glyf[base] = new
        hmtx[base] = hmtx[alt]
    return len(mapping)


def set_names(font, style, bold):
    name = font["name"]
    ps = f"{PS_FAMILY}-{style}"
    ribbi = style in ("Regular", "Bold")
    full = f"{FAMILY} {style}" if style != "Regular" else f"{FAMILY} Regular"
    keep = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17}
    name.names = [n for n in name.names if n.nameID in keep]
    values = {
        0: COPYRIGHT,
        1: FAMILY if ribbi else f"{FAMILY} {style}",
        2: style if ribbi else "Regular",
        3: f"{VERSION};ATHL;{ps}",
        4: full,
        5: f"Version {VERSION}",
        6: ps,
        16: FAMILY,
        17: style,
    }
    for name_id, value in values.items():
        name.removeNames(nameID=name_id)
        name.setName(value, name_id, 3, 1, 0x409)
        name.setName(value, name_id, 1, 0, 0)
    # Drop Mac names we did not set, so no "Allo" string stays behind.
    name.names = [n for n in name.names if n.platformID == 3 or n.nameID in values]
    os2, head = font["OS/2"], font["head"]
    fs = os2.fsSelection & ~0b1100001  # clear ITALIC(0), BOLD(5), REGULAR(6)
    fs |= 1 << 7  # USE_TYPO_METRICS (keep)
    fs |= (1 << 5) if bold else (1 << 6) if style == "Regular" else 0
    os2.fsSelection = fs
    head.macStyle = 1 if bold else 0
    head.fontRevision = float(VERSION)
    font["post"].italicAngle = 0


def build(src, out_dir):
    data = Path(src).read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        sys.exit(f"Input hash {digest} does not match Allo v1.2.5 ({EXPECTED_SHA256}).")
    out_dir.mkdir(parents=True, exist_ok=True)
    for style, wght, weight_class, bold in WEIGHTS:
        font = TTFont(src)
        font = instancer.instantiateVariableFont(
            font, {"ROND": 0, "opsz": 14, "wght": wght}, updateFontNames=False
        )
        for tag in VARIATION_TABLES:
            if tag in font:
                del font[tag]
        if FREEZE_SS05:
            count = freeze_feature(font, "ss05")
            print(f"{style}: froze ss05 round dots into {count} glyphs")
        font["OS/2"].usWeightClass = weight_class
        set_names(font, style, bold)
        path = out_dir / f"{PS_FAMILY}-{style}.ttf"
        font.save(path)
        print(f"{path.name}\t{path.stat().st_size} B")
    print(f"source sha256 {digest}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent / "fonts" / "ttf"
    build(sys.argv[1], out)
