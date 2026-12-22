# Athlivate Sans

The text font of the Athlivate Android app. It is a static cut of
[Allo](https://github.com/joshpuckett/allo) v1.2.5, which began from
[Inter](https://github.com/rsms/inter).

## What it is

- Four weights: Regular (400), Medium (500), SemiBold (600), Bold (700).
- Sharp shapes (Allo `ROND` 0), text optical size (`opsz` 14).
- Round dots on i, j and punctuation (Allo `ss05`, baked in).
- Latin, Cyrillic and the rupee sign (₹). No Arabic, no Devanagari.
- Tabular figures (`tnum`), slashed zero (`zero`) and kerning still work.
- Files: `fonts/ttf/AthlivateSans-{Regular,Medium,SemiBold,Bold}.ttf`, about 155 KB each, unhinted.

## Rebuild

1. Download Allo v1.2.5 and take `fonts/variable/AlloVariable.ttf`.
2. Install fontTools in a virtual environment: `python -m venv .venv && .venv/bin/pip install fonttools==4.60.1`.
3. Run `.venv/bin/python build.py path/to/AlloVariable.ttf`.

The script stops if the input hash is not the Allo v1.2.5 hash. Output goes to `fonts/ttf/`.
`specimen.png` is a proof of the four weights; `dots-check.png` shows the round dots.

## Licence

SIL Open Font License 1.1. See `OFL.txt`. There is no Reserved Font Name,
so the new name is allowed. You may use, change and share the font under the
same licence. You may not sell the font by itself.

## Credits

- Allo: Josh Puckett.
- Inter: The Inter Project Authors.
- Changes: Athlivate. See `FONTLOG.txt`.
