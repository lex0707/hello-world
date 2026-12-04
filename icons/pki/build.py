#!/usr/bin/env python3
"""Generate the PKI icon set.

Style: 24x24 grid, 2px stroke, round caps/joins, closed shapes filled white.
Run from anywhere: python3 icons/pki/build.py
Outputs: icons/pki/svg/<name>.svg, icons/pki/sprite.svg, icons/pki/sheet.html
"""
from pathlib import Path

HERE = Path(__file__).parent
STROKE = "#111111"
FILL = "#ffffff"
BG = "#D4FF00"

# Each icon is a list of (path_d, filled). Filled shapes get the white fill
# and are drawn in list order, so later shapes knock out earlier ones.
W, N = True, False

# --- shared pieces ---------------------------------------------------------
# Award ribbon: the "certificate" base. Seal circle at (12,9) r6.5.
AWARD = [
    ("M8.6 14.3 7.5 22l4.5-2.5 4.5 2.5-1.1-7.7", W),
    ("M12 2.5a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13z", W),
]
# Document with the bottom-right corner left open for a badge.
DOC_OPEN = [("M11 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h8l6 6v2", W), ("M13 3v6h6", N)]
# Badge circle at (17.5,17.5) r5.5.
BADGE = [("M17.5 12a5.5 5.5 0 1 0 0 11 5.5 5.5 0 0 0 0-11z", W)]
# Key: bow bottom-left, shaft to top-right, teeth on the upper side.
KEY = [
    ("M10.2 13.8 19.5 4.5", N),
    ("M15.5 8.5 13.5 6.5M18.5 5.5 16.5 3.5", N),
    ("M7 12.5a4.5 4.5 0 1 0 0 9 4.5 4.5 0 0 0 0-9z", W),
]
LOCK_BODY = [("M4 11h16a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-6a2 2 0 0 1 2-2z", W)]

ICONS = {
    # --- certificates & lifecycle ---
    "certificate": AWARD + [("M12 7.5a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3z", N)],
    "valid": AWARD + [("M9.2 9.2l2 2 3.6-4.2", N)],
    "expired": AWARD + [("M12 5.8V9l2.2 1.5", N)],
    "expiring-soon": AWARD + [("M12 5.8v3.4M12 12.2v.01", N)],
    "revoked": AWARD + [("M9.8 6.8l4.4 4.4M14.2 6.8l-4.4 4.4", N)],
    "renew": DOC_OPEN + [
        ("M17 11a6 6 0 1 0 0 12 6 6 0 0 0 0-12z", W),
        ("M20.2 17a3.2 3.2 0 1 1-.9-2.3", N),
        ("M20.6 12.6v2.6H18", N),
    ],
    "clm": [
        ("M20 12a8 8 0 1 1-8-8c2.2 0 4.3.9 5.8 2.4L20 8.5", N),
        ("M20.5 4v4.5H16", N),
        ("M9 12.2l2 2 4-4.4", N),
    ],
    "csr": DOC_OPEN + [
        ("M21.3 12.7a2.2 2.2 0 0 0-3.1-3.1l-6.7 6.7-.8 3.9 3.9-.8z", W),
    ],
    "policy": DOC_OPEN + [
        ("M17.5 12.2l4.5 1.7v3.3c0 2.7-1.9 4.4-4.5 5.3-2.6-.9-4.5-2.6-4.5-5.3v-3.3z", W),
    ],
    # --- authorities ---
    "signing-authority": [
        ("M5 22h14", N),
        ("M9.5 14V9.2C9.5 7.6 8.5 7.2 8.5 5.5a3.5 3.5 0 0 1 7 0c0 1.7-1 2.1-1 3.7V14", W),
        ("M4 18.5V16a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v2.5z", W),
    ],
    "root-ca": [
        ("M12 8.5v3.5H6V16M12 12h6v4", N),
        ("M9 2h6a1.5 1.5 0 0 1 1.5 1.5v3.5A1.5 1.5 0 0 1 15 8.5H9A1.5 1.5 0 0 1 7.5 7V3.5A1.5 1.5 0 0 1 9 2z", W),
        ("M12 5.2v.01", N),
        ("M3.5 16h5A1.5 1.5 0 0 1 10 17.5v3A1.5 1.5 0 0 1 8.5 22h-5A1.5 1.5 0 0 1 2 20.5v-3A1.5 1.5 0 0 1 3.5 16z", W),
        ("M15.5 16h5a1.5 1.5 0 0 1 1.5 1.5v3a1.5 1.5 0 0 1-1.5 1.5h-5a1.5 1.5 0 0 1-1.5-1.5v-3a1.5 1.5 0 0 1 1.5-1.5z", W),
    ],
    "intermediate-ca": [
        ("M12 6.5v3M12 14.5v3", N),
        ("M9.5 2h5A1.5 1.5 0 0 1 16 3.5v1.5a1.5 1.5 0 0 1-1.5 1.5h-5A1.5 1.5 0 0 1 8 5V3.5A1.5 1.5 0 0 1 9.5 2z", W),
        ("M8.5 9.5h7A1.5 1.5 0 0 1 17 11v2a1.5 1.5 0 0 1-1.5 1.5h-7A1.5 1.5 0 0 1 7 13v-2a1.5 1.5 0 0 1 1.5-1.5z", W),
        ("M12 12v.01", N),
        ("M9.5 17.5h5a1.5 1.5 0 0 1 1.5 1.5v1.5a1.5 1.5 0 0 1-1.5 1.5h-5A1.5 1.5 0 0 1 8 20.5V19a1.5 1.5 0 0 1 1.5-1.5z", W),
    ],
    "chain": [
        ("M9.5 17H7.5a5 5 0 0 1 0-10h2", N),
        ("M14.5 7h2a5 5 0 0 1 0 10h-2", N),
        ("M8.5 12h7", N),
    ],
    # --- keys & crypto ---
    "private-key": KEY + BADGE + [
        ("M15.2 17.3h4.6a1 1 0 0 1 1 1v2a1 1 0 0 1-1 1h-4.6a1 1 0 0 1-1-1v-2a1 1 0 0 1 1-1z", W),
        ("M16 17.3v-1.1a1.5 1.5 0 0 1 3 0v1.1", N),
    ],
    "public-key": KEY + [
        ("M13.5 13.2a7 7 0 0 1 0 7.6", N),
        ("M16.8 11.2a10.5 10.5 0 0 1 0 11.6", N),
    ],
    "key-pair": [
        ("M9.6 14.4 19 5M16 8l-2-2M19 5l-2-2", N),
        ("M14.4 14.4 5 5M8 8l2-2M5 5l2-2", N),
        ("M7 13.5a3.5 3.5 0 1 0 0 7 3.5 3.5 0 0 0 0-7z", W),
        ("M17 13.5a3.5 3.5 0 1 0 0 7 3.5 3.5 0 0 0 0-7z", W),
    ],
    "encrypt": LOCK_BODY + [
        ("M7.5 11V7.5a4.5 4.5 0 0 1 9 0V11", N),
        ("M8 16v.01M12 16v.01M16 16v.01", N),
    ],
    "decrypt": LOCK_BODY + [
        ("M7.5 11V7.5a4.5 4.5 0 0 1 8.8-1.3", N),
        ("M12 15v2", N),
    ],
    "hsm": [
        ("M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3", N),
        ("M7 5h10a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2z", W),
        ("M9.5 11.5h5a1 1 0 0 1 1 1v2a1 1 0 0 1-1 1h-5a1 1 0 0 1-1-1v-2a1 1 0 0 1 1-1z", W),
        ("M10.5 11.5v-1a1.5 1.5 0 0 1 3 0v1", N),
    ],
    "fingerprint": [
        ("M19 15v-3.5a7 7 0 0 0-14 0v7", N),
        ("M15.5 18v-6.5a3.5 3.5 0 0 0-7 0v9", N),
        ("M12 11.5V22", N),
    ],
    "trust-store": [
        ("M5 3h14a2 2 0 0 1 2 2v13a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z", W),
        ("M6 20v2M18 20v2", N),
        ("M12 7.5a4 4 0 1 0 0 8 4 4 0 0 0 0-8z", W),
        ("M12 10v1.5l1.2 1.2", N),
        ("M16 11.5h2M6 11.5h2M12 5.5v2", N),
    ],
    # --- apps & deployment ---
    "app": [
        ("M5 4h14a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z", W),
        ("M3 9h18", N),
        ("M6.5 6.5v.01M9.5 6.5v.01", N),
        ("M9.2 14.2l2 2 3.6-4.2", N),
    ],
    "install": [
        ("M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4", N),
        ("M12 3v12", N),
        ("M7.5 10.5 12 15l4.5-4.5", N),
    ],
    "deploy": [
        ("M8 13.5 4.5 17v3.5L8 18.5M16 13.5l3.5 3.5v3.5L16 18.5", N),
        ("M12 2.5c2.6 2.2 4 5.4 4 9.5v6H8v-6c0-4.1 1.4-7.3 4-9.5z", W),
        ("M12 7.3a1.7 1.7 0 1 0 0 3.4 1.7 1.7 0 0 0 0-3.4z", N),
        ("M10 18.5c0 2 .9 3 2 3s2-1 2-3", N),
    ],
    "server": [
        ("M4.5 3h15A1.5 1.5 0 0 1 21 4.5v4A1.5 1.5 0 0 1 19.5 10h-15A1.5 1.5 0 0 1 3 8.5v-4A1.5 1.5 0 0 1 4.5 3z", W),
        ("M4.5 14h15a1.5 1.5 0 0 1 1.5 1.5v4a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 19.5v-4A1.5 1.5 0 0 1 4.5 14z", W),
        ("M7 6.5v.01M7 17.5v.01M12 6.5h5M12 17.5h5", N),
    ],
}

# Display order on the contact sheet.
ORDER = [
    "certificate", "valid", "expired", "expiring-soon", "revoked", "renew", "clm", "csr", "policy",
    "signing-authority", "root-ca", "intermediate-ca", "chain", "private-key", "public-key", "key-pair",
    "encrypt", "decrypt", "hsm", "fingerprint", "trust-store", "app", "install", "deploy", "server",
]
assert set(ORDER) == set(ICONS), set(ICONS) ^ set(ORDER)


def paths(name, stroke=STROKE, fill=FILL):
    out = []
    for d, filled in ICONS[name]:
        f = fill if filled else "none"
        out.append(f'  <path d="{d}" fill="{f}"/>')
    return "\n".join(out)


def svg(name):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" '
        f'fill="none" stroke="{STROKE}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">\n'
        f"{paths(name)}\n</svg>\n"
    )


def main():
    out = HERE / "svg"
    out.mkdir(exist_ok=True)
    for name in ORDER:
        (out / f"{name}.svg").write_text(svg(name))

    # Sprite: <use href="sprite.svg#pki-valid">
    symbols = "\n".join(
        f'  <symbol id="pki-{n}" viewBox="0 0 24 24" fill="none" stroke="{STROKE}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round">\n{paths(n)}\n  </symbol>'
        for n in ORDER
    )
    (HERE / "sprite.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" style="display:none">\n{symbols}\n</svg>\n'
    )

    # Contact sheet, styled like the reference board.
    cells = "\n".join(
        f'<figure><div class="ic">{svg(n)}</div><figcaption>{n}</figcaption></figure>' for n in ORDER
    )
    (HERE / "sheet.html").write_text(f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>PKI icons</title>
<style>
  body {{ margin:0; background:{BG}; font: 12px/1.3 ui-monospace, SFMono-Regular, Menlo, monospace; color:#111; }}
  .grid {{ display:grid; grid-template-columns:repeat(5, 120px); gap:28px 36px; justify-content:center; padding:72px 40px; }}
  figure {{ margin:0; display:flex; flex-direction:column; align-items:center; gap:14px; }}
  .ic svg {{ width:56px; height:56px; display:block; }}
  figcaption {{ opacity:.75; }}
</style></head>
<body><div class="grid">
{cells}
</div></body></html>
""")
    print(f"wrote {len(ORDER)} icons to {out}")


if __name__ == "__main__":
    main()
