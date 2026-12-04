# PKI icon set

25 outline icons for certificate management, drawn to match a bold
"filled outline" style: 24×24 grid, 2px near-black stroke, round caps and
joins, closed shapes filled white.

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
- `sprite.svg`: all icons as `<symbol id="pki-<name>">`.
- `sheet.html`: contact sheet on the lime background.
- `build.py`: the source of truth. Edit the path data there and re-run it:

```bash
python3 icons/pki/build.py
```

## Usage

Inline a file, or reference the sprite:

```html
<svg width="24" height="24"><use href="icons/pki/sprite.svg#pki-valid"/></svg>
```

To recolor, change `STROKE` and `FILL` in `build.py` (or set them to
`currentColor` and a CSS variable) and rebuild.
