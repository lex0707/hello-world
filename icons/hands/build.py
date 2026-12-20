#!/usr/bin/env python3
"""Generate the hand gesture icon set.

Style: 24x24 grid, solid black angular shapes, no curves, sharp corners.
Finger gaps are knocked out with SVG masks so icons stay transparent.
Run: python3 icons/hands/build.py
Outputs: svg/<name>.svg, sprite.svg, sheet.html
"""
from pathlib import Path

HERE = Path(__file__).parent
INK = "#0a0a0a"
BG = "#ebebeb"
GAP = 1.0  # width of the knocked-out gaps between fingers


def fill(d):
    return ("fill", d)


def stroke(d, w=2.0):
    return ("stroke", d, w)


def cut(d):
    return ("cut", d)


def cutstroke(d, w=GAP):
    return ("cutstroke", d, w)


def poly(*pts):
    return "M" + "L".join(f"{x} {y}" for x, y in pts) + "z"


# --- hand anatomy, palm facing the viewer, fingers up -----------------------
# Four finger columns across a 15-unit palm (x 4.5..19.5).
COLS = [(4.5, 8.25), (8.25, 12.0), (12.0, 15.75), (15.75, 19.5)]
PALM_TOP = 11.0
STUB = 8.5  # top of a folded finger
PALM = poly((4.5, PALM_TOP), (19.5, PALM_TOP), (19.5, 20), (17, 23), (7, 23), (4.5, 20))


def finger(col, top, lean=0.0):
    """A straight finger in a column; lean shifts the tip sideways."""
    x0, x1 = COLS[col]
    return poly((x0, PALM_TOP + 0.5), (x0 + lean, top), (x1 + lean, top), (x1, PALM_TOP + 0.5))


def hand(tops, leans=(0, 0, 0, 0), thumb=None, extra=()):
    """tops: 4 finger tops (y). Use STUB for folded fingers.
    thumb: list of elements drawn after the hand (plus its own cuts)."""
    els = [fill(PALM)]
    for i, t in enumerate(tops):
        els.append(fill(finger(i, t, leans[i])))
    # gaps between neighbouring fingers, from above the shorter one into the palm
    for i in range(3):
        x = COLS[i][1]
        y0 = max(tops[i], tops[i + 1]) - 0.5
        if leans[i] or leans[i + 1]:
            # follow the lean: the gap runs from the palm knuckle up to the tips' midpoint
            xt = x + (leans[i] + leans[i + 1]) / 2
            els.append(cutstroke(f"M{x} 12.5L{xt} {y0}"))
        else:
            els.append(cutstroke(f"M{x} 12.5V{y0}"))
    els += list(thumb or [])
    els += list(extra)
    return els


# Thumb out to the side (open hand). A rotated rectangle, tip up-left.
THUMB_OUT = [
    fill(poly((3.5, 17.1), (-0.3, 11.7), (2.7, 9.5), (6.5, 14.9))),
]
# Thumb folded: a wedge on the palm's left side, split from the index finger.
THUMB_FOLDED = [
    fill(poly((4.5, 18.5), (1.6, 15.6), (1.6, 11.6), (4.5, 9.4))),
    cutstroke("M4.5 9V12", 1.0),
]
# Big thumb for shaka / love-you: longer, pointing left-up.
THUMB_WIDE = [
    fill(poly((3.2, 17.4), (-0.4, 8.3), (3.6, 6.5), (7.2, 15.6))),
    cutstroke("M4.5 6V11.6", 1.2),
]

UP, MID, RING_UP, PINKY_UP = 2.5, 1.0, 2.5, 5.0

# The pointing hand: index up, the rest folded, thumb folded.
POINT = hand([1.5, STUB, STUB, STUB], thumb=THUMB_FOLDED)

# Thumbs up: cuff, hand block with stacked fingers, thumb rising.
THUMBS_UP = [
    fill(poly((1.5, 12), (6, 12), (6, 22.5), (1.5, 22.5))),
    fill(poly((7, 10), (7, 4.5), (9.3, 2), (11.8, 4.5), (11.8, 10), (20.5, 10), (20.5, 22.5), (7, 22.5))),
    cutstroke("M6.5 11.5v11.5"),
    cutstroke("M11.5 13.2h9.5M11.5 16.3h9.5M11.5 19.4h9.5"),
]

# Fist: four knuckles, palm, thumb folded across the front.
FIST = hand([6.5, 6.0, 6.5, 7.5], extra=[cutstroke("M4.5 15.5H13.5V20.5")])

ICONS = {
    "raised-hand": hand([UP, MID, RING_UP, PINKY_UP], thumb=THUMB_OUT),
    "wave": hand([UP, MID, RING_UP, PINKY_UP], thumb=THUMB_OUT,
                 extra=[stroke("M21.5 6.5 23.5 4.5M21.8 11.5h2M21.5 16.5l2 2", 1.6)]),
    "pointing-up": POINT,
    "pointing-right": POINT,
    "pointing-down": POINT,
    "pointing-left": POINT,
    "click": hand([1.5, STUB, STUB, STUB], thumb=THUMB_FOLDED,
                  extra=[stroke("M10.5 3.5 12.5 1.5M11 7h2.5M1.5 4.5 3.5 2.5", 1.6)]),
    "peace": hand([UP, MID, STUB, STUB], leans=(-2.2, 1.6, 0, 0), thumb=THUMB_FOLDED),
    "three": hand([UP, MID, RING_UP, STUB], thumb=THUMB_FOLDED),
    "four": hand([UP, MID, RING_UP, PINKY_UP], thumb=THUMB_FOLDED),
    "thumbs-up": THUMBS_UP,
    "thumbs-down": THUMBS_UP,
    "ok": [
        fill(PALM),
        fill(finger(1, 3.5)), fill(finger(2, 2.0)), fill(finger(3, 5.0)),
        cutstroke("M12 12.5V3M15.75 12.5V4.5"),
        # thumb + index closing into an octagonal ring
        fill(poly((4.8, 7.0), (9.2, 7.0), (12.2, 10.0), (12.2, 14.4), (9.2, 17.4), (4.8, 17.4), (1.8, 14.4), (1.8, 10.0))),
        cut(poly((5.9, 9.6), (8.1, 9.6), (9.6, 11.1), (9.6, 13.3), (8.1, 14.8), (5.9, 14.8), (4.4, 13.3), (4.4, 11.1))),
        cutstroke("M12.2 10 12.2 14.4", 1.0),
    ],
    "fist": FIST,
    "rock": hand([UP, STUB, STUB, PINKY_UP], thumb=THUMB_FOLDED),
    "love-you": hand([UP, STUB, STUB, PINKY_UP], thumb=THUMB_WIDE),
    "shaka": hand([STUB, STUB, STUB, PINKY_UP], thumb=THUMB_WIDE),
    "vulcan": [
        fill(PALM),
        fill(poly((4.5, 11.5), (3.4, 3.0), (6.8, 3.0), (8.25, 11.5))),
        fill(poly((8.25, 11.5), (7.6, 1.5), (11.0, 1.5), (12.0, 11.5))),
        fill(poly((12.0, 11.5), (13.0, 1.5), (16.4, 1.5), (15.75, 11.5))),
        fill(poly((15.75, 11.5), (17.2, 3.0), (20.6, 3.0), (19.5, 11.5))),
        cutstroke("M8.25 12.5 7.4 2.5M15.75 12.5l.85-10"),
        cutstroke("M12 12.5V1", 1.6),
    ] + THUMB_OUT,
    # Side view: index leans in from the top, thumb hooks up from below,
    # the two tips meet and leave a triangular opening against the palm.
    "pinch": [
        fill(poly((7, 11), (19.5, 11), (19.5, 20), (17, 23), (9.5, 23), (7, 20))),
        fill(finger(1, STUB)), fill(finger(2, STUB)), fill(finger(3, STUB)),
        cutstroke("M12 12.5V8M15.75 12.5V8"),
        fill(poly((7, 12.5), (4.0, 2.6), (7.4, 2.0), (10.6, 12.5))),
        fill(poly((7, 22.5), (0.6, 18.8), (0.6, 6.4), (5.2, 4.0), (6.6, 6.8), (3.6, 8.3), (3.6, 16.8), (7, 18.8))),
    ],
    # Index straight up, middle finger lying across it; the middle's edges are
    # knocked through the index so it reads as being in front.
    "fingers-crossed": [
        fill(PALM),
        fill(finger(0, 1.5)),
        fill(finger(2, STUB)), fill(finger(3, STUB)),
        cutstroke("M12 12.5V8M15.75 12.5V8"),
        cutstroke("M8.25 11.5 3.0 2.6M12 11.5 6.0 1.4", 0.9),
        fill(poly((8.25, 11.5), (3.0, 2.6), (6.0, 1.4), (12, 11.5))),
    ] + THUMB_FOLDED,
}

TRANSFORMS = {
    "pointing-right": "rotate(90 12 12)",
    "pointing-down": "rotate(180 12 12)",
    "pointing-left": "rotate(-90 12 12)",
    "thumbs-down": "rotate(180 12 12)",
}

ORDER = [
    "raised-hand", "wave", "four", "three", "peace",
    "pointing-up", "pointing-right", "pointing-down", "pointing-left", "click",
    "thumbs-up", "thumbs-down", "ok", "fist", "pinch",
    "rock", "love-you", "shaka", "vulcan", "fingers-crossed",
]
assert set(ORDER) == set(ICONS), set(ICONS) ^ set(ORDER)


def _black(el):
    if el[0] == "fill":
        return f'<path d="{el[1]}" fill="{INK}"/>'
    return (f'<path d="{el[1]}" fill="none" stroke="{INK}" stroke-width="{el[2]}" '
            f'stroke-linecap="butt" stroke-linejoin="miter"/>')


def _cut(el):
    if el[0] == "cut":
        return f'<path d="{el[1]}" fill="black"/>'
    return (f'<path d="{el[1]}" fill="none" stroke="black" stroke-width="{el[2]}" '
            f'stroke-linecap="butt" stroke-linejoin="miter"/>')


def body(name, prefix):
    layers, cur = [], None
    for el in ICONS[name]:
        if el[0].startswith("cut"):
            cur[1].append(el)
        else:
            if cur is None or cur[1]:
                cur = [[], []]
                layers.append(cur)
            cur[0].append(el)
    defs, out = [], []
    for i, (blacks, cuts) in enumerate(layers):
        shapes = "\n    ".join(_black(b) for b in blacks)
        if cuts:
            mid = f"{prefix}{name}-m{i}"
            defs.append(f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="-4" y="-4" width="32" height="32">'
                        f'<rect x="-4" y="-4" width="32" height="32" fill="white"/>'
                        + "".join(_cut(c) for c in cuts) + "</mask>")
            out.append(f'<g mask="url(#{mid})">\n    {shapes}\n  </g>')
        else:
            out.append(shapes)
    inner = "  " + "\n  ".join(out)
    if name in TRANSFORMS:
        inner = f'  <g transform="{TRANSFORMS[name]}">\n{inner}\n  </g>'
    d = f"  <defs>{''.join(defs)}</defs>\n" if defs else ""
    return d + inner


def svg(name, prefix="hand-"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24">\n'
            f"{body(name, prefix)}\n</svg>\n")


def main():
    out = HERE / "svg"
    out.mkdir(exist_ok=True)
    for n in ORDER:
        (out / f"{n}.svg").write_text(svg(n))
    symbols = "\n".join(f'  <symbol id="hand-{n}" viewBox="0 0 24 24">\n{body(n, "hand-")}\n  </symbol>' for n in ORDER)
    (HERE / "sprite.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" style="display:none">\n{symbols}\n</svg>\n')
    cells = "\n".join(f'<figure><div class="ic">{svg(n)}</div><figcaption>{n}</figcaption></figure>' for n in ORDER)
    (HERE / "sheet.html").write_text(f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Hand icons</title>
<style>
  body {{ margin:0; background:{BG}; font: 12px/1.3 ui-monospace, SFMono-Regular, Menlo, monospace; color:{INK}; }}
  .grid {{ display:grid; grid-template-columns:repeat(5, 120px); gap:28px 36px; justify-content:center; padding:72px 40px; }}
  figure {{ margin:0; display:flex; flex-direction:column; align-items:center; gap:14px; }}
  .ic svg {{ width:64px; height:64px; display:block; overflow:visible; }}
  figcaption {{ opacity:.7; }}
</style></head>
<body><div class="grid">
{cells}
</div></body></html>
""")
    print(f"wrote {len(ORDER)} icons to {out}")


if __name__ == "__main__":
    main()
