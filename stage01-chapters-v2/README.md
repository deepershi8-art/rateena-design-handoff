# RATEENA SOUND: Stage 01 Chapters 1 to 4, App Handoff Package (v2)

Local package for Grok App Builder. It adds Stage 01 "Space and Room Programme" **Chapters 3 and 4** to the RATEENA SOUND app, in English and Arabic, on top of Chapters 1 and 2 from v1. It follows the structure of the Stage 00 handoff (`stage0-chapters-v3`) and the v1 package (`stage01-chapters-v1`, left untouched).

## What is new in v2

| Item | Detail |
|---|---|
| Chapter 3, The Live Room: The Heart of the House | EN and AR pages, text, header. Figure spots are **plain text placeholders** (see below). |
| Chapter 4, Is the Live Room Big Enough for an Orchestra? | EN and AR pages, text, header. No figures. |
| Bottom strip | Now lists four chapters; counter "NN / 04". Chapters 1 and 2 are otherwise unchanged (same texts, headers, figures). |
| Headers for Ch3 and Ch4 | The supplied artwork, untouched, exported in 3 display sizes: desktop, tablet, mobile. |
| Builder prompt | `BUILDER-PROMPT.txt` is now the v2 prompt (add Chapters 3 and 4). |

## Contents

| Path | What it is |
|---|---|
| `BUILDER-PROMPT.txt` | The prompt for Grok App Builder (Chapters 3 and 4). |
| `RESPONSIVE-SPEC.md` | Breakpoints, banner and figure rules, RTL behaviour, writing rules. Section 0 is new in v2. |
| `texts/stage01-ch0{1,2,3,4}-{en,ar}.md` | Chapter texts, app ready. Ch2 has `[[figure:NN]]` markers, Ch3 has `[[placeholder:LABEL]]` markers. |
| `stage01-ch0{1,2,3,4}-{en,ar}.html` | Reference pages that render each chapter screen (open in a browser). |
| `images/banners/ch01/`, `images/banners/ch02/` | Unchanged from v1: PNG master and JPG/WebP at 21 widths. |
| `images/banners/ch03/`, `images/banners/ch04/` | PNG master 1500 x 484 plus 3 display sizes in WebP and JPG (mobile also PNG). |
| `images/figures/` | Unchanged from v1: nine Chapter 2 figures. |
| `chapters.json`, `figures.json`, `manifest.json` | Chapter metadata (now four chapters, with placeholder lists), figure map, every export with its size. |
| `LINT-REPORT.txt` | Checks: long dashes, RATEENA in Latin, AR/EN figure and placeholder order, Western digits in Arabic. |
| `previews/` | Mockups: Ch3 phone (EN top, EN scrolled with pinned title, AR placeholder), Ch4 phone AR, Ch4 tablet, Ch3 desktop, Ch2 phone with the four tabs. |
| `fonts/`, `rateena-logo.svg` | Bundled fonts (Montserrat, Noto Naskh Arabic) and logo. |
| `source/` | Copies of the inputs: original texts, original headers, original figures (unmodified). |
| `build_stage01_package.py` | Re-runnable build script (Python 3 + Pillow). |

## Header sizes for Chapters 3 and 4

The supplied headers are 1500 x 484. The same three display sizes apply to both chapters:

| Display | File | Size |
|---|---|---|
| Desktop | `stage01-chNN-banner-desktop-1500.webp`, `.jpg` | 1500 x 484 (native, not upscaled) |
| Tablet | `stage01-chNN-banner-tablet-800.webp`, `.jpg` | 800 x 258 |
| Mobile | `stage01-chNN-banner-mobile-780.webp`, `.jpg`, `.png` | 780 x 252 |
| Master | `stage01-chNN-banner-full.png` | 1500 x 484, identical pixels to the supplied file |

Always the full header at its native ratio (3.099 : 1), edge to edge, never cropped.

## Figure placeholders (Chapter 3)

Deeper asked for the interactive figures to be typed as plain labels for now. They appear as a dashed box with the label and a small "PLACEHOLDER, TO BE REPLACED LATER" line.
EN labels: Figure CH.3-1, Figure CH.3-2, Interactive Figure 1 to 5. AR labels: Figure ch.3-1, Figure ch.3-2, Interactive Figure 1 to 5 (Deeper's variants "Figure ch3-2", "Intereactive figure 1", "Int figure 2" and so on were normalised to these clean forms).

## Text handling in the package (not in the source files)

Deeper's final texts are kept verbatim in `design/stage01-new/` (`Stage01-Ch03-{AR,EN}-Deeper-2026-12-14-final.txt`, `Stage01-Ch04-{AR,EN}-Deeper-2026-12-14.txt`). In `texts/*.md` only these mechanical changes are made, so the app rules hold:
1. The Arabic transliterations of RATEENA are written as RATEENA in Latin letters.
2. One spaced hyphen used as a dash in the Arabic Ch3 text becomes an Arabic comma.
3. The figure labels are normalised as above and marked as placeholders.
4. The "Stage 01 | Chapter N:" line is the chapter title; figure markers become `[[...]]`.
No other wording is changed.

## Approved decisions carried over from v1 (Deeper, 9 Dec 2026)

1. Numbers are Western digits (42.9), even in the Arabic text.
2. The Arabic stage name "المساحات وبرنامج الغرف" is confirmed.
3. The black label block directly under the header shows only the stage (01 and the stage name). The whole page scrolls, and a compact chapter title bar pins to the top once the label block has scrolled away.
4. Headers are shown full, uncropped, at their native ratio at every breakpoint, edge to edge.
5. The scattered "SNARE" letters in the Chapter 1 header are intentional and must never be altered.

## Rebuild

```
/usr/bin/python3 build_stage01_package.py
```

Options: `--skip-images` (texts and pages only), `--no-previews`, `--no-zip`, `--figures` (rebuild the Ch2 figures, off by default). The script never touches git or any repository.
