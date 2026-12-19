# Hand gesture icons

20 hand gestures drawn as solid, sharp-cornered glyphs: 24×24 grid, angular
polygons only, no curves, finger gaps knocked out of the solid shape.

![preview](preview.png)

## Icons

| Open hand | Pointing | Symbols | Counting |
|---|---|---|---|
| raised-hand | pointing-up | thumbs-up | peace (2) |
| wave | pointing-right | thumbs-down | three |
| vulcan | pointing-down | ok | four |
| | pointing-left | fist | |
| | click | pinch | |
| | | rock | |
| | | love-you | |
| | | shaka | |
| | | fingers-crossed | |

All hands are built from one anatomy: a palm with four finger columns, each
finger raised, folded to a stub, or leaned, plus one of three thumbs (out,
folded, wide). The pointing and thumbs-down variants are rotations of the
same shape.

## Files

- `svg/<name>.svg`: one file per icon, 24×24 viewBox.
- `sprite.svg`: all icons as `<symbol id="hand-<name>">`.
- `sheet.html`: contact sheet.
- `build.py`: the source of truth. New gestures are one line each:

```python
"three": hand([UP, MID, RING_UP, STUB], thumb=THUMB_FOLDED),
```

Rebuild with:

```bash
python3 icons/hands/build.py
```

Gaps are SVG masks, so the icons stay transparent on any background.

## Usage

```html
<svg width="24" height="24"><use href="icons/hands/sprite.svg#hand-thumbs-up"/></svg>
```

To recolor, change `INK` in `build.py` and rebuild.
