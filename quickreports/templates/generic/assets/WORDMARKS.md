# SVG Wordmark Context Note

Notes for the static SVG wordmarks in this folder. They reproduce the lockup currently rendered by the live homepage header.

## Files

| File | Lockup | Text |
| --- | --- | --- |
| `actriant-wordmark-light.svg` | Horizontal | Black `ACTRIANT` |
| `actriant-wordmark-dark.svg` | Horizontal | White `ACTRIANT` |
| `actriant-research-labs-wordmark-light.svg` | Stacked | Black `ACTRIANT` + muted `Research Labs` |
| `actriant-research-labs-wordmark-dark.svg` | Stacked | White `ACTRIANT` + 55% white `Research Labs` |

All four have transparent backgrounds and tight `viewBox` bounds (`134.48 x 26` horizontal, `134.48 x 31` stacked). The light/dark pairs share identical geometry; only fills change.

## Source of truth

Derived from the live header, not the older Marcellus spec in `BRAND_PROTOCOL.md`:

- `components/site/site-header.tsx` — lockup markup and Tailwind classes
- `components/landing/hero.tsx` — homepage header uses `tone="dark"` and `lockup="default"`
- `public/actriant-a-mark.svg` — the A-mark paths

The current header sets `ACTRIANT` in **Jost**, so these assets do too. `BRAND_PROTOCOL.md` still lists Marcellus for the primary wordmark; treat the live header (this note) as the current wordmark treatment unless the protocol is revised.

## Font

- **Jost Medium (500)**, uppercase `ACTRIANT`, sentence-case `Research Labs`.
- Text is converted to **outlined paths**, so the SVGs render identically without loading a webfont. No `@font-face`, no font dependency.
- Glyph outlines were generated with `fontkit` from the static Jost Medium TTF (Google Fonts, OFL). The generator lays out each string, applies CSS-equivalent letter-spacing, then emits one `<path>` per glyph with `transform="translate(x baseline) scale(s -s)"` to flip the font's y-up coordinates into SVG space.
- Font metrics used: `unitsPerEm 1000`, `capHeight 700`, `ascent 1070`, `descent -375`.

## Sizing and layout

Values mirror the dark homepage header exactly. Treat them as the canonical spec.

| Property | Horizontal | Research Labs stacked |
| --- | --- | --- |
| A-mark box | `26 x 26` | `26 x 26` |
| Mark-to-text gap | `12px` (`gap-3`) | `12px` (`gap-3`) |
| Wordmark size | `15px` | `15px` |
| Wordmark weight | `500` | `500` |
| Wordmark tracking | `0.22em` (`3.3px`) | `0.22em` (`3.3px`) |
| Subtitle size | — | `12px` |
| Subtitle weight | — | `500` |
| Subtitle tracking | — | `0.02em` (`0.24px`) |
| Stack gap | — | `4px` (`mt-1`) |
| Line height | `1` | `1` |
| SVG height | `26` | `31` |
| SVG width | `mark + gap + text + trailing tracking` | `mark + gap + widest line + trailing tracking` |

- The A-mark is the full `307.47` unit viewBox scaled into a `26px` box (`scale(26 / 307.47)`), so its built-in padding matches the header `<Image>` rendering.
- Horizontal: mark and single-line text are vertically centered; the baseline sits at `markCenter + capHeight / 2`.
- Stacked: the text block is `15 + 4 + 12 = 31px`, the mark is centered against it, and each line's baseline accounts for `leading-none` (`line-height: 1`) half-leading.
- Width includes trailing letter-spacing, matching CSS, which leaves a small optical gutter after the final `T`.
- No outer clearspace is baked in. Add padding at placement time (recommended: at least the cap height of `ACTRIANT`, ~`10.5px` per 15px lockup).

## Colors

| Role | Value | Used in |
| --- | --- | --- |
| Mark orange (light) | `#e57b24` | A-mark front strokes |
| Mark orange (mid) | `#db5d1a` | A-mark depth stroke |
| Mark blush | `#ecbfac` | A-mark rear strokes |
| Wordmark, light background | `#000000` | Horizontal + stacked light |
| Wordmark, dark background | `#ffffff` | Horizontal + stacked dark |
| Subtitle, light background | `#666666` | Stacked light (`--color-muted`) |
| Subtitle, dark background | `#ffffff` at `fill-opacity="0.55"` | Stacked dark (header uses `text-white/55`) |

The mark is always full color; only the type switches between black, white, and the muted subtitle treatment.

## Accessibility

Each file includes `role="img"`, a `<title>`, and `aria-label` (`Actriant` / `Actriant Research Labs`). When inlining the SVG in React, keep or replace these with equivalent accessible names, and prefer the dark variants on `--color-ink` (`#150600`) backgrounds.

## Regenerating

The outlines are static. To regenerate after a brand change:

1. Load Jost Medium with `fontkit`.
2. Layout the string and add tracking between glyphs.
3. Emit per-glyph paths as `translate(x, baseline) scale(size / 1000, -size / 1000)`.
4. Reuse the five `<path>` elements from `public/actriant-a-mark.svg` in a group scaled by `26 / 307.47`.
5. Keep the sizing table above and the light/dark fill pairs consistent.

If the live header typography changes, update `components/site/site-header.tsx` first, then regenerate these assets to match.
