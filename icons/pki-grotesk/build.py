#!/usr/bin/env python3
"""Generate the PKI icon set, grotesk edition.

Style: 24x24 grid, solid black glyph-like shapes, heavy 4px strokes with butt
caps and sharp joins, counters knocked out of the solid shapes.
Run: python3 icons/pki-grotesk/build.py
Outputs: svg/<name>.svg, sprite.svg, sheet.html
"""
from pathlib import Path

HERE = Path(__file__).parent
INK = "#0a0a0a"
BG = "#ebebeb"
SW = 4  # default stroke width

# Element kinds, drawn in order:
#   ("fill", d)            solid black shape
#   ("stroke", d, w)       black stroke, butt caps, miter joins
#   ("rstroke", d, w)      black stroke, round caps/joins (for curvy bits)
#   ("cut", d)             knock a solid shape out of everything drawn so far
#   ("cutstroke", d, w)    knock a stroked line out of everything drawn so far
#   ("cutround", d, w)     same with round caps
# A black element that comes after cuts starts a new layer on top.


def fill(d):
    return ("fill", d)


def stroke(d, w=SW):
    return ("stroke", d, w)


def rstroke(d, w=SW):
    return ("rstroke", d, w)


def cut(d):
    return ("cut", d)


def cutstroke(d, w=2.5):
    return ("cutstroke", d, w)


def cutround(d, w=2.5):
    return ("cutround", d, w)


# --- shared pieces ---------------------------------------------------------
DISC = fill("M12 1.5a7.5 7.5 0 1 1 0 15 7.5 7.5 0 0 1 0-15z")
RIBBON = fill("M7.3 13.5 6 23l6-2.8 6 2.8-1.3-9.5z")
AWARD = [RIBBON, DISC]
DOC = fill("M2 2h8l4 4v16H2z")
DOC_LINES = [cutstroke("M5 11h5M5 15h5", 2)]
LOCK_BODY = fill("M3 11h18v11H3z")
KEYHOLE = [cut("M12 13.5a1.7 1.7 0 1 1 0 3.4 1.7 1.7 0 0 1 0-3.4z"), cutstroke("M12 16.5v3", 2.4)]
KEY = [
    stroke("M9.3 14.7 20.5 3.5"),
    stroke("M16.6 7.4 14 4.8M20 4l-2.6-2.6", 3.4),
    stroke("M7 13a4 4 0 1 1 0 8 4 4 0 0 1 0-8z", 3.6),
]

ICONS = {
    # --- certificates & lifecycle ---
    "certificate": AWARD + [cut("M12 7a2 2 0 1 1 0 4 2 2 0 0 1 0-4z")],
    "valid": AWARD + [cutstroke("M8.3 9.2l2.6 2.6 4.8-5.2", 2.6)],
    "expired": AWARD + [cutstroke("M12 4.8V9.8h3.4", 2.6)],
    "expiring-soon": AWARD + [cutstroke("M12 4.5v5.2", 2.6), cut("M12 11.8a1.4 1.4 0 1 1 0 2.8 1.4 1.4 0 0 1 0-2.8z")],
    "revoked": AWARD + [cutstroke("M8.8 5.8l6.4 6.4M15.2 5.8l-6.4 6.4", 2.6)],
    "renew": [
        stroke("M19 13a7 7 0 1 1-7-7"),
        fill("M12 1.5 18.5 6 12 10.5z"),
        fill("M12 10.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5z"),
    ],
    "clm": [
        stroke("M5 12a7 7 0 0 1 7-7M19 12a7 7 0 0 1-7 7"),
        fill("M12 1 17.5 5 12 9zM12 15 6.5 19l5.5 4z"),
        stroke("M9.2 12l2.1 2.1 3.8-4.2", 2.6),
    ],
    "csr": [DOC] + DOC_LINES + [
        cutstroke("M14 20.5 9.5 22l1.5-4.5L20 8.5l3.5 3.5z", 2.2),
        fill("M14 20.5 9.5 22l1.5-4.5L20 8.5l3.5 3.5z"),
    ],
    "policy": [DOC] + DOC_LINES + [
        cutstroke("M17 10.5l6 2.2v3.6c0 3.2-2.4 5.3-6 6.7-3.6-1.4-6-3.5-6-6.7v-3.6z", 2.4),
        fill("M17 10.5l6 2.2v3.6c0 3.2-2.4 5.3-6 6.7-3.6-1.4-6-3.5-6-6.7v-3.6z"),
    ],
    # --- authorities ---
    "signing-authority": [
        fill("M9.5 4.5a2.5 2.5 0 0 1 5 0V13h-5z"),
        fill("M3 13h18v5H3z"),
        stroke("M3 21.5h18", 3),
    ],
    "root-ca": [
        stroke("M12 8v4H6v4M12 12h6v4", 3),
        fill("M8 2h8v6H8zM2 16h8v6H2zM14 16h8v6h-8z"),
        cut("M12 3.7a1.3 1.3 0 1 1 0 2.6 1.3 1.3 0 0 1 0-2.6z"),
    ],
    "intermediate-ca": [
        stroke("M12 6v3M12 15v3", 3),
        fill("M8 2h8v4.5H8zM7 9h10v6H7zM8 17.5h8V22H8z"),
        cut("M12 10.7a1.3 1.3 0 1 1 0 2.6 1.3 1.3 0 0 1 0-2.6z"),
    ],
    "chain": [
        rstroke("M9.5 17H7.5a5 5 0 0 1 0-10h2M14.5 7h2a5 5 0 0 1 0 10h-2"),
        stroke("M8.5 12h7"),
    ],
    # --- keys & crypto ---
    "private-key": [
        stroke("M9.3 14.7 20.5 3.5"),
        stroke("M16.6 7.4 14 4.8M20 4l-2.6-2.6", 3.4),
        stroke("M7 13a4 4 0 1 1 0 8 4 4 0 0 1 0-8z", 3.6),
        cutstroke("M1.5 5.5h9v5h-9z", 2.4),
        stroke("M3.6 5.5V4a2.4 2.4 0 0 1 4.8 0v1.5", 2.2),
        fill("M1.5 5.5h9v5h-9z"),
    ],
    "public-key": [
        stroke("M8.3 15.7 16 8"),
        stroke("M13.4 10.6 10.8 8M16.5 7.5 13.9 4.9", 3.4),
        stroke("M6 13a4 4 0 1 1 0 8 4 4 0 0 1 0-8z", 3.6),
        stroke("M18.5 4l3.5-2M19.5 9h4M18.5 14l3.5 2", 3),
    ],
    "key-pair": [
        stroke("M9 15 19.5 4.5M16.4 7.6l-2.6-2.6M19.5 4.5 17 2M15 15 4.5 4.5M7.6 7.6l2.6-2.6M4.5 4.5 7 2", 3.4),
        stroke("M6.5 14a3.5 3.5 0 1 1 0 7 3.5 3.5 0 0 1 0-7zM17.5 14a3.5 3.5 0 1 1 0 7 3.5 3.5 0 0 1 0-7z", 3.4),
    ],
    "encrypt": [stroke("M7 11V7a5 5 0 0 1 10 0v4"), LOCK_BODY] + KEYHOLE,
    "decrypt": [stroke("M7 11V7a5 5 0 0 1 9.6-1.9"), LOCK_BODY] + KEYHOLE,
    "hsm": [
        stroke("M8 2v3M12 2v3M16 2v3M8 19v3M12 19v3M16 19v3M2 8h3M2 12h3M2 16h3M19 8h3M19 12h3M19 16h3", 2.6),
        fill("M5 5h14v14H5z"),
        cutstroke("M10 11.5V10a2 2 0 0 1 4 0v1.5", 2),
        cut("M8.5 11.5h7v5h-7z"),
    ],
    "fingerprint": [
        stroke("M20 16v-4a8 8 0 0 0-16 0v8", 3),
        stroke("M16 19v-7a4 4 0 0 0-8 0v10", 3),
        stroke("M12 12v10", 3),
    ],
    "trust-store": [
        stroke("M5 18.5v3.5M19 18.5v3.5", 3),
        fill("M2 2h20v17H2z"),
        cutstroke("M12 6.5a4 4 0 1 1 0 8 4 4 0 0 1 0-8z", 2.4),
        cutstroke("M12 9v1.5l1.3 1.3", 2),
        cutstroke("M17.5 10.5H19M5 10.5h1.5M12 3.8v1.5M12 15.7v1.5", 2),
    ],
    # --- apps & deployment ---
    "app": [
        fill("M2 3h20v18H2z"),
        cutstroke("M2 8.5h20", 2),
        cut("M5.5 4.6a1.1 1.1 0 1 1 0 2.2 1.1 1.1 0 0 1 0-2.2zM9 4.6a1.1 1.1 0 1 1 0 2.2 1.1 1.1 0 0 1 0-2.2z"),
        cutstroke("M8 14.5l2.7 2.7 5.3-5.8", 2.6),
    ],
    "install": [
        fill("M10 1.5h4V12h-4z"),
        fill("M3.5 11h17L12 19.5z"),
        stroke("M3 22h18", 3),
    ],
    "deploy": [
        fill("M7.5 11.5 2.5 16.5V21l5-2.5zM16.5 11.5l5 5V21l-5-2.5z"),
        fill("M12 1c3.2 2.6 4.8 6.6 4.8 11.4V18H7.2v-5.6C7.2 7.6 8.8 3.6 12 1z"),
        cut("M12 7a2.1 2.1 0 1 1 0 4.2 2.1 2.1 0 0 1 0-4.2z"),
        fill("M9 19.5h6L12 23.5z"),
    ],
    "server": [
        fill("M2 2h20v8H2zM2 14h20v8H2z"),
        cut("M5.5 4.7a1.3 1.3 0 1 1 0 2.6 1.3 1.3 0 0 1 0-2.6zM5.5 16.7a1.3 1.3 0 1 1 0 2.6 1.3 1.3 0 0 1 0-2.6z"),
        cutstroke("M10 6h8.5M10 18h8.5", 2.2),
    ],
}

ORDER = [
    "certificate", "valid", "expired", "expiring-soon", "revoked", "renew", "clm", "csr", "policy",
    "signing-authority", "root-ca", "intermediate-ca", "chain", "private-key", "public-key", "key-pair",
    "encrypt", "decrypt", "hsm", "fingerprint", "trust-store", "app", "install", "deploy", "server",
]
assert set(ORDER) == set(ICONS), set(ICONS) ^ set(ORDER)


def _black(el):
    kind = el[0]
    if kind == "fill":
        return f'<path d="{el[1]}" fill="{INK}"/>'
    cap = "round" if kind == "rstroke" else "butt"
    join = "round" if kind == "rstroke" else "miter"
    return (f'<path d="{el[1]}" fill="none" stroke="{INK}" stroke-width="{el[2]}" '
            f'stroke-linecap="{cap}" stroke-linejoin="{join}"/>')


def _cut(el):
    kind = el[0]
    if kind == "cut":
        return f'<path d="{el[1]}" fill="black"/>'
    cap = "round" if kind == "cutround" else "butt"
    return (f'<path d="{el[1]}" fill="none" stroke="black" stroke-width="{el[2]}" '
            f'stroke-linecap="{cap}" stroke-linejoin="{"round" if cap == "round" else "miter"}"/>')


def body(name, prefix):
    """Render an icon's elements as layers; each layer is masked by the cuts
    that follow it."""
    layers = []  # list of [blacks, cuts]
    cur = None
    for el in ICONS[name]:
        if el[0].startswith("cut"):
            if cur is None:
                raise ValueError(f"{name}: cut before any shape")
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
            defs.append(f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="0" y="0" width="24" height="24">'
                        f'<rect width="24" height="24" fill="white"/>'
                        + "".join(_cut(c) for c in cuts) + "</mask>")
            out.append(f'<g mask="url(#{mid})">\n    {shapes}\n  </g>')
        else:
            out.append(shapes)
    d = f"  <defs>{''.join(defs)}</defs>\n" if defs else ""
    return d + "  " + "\n  ".join(out)


def svg(name, prefix="pki-g-"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24">\n'
            f"{body(name, prefix)}\n</svg>\n")


def main():
    out = HERE / "svg"
    out.mkdir(exist_ok=True)
    for n in ORDER:
        (out / f"{n}.svg").write_text(svg(n))

    symbols = "\n".join(f'  <symbol id="pki-g-{n}" viewBox="0 0 24 24">\n{body(n, "pki-g-")}\n  </symbol>' for n in ORDER)
    (HERE / "sprite.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" style="display:none">\n{symbols}\n</svg>\n')

    cells = "\n".join(f'<figure><div class="ic">{svg(n)}</div><figcaption>{n}</figcaption></figure>' for n in ORDER)
    (HERE / "sheet.html").write_text(f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>PKI icons, grotesk</title>
<style>
  body {{ margin:0; background:{BG}; font: 12px/1.3 ui-monospace, SFMono-Regular, Menlo, monospace; color:{INK}; }}
  .grid {{ display:grid; grid-template-columns:repeat(5, 120px); gap:28px 36px; justify-content:center; padding:72px 40px; }}
  figure {{ margin:0; display:flex; flex-direction:column; align-items:center; gap:14px; }}
  .ic svg {{ width:56px; height:56px; display:block; }}
  figcaption {{ opacity:.7; }}
</style></head>
<body><div class="grid">
{cells}
</div></body></html>
""")
    print(f"wrote {len(ORDER)} icons to {out}")


if __name__ == "__main__":
    main()
