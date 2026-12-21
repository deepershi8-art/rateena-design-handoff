# RATEENA SOUND: Stage 01 Chapters 1 to 4, Responsive Spec (v2)

This spec covers the Chapter Page (Screen 05) for Stage 01, Chapters 1 to 4 (section 0 is new in v2; the rest is unchanged from v1 and applies to all four chapters). It follows the Stage 00 v3 layout and its `DESIGN-SPEC.md`, with the changes Deeper approved on 9 Dec 2026.

## 0. What v2 adds (Chapters 3 and 4)

- **Chapters.** Stage 01 now has four chapters in this package: 01 Why Room Size Matters, 02 The Room's Natural Resonance, 03 The Live Room: The Heart of the House, 04 Is the Live Room Big Enough for an Orchestra? The bottom strip lists all four and the counter reads "NN / 04". Strip labels for 03 and 04: "The live room" / "غرفة العزف الحيّة" and "Big enough for an orchestra?" / "تكفي للأوركسترا؟".
- **Layout.** Identical to sections 1, 3 and 6 below: fixed top bar, whole page scrolls, full uncropped header, black stage only label block, pinned chapter title, tabs at the bottom.
- **Headers for Ch3 and Ch4.** Native size 1500 x 484 (3.099 : 1), shown full width, uncropped. Exported in three display sizes, each in WebP and JPG (the mobile one also in PNG), in `images/banners/ch03/` and `images/banners/ch04/`:

| Display | File | Size |
|---|---|---|
| Desktop | `stage01-chNN-banner-desktop-1500.{webp,jpg}` | 1500 x 484 (native, not upscaled) |
| Tablet | `stage01-chNN-banner-tablet-800.{webp,jpg}` | 800 x 258 |
| Mobile | `stage01-chNN-banner-mobile-780.{webp,jpg,png}` | 780 x 252 |
| Master | `stage01-chNN-banner-full.png` | 1500 x 484 |

  Use `<picture>` with WebP and JPG sources, `srcset` with the width descriptors 780w, 800w and 1500w, and `sizes="100vw"`. The fallback `<img>` is the tablet JPG. Displayed height at full width: 390 px wide is 126 px, 430 is 139, 768 is 248, 834 is 269, 1024 is 330, 1440 is 465, 1920 is 620.
- **Figure placeholders (Ch3).** Plain text boxes until the real figures arrive: dashed bronze border, centred label, small line "PLACEHOLDER, TO BE REPLACED LATER" (AR "مكان مؤقت، سيتم استبداله لاحقاً"). Markers in the text files: `[[placeholder:LABEL]]`. EN labels: Figure CH.3-1, Figure CH.3-2, Interactive Figure 1 to 5. AR labels: Figure ch.3-1, Figure ch.3-2, Interactive Figure 1 to 5. Labels are always Latin and left to right. No audio, zoom or buttons on placeholders.
- **Sub-headings.** In Ch3 and Ch4 short standalone lines such as "1. Bass has room" or "Why these dimensions?" are `h3` sub-headings.
- **Arabic ratios.** Number ratios such as "1 : 1.54 : 2.22" are wrapped in a left to right span so they do not flip in RTL text.
- **Ch4** has no figures and no placeholders.

## 1. Screen layout and scroll behaviour (Deeper, 9 Dec 2026, 05:55, replaces the earlier "remove the stage block")

The screen is a fixed full viewport app with three fixed rows: **top bar · scrolling page · bottom strip**. The top bar and the bottom strip stay fixed. **The whole page scrolls** inside the middle row (`.page`), not only the inside of the card.

Opening stack, top to bottom, inside the scrolling page:

| # | Part | Content |
|---|---|---|
| 1 | Top bar (fixed) | BACK on one side, `EN | عربي` centred, RATEENA logo on the other side. 76 px on phones, up to 92 px. |
| 2 | Header banner | The chapter header, **full width, edge to edge, at its native ratio**, uncropped. |
| 3 | Stage label block (stage only) | On black, directly under the header. **Only the stage:** the large thin stage number "01" and the stage name "SPACE AND ROOM PROGRAMME" (AR "المساحات وبرنامج الغرف"). It does not show the chapter number or the chapter title, because the chapter tabs are in the bottom strip (Deeper, 9 Dec 2026, 06:17), (AR "الرنين الطبيعي للغرفة"). |
| 4 | Compact pinned title bar | Sticky, zero height in the flow, hidden at the top. |
| 5 | Chapter card | Warm white `#F5F2EC`, radius 14 px. Kicker `CHAPTER 0N`, title, bronze rule, body text and figures. 120 px bottom padding after the last paragraph. |
| 6 | Bottom strip (fixed) | Black. Meta row `CHAPTERS` and the counter, then the horizontally scrolling chapter items. As before. |

Scroll behaviour:
- **Scrolling down:** the header and the stage label block move up together and leave the screen.
- **Pinned title:** once the label block has left the top, the compact black bar slides down into view and stays pinned at the top of the scrolling area, above the text, for the rest of the chapter. It reads "CHAPTER 02 · THE ROOM'S NATURAL RESONANCE" (AR, RTL: "الفصل 02 · الرنين الطبيعي للغرفة"). The separator is a middle dot.
- **Scrolling back to the top:** the pinned bar slides back up out of view, and the header plus the label block return, restoring the original opening stack.
- **Implementation:** pure CSS `position: sticky; top: 0` on a zero height `.pin` wrapper that sits between the label block and the card, with an absolutely positioned `.pinbar` inside it (`transform: translateY(-100%)` hidden, `translateY(0)` shown, transition .32 s). A little JavaScript with `IntersectionObserver` (root = the scrolling page, threshold 0) observes the label block and toggles `.on` on `.pin` when the label is no longer visible. Fallback: a passive scroll listener. No libraries.
- **Reduced motion:** `@media (prefers-reduced-motion: reduce)` removes the transition, so the bar appears and disappears without sliding.
- The card no longer scrolls internally; it grows with its content and the page scrolls.
- The card keeps its own chapter kicker and title ("CHAPTER 02" and "The Room's Natural Resonance") as in Stage 00. The pinned bar on scroll shows the chapter title, as agreed on the call.

## 2. Header banners

| Chapter | Master | Native ratio |
|---|---|---|
| 1: Why Room Size Matters | `images/banners/ch01/stage01-ch01-banner-full.png`, 2167 x 725 | 2.989 : 1 |
| 2: The Room's Natural Resonance | `images/banners/ch02/stage01-ch02-banner-full.png`, 2206 x 713 | 3.094 : 1 |

Rules:
- **The full header is shown uncropped at its native ratio at every breakpoint** (phone, tablet, desktop). Scale it to the full width of the screen, edge to edge. The height comes from the image's own ratio: `width:100%; height:auto`. No `max-height`, no `object-fit: cover`, no crop, no padding to a common ratio.
- The two headers have slightly different ratios (2.989 and 3.094). That is intended. Do not force them to one ratio.
- Never mirror banners in Arabic.
- The logo, "STAGE 01", "SPACE AND ROOM PROGRAMME", the chapter number and the title are baked into the artwork. Do not redraw, retype or re-letter them.
- **The scattered, partly reversed letters of "SNARE" in the Chapter 1 header are intentional.** They show the sound spreading and needing distance to form fully. Use the image as is. Never "fix" or re-letter it.
- CSS: `.banner{background:#000;display:flex;justify-content:center} .banner img{display:block;width:100%;height:auto}`.

Displayed height at full width:

| Screen width (CSS px) | Ch1 header height | Ch2 header height |
|---|---|---|
| 390 | 131 | 126 |
| 430 | 144 | 139 |
| 768 | 257 | 248 |
| 834 | 279 | 270 |
| 1024 | 343 | 331 |
| 1440 | 482 | 465 |
| 1920 | 642 | 621 |

Exports (both chapters), in `images/banners/chNN/`:

| File | Format | Widths (px) |
|---|---|---|
| `stage01-chNN-banner-full.png` | PNG master, lossless, native size | 2167 (Ch1), 2206 (Ch2) |
| `stage01-chNN-banner-{w}.jpg` | JPG q86 | 360, 390, 412, 430, 540, 640, 720, 768, 834, 1024, 1112, 1194, 1280, 1366, 1440, 1536, 1668, 1920, 2048, 2206, 2560 |
| `stage01-chNN-banner-{w}.webp` | WebP q82 | same widths |

The 2560 exports are upscaled from the masters (2167 and 2206 wide), only for 4K and DPR 2 desktops. Everything at or below 2206 is a downscale. Serve WebP with a JPG fallback through `<picture>`, with `srcset` of all widths and `sizes="100vw"`. The browser picks by device pixel ratio.

```html
<picture>
  <source type="image/webp" srcset="images/banners/ch02/stage01-ch02-banner-390.webp 390w, ... 2560w" sizes="100vw">
  <source type="image/jpeg" srcset="images/banners/ch02/stage01-ch02-banner-390.jpg 390w, ... 2560w" sizes="100vw">
  <img src="images/banners/ch02/stage01-ch02-banner-780.jpg" width="2206" height="713" alt="RATEENA SOUND, Stage 01, Chapter 02, The Room's Natural Resonance">
</picture>
```

## 3. Breakpoints and display classes

| Class | CSS viewport width | Banner asset | Figure asset |
|---|---|---|---|
| Phone | 320 to 599 | full banner, srcset 360 to 1280 (DPR 1 to 3) | full card width minus 8 px, srcset 480 to 1600, tap to zoom |
| Phone large | 430 | same | same |
| Tablet portrait | 600 to 1023 (768, 834) | full banner, srcset 768 to 2048 | card content width, max 960 px |
| Tablet landscape | 1024 to 1279 | full banner | max 960 px |
| Desktop | 1280 to 1919 (1280, 1440) | full banner | max 960 px |
| Desktop large | 1920 and 2560 | full banner, srcset up to 2560 | max 960 px |

Other breakpoints from Stage 00 still apply: strip items widen from 80 to 88 px at 600 px. Tables (none in these two chapters) become stacked cards below 540 px.

## 4. Figures (Chapter 2 only; Chapter 1 has no figures)

Nine unique figures, 11 placements, in this order in EN and AR: **01, 02, 03, 03, 04, 05, 03, 03B, 06, 07, 08**.

| Text reference | Package file (master) | Source file | Master size |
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

- Each placement in the text is marked `[[figure:NN]]` in `texts/*.md`. Replace the marker with the figure. The inline text "(Figure NN)" stays as written.
- **High resolution.** The PNG master is 1600 x 900, lossless. It is the largest source available: the generator scripts draw at 2x and downscale to 1600 x 900, so no larger file exists. Responsive sizes: `stage01-ch02-fig{NN}-{w}.jpg` and `.webp` at 480, 640, 800, 960, 1200 and 1600 px (JPG q90, WebP q90). Use them with `srcset`/`sizes`, and never ship a downscaled-only copy.
- **The baked "Chapter 2 | Figure placeholder" header (title and subline) has been removed** from all nine package figures, approved by Deeper on 9 Dec 2026. The strip is filled with the figure's black background. The bottom captions ("Figure 0-1: ...") and everything else are unchanged. The originals in `stage01-new/figures/final` were not touched, and the locked Figure 0-6 original is intact.
- Layout: a figure is a block between paragraphs, full content width on phones (card inner edges minus 8 px, radius 10 px), centred with max width 960 px on tablet and desktop.
- Figure `sizes` attribute: `(max-width:599px) calc(100vw - 32px), (max-width:767px) min(calc(100vw - 80px), 960px), min(74vw, 960px)`.
- **Tap to zoom:** tapping or clicking a figure opens it full screen on black, at the lossless master (1600 px wide, horizontal scroll if the screen is narrower), with a CLOSE button. The reference pages implement this with a `<dialog>` and `data-master`.
- Tone buttons: the Hz play buttons are baked into the figure images. In the reference pages invisible buttons sit exactly over them (coordinates in `figures.json`, in px of the 1600 x 900 master and in percent). Pressing one plays a pure sine tone: 2.0 s, 50 ms fades, level 0.5, 48 kHz, the same as the approved interactive prototypes. Keep this behaviour if the app supports audio.

| Figure | Tone buttons (Hz) |
|---|---|
| 01 | none |
| 02, 03 | 85.8 |
| 03B | 128.6 |
| 04, 05 | 42.9 |
| 06, 07 | 42.9, 85.8, 128.6, 171.5 |
| 08 | 14.3, 28.6, 42.9, 57.2 |

## 5. Texts

- `texts/stage01-ch01-en.md`, `texts/stage01-ch01-ar.md`, `texts/stage01-ch02-en.md`, `texts/stage01-ch02-ar.md`. Use verbatim.
- **Numbers are Western digits (42.9) everywhere, including the Arabic text** (approved by Deeper, 9 Dec 2026).
- Card title: the chapter title without the "Chapter N:" prefix, e.g. "Why Room Size Matters" / "ليه حجم الغرفة مهم؟".
- Stage 01 name: "SPACE AND ROOM PROGRAMME" / "المساحات وبرنامج الغرف" (confirmed). It is baked into the headers and is not shown as a separate line.

## 6. Arabic and RTL

- `dir="rtl"`: mirror the top bar, card alignment, list indents and strip order (chapter 01 starts on the right). Flip the back chevron.
- Banners and figures are **not** mirrored.
- Latin words (RATEENA, RATEENA SOUND, Nodes (N), Antinodes (A), standing wave, Figure NN) stay in Latin letters inside LTR isolated spans (`unicode-bidi: isolate`).
- Arabic body 16 px, line height 1.9, Noto Naskh Arabic. Numbers in the text stay Western digits.
- The counter "NN / 02" is always LTR.

## 7. Writing rules

- Write RATEENA in Latin letters only, in English and Arabic alike. Never transliterate it.
- No long dashes anywhere in the app: no em dash, no en dash, no spaced hyphen used as a dash. Use a comma, a full stop, a colon or a line break.

## 8. Colours and fonts (unchanged from Stage 00)

Background `#000000`, gold `#C2AD90`, hairlines `rgba(194,173,144,.25)`, card `#F5F2EC`, ink `#141210`, body `#2B2722`, bronze `#8A7558`. Fonts: Montserrat (Latin) and Noto Naskh Arabic, both in `fonts/`.
