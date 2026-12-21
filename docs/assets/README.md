# Figures and identity

Everything visual in this repository comes from one small design system, because a
verification harness shouldn't ask you to trust a diagram it can't regenerate.

## The mark

A slab **A** with an open apex, crossed by a single rust bar. The bar is the gate: work
passes through it or it doesn't leave the run. Rust appears nowhere else except the gates
themselves — verification, review, budget reservation, resume — so the color carries
meaning rather than decoration.

## System

| | Light | Dark |
| --- | --- | --- |
| Ink | `#1B1E23` | `#E8EBEE` |
| Gate (rust) | `#A8441F` | `#E07C50` |
| Model sessions (slate) | `#3E5568` | `#8FB0C9` |
| Approved | `#1F6B4A` | `#5FBF94` |
| Caution | `#8A5A12` | `#D9A94E` |

Shape does as much work as color, so the figures survive grayscale and color-vision
differences: the controller is solid ink, gates carry a rust edge, stores are flat panels,
and anything external, optional, or not yet implemented is dashed. Proposed work is never
drawn with the same stroke as running code.

Type is Noto Sans for prose and Noto Sans Mono for identifiers, converted to outlines.
GitHub sandboxes SVG images and won't load webfonts, so outlining is the only way the
figures look the same on every machine. Each figure carries a `<title>` and `<desc>`, and
the Markdown around it carries real alt text.

## Light and dark

Documents select figures with `<picture>` and `prefers-color-scheme`. That setting follows
the reader's system rather than GitHub's theme, so a dark GitHub theme on a light machine
can still receive the light figure. Figures therefore carry their own solid background and
read as plates when the themes disagree, instead of losing their text.

## Regenerating

The generators live in [`src/`](src/) and need Python with `fonttools` plus the Noto Sans
and Noto Sans Mono fonts. `art.py` holds the tokens and primitives, `figs.py` the diagrams,
`brand.py` the banner, wordmark, symbol, and social preview.

```sh
cd docs/assets/src
python3 figs.py          # diagrams, both themes
python3 brand.py         # identity and social preview
```

If you change a mechanism, change its figure in the same pull request. Bounds in these
diagrams are exact — three repairs per verification step rather than per run, four review
rounds per sequence — and a figure that's merely close is worse than no figure.

## Social preview

`brand/social-preview.svg` is the source for the 1280×640 repository card. GitHub only
accepts that image through Settings → Social preview, so it has to be rendered to PNG and
uploaded there by hand; committing it here doesn't make it live.
