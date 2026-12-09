# RATEENA SOUND: Stage 01 Chapters 1 and 2, App Handoff Package (v1)

Local package for Grok App Builder. It adds Stage 01 "Space and Room Programme" Chapters 1 and 2 to the RATEENA SOUND app, in English and Arabic. It follows the structure of the Stage 00 handoff (`stage0-chapters-v3`).

## Contents

| Path | What it is |
|---|---|
| `BUILDER-PROMPT.txt` | The prompt for Grok App Builder. |
| `RESPONSIVE-SPEC.md` | Breakpoints, banner and figure rules, RTL behaviour, writing rules. |
| `texts/stage01-ch01-en.md`, `texts/stage01-ch01-ar.md` | Chapter 1 text, app ready. |
| `texts/stage01-ch02-en.md`, `texts/stage01-ch02-ar.md` | Chapter 2 text, app ready, with `[[figure:NN]]` placement markers. |
| `stage01-ch01-{en,ar}.html`, `stage01-ch02-{en,ar}.html` | Reference pages that render the chapter screen (open in a browser). |
| `images/banners/ch01/`, `images/banners/ch02/` | Header exports: PNG master at native size, JPG and WebP at 21 widths from 360 to 2560. |
| `images/figures/` | Nine Chapter 2 figures: PNG master 1600 x 900 (lossless), JPG and WebP at 480 to 1600. |
| `chapters.json` | Stage and chapter metadata, titles, strip labels, text and banner paths. |
| `figures.json` | Figure map, master sizes, alt texts, tone button positions and tone spec. |
| `manifest.json` | Every export with its size. |
| `LINT-REPORT.txt` | Checks: long dashes, RATEENA in Latin, AR/EN figure order, Western digits in Arabic. |
| `previews/` | Phone mockups of the Chapter 2 page: EN at the top, EN scrolled with the pinned title, AR scrolled with a figure. |
| `fonts/`, `rateena-logo.svg` | Bundled fonts (Montserrat, Noto Naskh Arabic) and logo, same as Stage 00. |
| `source/` | Copies of the inputs: original texts, original headers, original figures (unmodified). |
| `build_stage01_package.py` | Re-runnable build script (Python 3 + Pillow). |

## Approved decisions (Deeper, 9 Dec 2026)

1. The baked "Chapter 2 | Figure placeholder" header is removed from all nine figures, in this package only. The originals stay untouched.
2. Numbers are Western digits (42.9), even in the Arabic text.
3. The Arabic stage name "المساحات وبرنامج الغرف" is confirmed.
4. (Reversed at 05:55, then changed at 06:17.) The black label block directly under the header shows **only the stage**: the number 01 and the stage name, no chapter number or chapter title. The whole page scrolls, and a compact chapter title bar pins to the top once the label block has scrolled away. See `RESPONSIVE-SPEC.md` section 1.
5. Headers: the full header is shown uncropped at its native ratio at every breakpoint, full width, edge to edge.
6. The scattered "SNARE" letters in the Chapter 1 header are intentional and must never be altered.

## Rebuild

```
/usr/bin/python3 build_stage01_package.py
```

Options: `--skip-images` (texts and pages only), `--no-previews`, `--no-zip`, `--ar-digits verbatim|western` (default western), `--ch01 PATH` (replace the Chapter 1 header). The script never touches git or any repository.

## Figures (Chapter 2)

| Reference in text | Package master | Source file | Master size |
|---|---|---|---|
| Figure 01 | `images/figures/stage01-ch02-fig01.png` | `Ch2-Fig0-1.png` | 1600 x 900 |
| Figure 02 | `images/figures/stage01-ch02-fig02.png` | `Ch2-Fig0-2-with-button.png` | 1600 x 900 |
| Figure 03 (3 places) | `images/figures/stage01-ch02-fig03.png` | `Ch2-Fig0-3-with-button-dots.png` | 1600 x 900 |
| Figure 04 | `images/figures/stage01-ch02-fig04.png` | `Ch2-Fig0-4-with-button.png` | 1600 x 900 |
| Figure 05 | `images/figures/stage01-ch02-fig05.png` | `Ch2-Fig0-5-with-button-dots.png` | 1600 x 900 |
| Figure 03B | `images/figures/stage01-ch02-fig03B.png` | `Ch2-Fig0-3B-with-button-dots.png` | 1600 x 900 |
| Figure 06 | `images/figures/stage01-ch02-fig06.png` | `Ch2-Fig0-6-clean-with-buttons.png` | 1600 x 900 |
| Figure 07 | `images/figures/stage01-ch02-fig07.png` | `Ch2-Fig0-7-v7-human-outside.png` | 1600 x 900 |
| Figure 08 | `images/figures/stage01-ch02-fig08.png` | `Ch2-Fig0-8-v3-human-outside.png` | 1600 x 900 |

Placement order in EN and AR: 01, 02, 03, 03, 04, 05, 03, 03B, 06, 07, 08 (11 placements, 9 unique). Chapter 1 has no figures.

## Notes for review

- The strip at the bottom of the reference pages shows only Chapters 1 and 2, counter "01 / 02". Stage 01 has 10 chapters in the final outline; the builder should add the later chapters to the strip as their texts arrive.
- The bottom captions baked into the figures read "Figure 0-1" and so on, while the text says "(Figure 01)". Kept as approved artwork.
- The Arabic Chapter 1 text bolds "حجم الهواء وكثافة الهدوء"; the English does not. Kept verbatim.
