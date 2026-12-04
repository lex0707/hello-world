# PKI icon set, grotesk edition

The same 25 certificate-management subjects as `../pki`, redrawn as heavy,
solid, type-like glyphs: 24×24 grid, solid black shapes, 4px strokes with
butt ends and sharp joins, counters knocked out of the solid forms.

![preview](preview.png)

## Icons

| Certificates | Authorities | Keys & crypto | Apps & infra |
|---|---|---|---|
| certificate | signing-authority | private-key | app |
| valid | root-ca | public-key | install |
| expired | intermediate-ca | key-pair | deploy |
| expiring-soon | chain | encrypt | server |
| revoked | | decrypt | |
| renew | | hsm | |
| clm | | fingerprint | |
| csr | | trust-store | |
| policy | | | |

## Files

- `svg/<name>.svg`: one file per icon, 24×24 viewBox.
- `sprite.svg`: all icons as `<symbol id="pki-g-<name>">`.
- `sheet.html`: contact sheet on the light gray board.
- `build.py`: the source of truth. Edit the shapes there and re-run it:

```bash
python3 icons/pki-grotesk/build.py
```

Knockouts (the check inside the seal, the keyhole, the window dots) are SVG
masks, so the icons stay transparent and work on any background.

## Usage

```html
<svg width="24" height="24"><use href="icons/pki-grotesk/sprite.svg#pki-g-valid"/></svg>
```

To recolor, change `INK` in `build.py` and rebuild.
