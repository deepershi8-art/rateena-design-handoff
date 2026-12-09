#!/usr/bin/env python3
"""RATEENA SOUND | Stage 01 chapters (Ch1 + Ch2) handoff package builder.

Re-runnable. Local only: it never touches git, GitHub or any app repository.
Needs only Python 3 + Pillow (+ headless Google Chrome for the optional preview PNGs).

    /usr/bin/python3 build_stage01_package.py                      # rebuild everything
    /usr/bin/python3 build_stage01_package.py --ch01 /path/to/Stage01-ch01.png   # replace the Chapter 1 header and rebuild
(The final Ch1 header, design/stage01-new/banners/Stage01-ch01.png, is picked up automatically by the sync step.)

What it does, in order
  1. sync      copy the latest sources (texts, figures, Ch2 header) from the design folders into source/ (if they exist)
  2. texts     clean the chapter texts into texts/*.md (figure markers become [[figure:NN]])
  3. lint      long dashes, RATEENA in Latin, AR/EN figure order, number parity; writes LINT-REPORT.txt
  4. banners   PNG masters + JPG/WebP ladders for phone (taller crop) and tablet/desktop (full banner)
  5. figures   PNG masters + JPG/WebP ladders
  6. pages     stage01-chNN-{en,ar}.html reference pages, chapters.json, figures.json, manifest.json
  7. previews  phone / tablet / desktop PNG mocks via headless Chrome (skipped if Chrome is missing)
  8. zip       ../RATEENA-Stage01-Chapters-v1.zip (Ch1 header is included only if it exists)
"""
import argparse, html, json, re, shutil, subprocess, sys, zipfile
from pathlib import Path
from PIL import Image

PKG = Path(__file__).resolve().parent
DESIGN = PKG.parent                                  # /workspace/rateena/design
NEW = DESIGN / "stage01-new"
SRC = PKG / "source"
OUT_IMG = PKG / "images"

# ----------------------------------------------------------------------------- config
STAGE = {
    "number": "01", "of": 8,
    "name_en": "SPACE AND ROOM PROGRAMME",           # as baked in the Ch2 header
    "name_ar": "المساحات وبرنامج الغرف",               # from design/chapters-ar/Arabic-Chapter-Titles.txt (confirm)
    "of_en": "STAGE 01 OF 08", "of_ar": "الجزء 01 من 08",
}

CHAPTERS = [
    {"n": 1, "id": "ch01",
     "src_text": NEW / "Stage01-Ch01-FINAL-AR-EN-2026-12-08.txt", "text_kind": "combined",
     "title_full_en": "Chapter 1: Why Room Size Matters", "title_full_ar": "الفصل الأول: ليه حجم الغرفة مهم؟",
     "title_en": "Why Room Size Matters", "title_ar": "ليه حجم الغرفة مهم؟",
     "strip_en": "Why room size matters", "strip_ar": "ليه حجم الغرفة مهم",
     "banner_src": "Stage01-ch01.png"},
    {"n": 2, "id": "ch02",
     "src_text_en": NEW / "Stage01-Ch02-EN-2026-12-09.txt", "src_text_ar": NEW / "Stage01-Ch02-AR-2026-12-09.txt", "text_kind": "split",
     "title_full_en": "Chapter 2: The Room's Natural Resonance", "title_full_ar": "الفصل الثاني: الرنين الطبيعي للغرفة",
     "title_en": "The Room's Natural Resonance", "title_ar": "الرنين الطبيعي للغرفة",
     "strip_en": "Natural resonance", "strip_ar": "الرنين الطبيعي",
     "banner_src": "Stage01-ch02.png"},
]
CH02_BANNER_ORIGINAL = NEW / "banners" / "Stage01-ch02.png"
CH01_BANNER_ORIGINAL = NEW / "banners" / "Stage01-ch01.png"

FIG_DIR = NEW / "figures" / "final" / "fig0-series-numbered"
# figure id -> (source file as named in the chapter text, baked buttons)
# button rects are the measured boxes of the baked Hz buttons, in pixels of the 1600 x 900 PNG: (x1, y1, x2, y2)
_B1 = [(1496, 135, 1582, 221)]
_B4A = [(1496, 135, 1582, 221), (1496, 242, 1582, 328), (1496, 349, 1582, 436), (1496, 456, 1582, 543)]
_B4B = [(1496, 203, 1582, 289), (1496, 341, 1582, 428), (1496, 480, 1582, 566), (1496, 619, 1582, 705)]
FIGURES = {
    "01": dict(file="Ch2-Fig0-1.png", baked="Figure 0-1", tones=[], rects=[],
               alt_en="The empty room, 4 metres long, drawn as a side view between two walls.",
               alt_ar="الغرفة الفاضية، طولها 4 متر، مرسومة من الجنب بين جدارين."),
    "02": dict(file="Ch2-Fig0-2-with-button.png", baked="Figure 0-2", tones=[85.8], rects=_B1,
               alt_en="A bass player at the left wall and a wave 4 metres long, equal to the room length. Button: hear 85.8 Hz.",
               alt_ar="عازف بيز عند الجدار الأيسر وموجة طولها 4 متر تساوي طول الغرفة. زر: اسمع 85.8 هرتز."),
    "03": dict(file="Ch2-Fig0-3-with-button-dots.png", baked="Figure 0-3", tones=[85.8], rects=_B1,
               alt_en="The 4 metre wave and its reflection, with nodes (N) and antinodes (A) marked. Button: hear 85.8 Hz.",
               alt_ar="موجة الـ4 متر وانعكاسها، مع علامات النقاط N وA. زر: اسمع 85.8 هرتز."),
    "03B": dict(file="Ch2-Fig0-3B-with-button-dots.png", baked="Figure 0-3B", tones=[128.6], rects=_B1,
                alt_en="A wave 2.67 metres long, one and a half waves across the room, with its reflection. Button: hear 128.6 Hz.",
                alt_ar="موجة طولها 2.67 متر، موجة ونصف بين الجدارين، مع انعكاسها. زر: اسمع 128.6 هرتز."),
    "04": dict(file="Ch2-Fig0-4-with-button.png", baked="Figure 0-4", tones=[42.9], rects=_B1,
               alt_en="A wave 8 metres long, twice the room length, so the room holds half of it. Button: hear 42.9 Hz.",
               alt_ar="موجة طولها 8 متر، ضعف طول الغرفة، فالغرفة تسع نصفها. زر: اسمع 42.9 هرتز."),
    "05": dict(file="Ch2-Fig0-5-with-button-dots.png", baked="Figure 0-5", tones=[42.9], rects=_B1,
               alt_en="The 8 metre wave and its reflection, with nodes and antinodes marked. Button: hear 42.9 Hz.",
               alt_ar="موجة الـ8 متر وانعكاسها، مع علامات النقاط. زر: اسمع 42.9 هرتز."),
    "06": dict(file="Ch2-Fig0-6-clean-with-buttons.png", baked="Figure 0-6", tones=[42.9, 85.8, 128.6, 171.5], rects=_B4A,
               alt_en="The first four room modes in a 4 metre room, outgoing waves only: 42.9, 85.8, 128.6 and 171.5 Hz. Four buttons.",
               alt_ar="أول أربعة أنماط رنين في غرفة طولها 4 متر، الموجات الصادرة فقط: 42.9 و85.8 و128.6 و171.5 هرتز. أربعة أزرار."),
    "07": dict(file="Ch2-Fig0-7-v7-human-outside.png", baked="Figure 0-7", tones=[42.9, 85.8, 128.6, 171.5], rects=_B4B,
               alt_en="The first four room modes with their reflections, nodes and antinodes marked, with a 1.75 metre person outside the left wall for scale. Four buttons.",
               alt_ar="أول أربعة أنماط رنين مع انعكاساتها وعلامات النقاط، وشخص طوله 1.75 متر خارج الجدار الأيسر للمقارنة. أربعة أزرار."),
    "08": dict(file="Ch2-Fig0-8-v3-human-outside.png", baked="Figure 0-8", tones=[14.2917, 28.5833, 42.875, 57.1667], rects=_B4B,
               alt_en="The same four room modes in a 12 metre room: 14.3, 28.6, 42.9 and 57.2 Hz, with a person outside the left wall for scale. Four buttons.",
               alt_ar="نفس أنماط الرنين الأربعة في غرفة طولها 12 متر: 14.3 و28.6 و42.9 و57.2 هرتز، وشخص خارج الجدار الأيسر للمقارنة. أربعة أزرار."),
}
TONE_LABELS = {14.2917: "14.3", 28.5833: "28.6", 42.875: "42.9", 57.1667: "57.2"}
TONE = dict(wave="sine", duration_s=2.0, fade_ms=50, level=0.5, sample_rate=48000)

# banner ladders (CSS px widths; the browser picks by DPR through w descriptors)
BANNER_FULL_W = [360, 390, 412, 430, 540, 640, 720, 768, 834, 1024, 1112, 1194, 1280, 1366, 1440, 1536, 1668, 1920, 2048, 2206, 2560]
FIG_W = [480, 640, 800, 960, 1200, 1600]
JPG_Q, WEBP_Q = 86, 82
FIG_JPG_Q, FIG_WEBP_Q = 90, 90

FIG_SIZES = "(max-width:599px) calc(100vw - 32px), (max-width:767px) min(calc(100vw - 80px), 960px), min(74vw, 960px)"
LAT_FLAGS = {}

# ----------------------------------------------------------------------------- helpers
def log(*a): print(*a, flush=True)

def copy_if_newer(src: Path, dst: Path):
    if src.exists() and (not dst.exists() or src.stat().st_mtime > dst.stat().st_mtime or src.stat().st_size != dst.stat().st_size):
        dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, dst); return True
    return False

# ----------------------------------------------------------------------------- 1. sync
def sync():
    for ch in CHAPTERS:
        for k in ("src_text", "src_text_en", "src_text_ar"):
            if k in ch: copy_if_newer(ch[k], SRC / "texts-original" / ch[k].name)
    for f in FIGURES.values():
        copy_if_newer(FIG_DIR / f["file"], SRC / "figures" / f["file"])
    copy_if_newer(CH02_BANNER_ORIGINAL, SRC / "banners" / "Stage01-ch02.png")
    copy_if_newer(CH01_BANNER_ORIGINAL, SRC / "banners" / "Stage01-ch01.png")

def supply_ch01(path: Path):
    dst = SRC / "banners" / "Stage01-ch01.png"
    im = Image.open(path); im.load()
    if dst.exists():
        shutil.copy2(dst, SRC / "banners" / "Stage01-ch01.previous.png")
    im.convert("RGB").save(dst, optimize=True)
    log(f"Ch1 header installed: {dst}  {im.size[0]}x{im.size[1]}")
# ----------------------------------------------------------------------------- 2. texts
FIG_MARK = re.compile(r"^\[Figure ([0-9]+B?): ([^\]]+)\]\s*$")

def strip_title(line: str):
    return re.sub(r"^\**\s*(Chapter \d+|الفصل \S+):\s*", "", line.strip().strip("*").strip())

def clean_body(lines, lang):
    out = []
    for ln in lines:
        ln = ln.rstrip()
        m = FIG_MARK.match(ln)
        if m:
            fid, fname = m.groups()
            assert fid in FIGURES and FIGURES[fid]["file"] == fname, f"figure marker {fid}: {fname} does not match the figure map"
            ln = f"[[figure:{fid}]]"
        out.append(ln)
    txt = "\n".join(out)
    txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
    return txt

def parse_combined(path: Path):
    t = path.read_text(encoding="utf-8")
    ar_i = t.index("==================== ARABIC")
    en_i = t.index("==================== ENGLISH")
    ar_block = t[ar_i:en_i].split("\n", 1)[1]
    en_block = t[en_i:].split("\n", 1)[1]
    return ar_block.strip().splitlines(), en_block.strip().splitlines()

AR_DIGITS_WESTERN = True      # approved by Deeper 9 Dec 2026 05:51: Western digits, even in Arabic text

def build_texts():
    (PKG / "texts").mkdir(exist_ok=True)
    res = {}
    for ch in CHAPTERS:
        if ch["text_kind"] == "combined":
            p = SRC / "texts-original" / ch["src_text"].name
            ar_lines, en_lines = parse_combined(p)
        else:
            ar_lines = (SRC / "texts-original" / ch["src_text_ar"].name).read_text(encoding="utf-8").splitlines()
            en_lines = (SRC / "texts-original" / ch["src_text_en"].name).read_text(encoding="utf-8").splitlines()
        for lang, lines in (("en", en_lines), ("ar", ar_lines)):
            first = next(i for i, l in enumerate(lines) if l.strip())
            title_line = lines[first]
            got = strip_title(title_line)
            want = ch[f"title_{lang}"]
            assert got == want, f"{ch['id']} {lang} title mismatch: {got!r} vs {want!r}"
            body = clean_body(lines[first + 1:], lang)
            if lang == "ar" and AR_DIGITS_WESTERN: body = body.translate(AR_DIG)
            md = f"## {want}\n\n{body}\n"
            (PKG / "texts" / f"stage01-{ch['id']}-{lang}.md").write_text(md, encoding="utf-8")
            res[(ch["id"], lang)] = md
    return res

# ----------------------------------------------------------------------------- 3. lint
LONG_DASH = re.compile("[\u2012\u2013\u2014\u2015\u2212\u2e3a\u2e3b]")
SPACED_HYPHEN = re.compile(r"(?<=\S) +(?:-{1,2}|\u2010|\u2011) +(?=\S)")
AR_DIG = str.maketrans("\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669\u066b", "0123456789.")

def figs_in(md): return re.findall(r"\[\[figure:([0-9]+B?)\]\]", md)
def refs_in(md): return re.findall(r"\(Figure ([0-9]+B?)\)", md)
def nums_in(s): return re.findall(r"\d+(?:\.\d+)?", s.translate(AR_DIG))

def lint(texts, extra_files):
    rep, errors = [], 0
    def say(s): rep.append(s)
    say("RATEENA SOUND | Stage 01 package lint report"); say("")
    for (cid, lang), md in sorted(texts.items()):
        name = f"{cid}-{lang}"
        for i, ln in enumerate(md.splitlines(), 1):
            if LONG_DASH.search(ln): say(f"ERROR {name}:{i} long dash: {ln[:80]}"); errors += 1
            if SPACED_HYPHEN.search(ln): say(f"ERROR {name}:{i} spaced hyphen used as a dash: {ln[:80]}"); errors += 1
            if re.search("رتينة|راتينا|ريتينا|راتينه", ln): say(f"ERROR {name}:{i} RATEENA transliterated"); errors += 1
            for m in re.finditer(r"rateena", ln, re.I):
                if m.group(0) != "RATEENA": say(f"ERROR {name}:{i} RATEENA not upper case Latin: {m.group(0)}"); errors += 1
        say(f"{name}: {len(md.splitlines())} lines, {len(figs_in(md))} figure placements, {len(refs_in(md))} inline (Figure NN) references")
    for p in extra_files:
        t = Path(p).read_text(encoding="utf-8")
        for i, ln in enumerate(t.splitlines(), 1):
            if LONG_DASH.search(ln) or SPACED_HYPHEN.search(ln):
                say(f"ERROR {Path(p).name}:{i} dash: {ln[:80]}"); errors += 1
    say("")
    for ch in CHAPTERS:
        cid = ch["id"]; en, ar = texts[(cid, "en")], texts[(cid, "ar")]
        fe, fa, re_, ra = figs_in(en), figs_in(ar), refs_in(en), refs_in(ar)
        if fe == fa: say(f"OK   {cid}: figure placement order identical in EN and AR: {fe or 'none'}")
        else: say(f"ERROR {cid}: figure order differs. EN {fe} AR {fa}"); errors += 1
        if re_ == ra: say(f"OK   {cid}: inline (Figure NN) references identical in EN and AR: {re_ or 'none'}")
        else: say(f"ERROR {cid}: inline refs differ. EN {re_} AR {ra}"); errors += 1
        if cid == "ch02":
            uniq = sorted(set(fe), key=lambda s: (int(re.sub(r'B','',s)), s))
            say(f"INFO {cid}: {len(fe)} placements of {len(uniq)} unique figures: {', '.join(fe)}")
        pe = [p for p in re.split(r"\n\s*\n", en.split("\n", 2)[2]) if p.strip() and not p.startswith("[[figure")]
        pa = [p for p in re.split(r"\n\s*\n", ar.split("\n", 2)[2]) if p.strip() and not p.startswith("[[figure")]
        say(f"INFO {cid}: paragraph blocks EN {len(pe)} / AR {len(pa)}" + ("" if len(pe) == len(pa) else "  <-- DIFFERENT, check"))
        if cid == "ch02" and len(pe) == len(pa):
            for i, (a, b) in enumerate(zip(pe, pa), 1):
                na, nb = nums_in(a), nums_in(b)
                if sorted(set(na)) != sorted(set(nb)):
                    only_en = sorted(set(na) - set(nb)); only_ar = sorted(set(nb) - set(na))
                    say(f"INFO {cid}: block {i} numbers differ (EN only {only_en}, AR only {only_ar}): wording difference, not necessarily an error")
    for key in (("ch01", "ar"), ("ch02", "ar")):
        ed = len(re.findall("[\u0660-\u0669\u066b]", texts[key]))
        if ed: say(f"ERROR {key[0]}-ar: {ed} Eastern Arabic-Indic digits / decimal marks left (should be Western digits)"); errors += 1
        else: say(f"OK   {key[0]}-ar: Western digits only")
    # bold / list parity for ch01 (AR has a bold phrase, EN does not)
    be, ba = len(re.findall(r"\*\*", texts[("ch01", "en")])), len(re.findall(r"\*\*", texts[("ch01", "ar")]))
    if be != ba: say(f"NOTE ch01: bold markers EN {be} vs AR {ba} (the Arabic text bolds 'حجم الهواء وكثافة الهدوء', the English does not). Kept verbatim.")
    say("")
    say("Figure files:")
    for fid, f in FIGURES.items():
        ok = (SRC / "figures" / f["file"]).exists()
        say(f"  {'OK  ' if ok else 'MISSING'} Figure {fid}: {f['file']}")
        if not ok: errors += 1
    say("")
    say(f"RESULT: {errors} error(s)")
    (PKG / "LINT-REPORT.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")
    log("\n".join(rep[-12:]))
    return errors

# ----------------------------------------------------------------------------- 4/5. images
def save_set(im: Image.Image, base: Path, jpg_q, webp_q, exts=("jpg", "webp")):
    if "jpg" in exts:
        im.convert("RGB").save(base.with_suffix(".jpg"), "JPEG", quality=jpg_q, progressive=True, optimize=True, subsampling=0 if jpg_q >= 90 else 2)
    if "webp" in exts:
        im.convert("RGB").save(base.with_suffix(".webp"), "WEBP", quality=webp_q, method=6)

def resize(im, w):
    h = round(im.height * w / im.width)
    return im.resize((w, h), Image.LANCZOS)

def build_banners(manifest, crops=None):
    """Full banner at its NATIVE ratio for every display class. No cropping, no padding."""
    for ch in CHAPTERS:
        src = SRC / "banners" / ch["banner_src"]
        d = OUT_IMG / "banners" / ch["id"]
        if not src.exists():
            log(f"  {ch['id']}: header NOT supplied yet, skipping banner exports (slot: {src})")
            manifest["banners"][ch["id"]] = {"status": "TO BE SUPPLIED", "slot": str(src.relative_to(PKG))}
            continue
        if d.exists(): shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)
        im = Image.open(src).convert("RGB"); W, H = im.size
        cid = ch["id"]; ent = {"status": "ok", "original_size": [W, H], "original_ratio": round(W / H, 4),
                               "source_size": [W, H], "full": []}
        im.save(d / f"stage01-{cid}-banner-full.png", optimize=True)     # lossless master, native size
        for w in BANNER_FULL_W:
            t = resize(im, w); save_set(t, d / f"stage01-{cid}-banner-{w}", JPG_Q, WEBP_Q)
            ent["full"].append({"w": w, "h": t.height, "upscaled": w > W})
        manifest["banners"][cid] = ent
        log(f"  {cid}: banner exports done at native ratio {W}x{H}")

HEADER_STRIP_H = 120     # rows 0..119 hold the baked "Chapter 2 | Figure placeholder" title and subline (text ends at y 99 on every figure); the art starts at y 133

def clean_header(orig):
    im = orig.copy()
    # background colour = most common colour in the strip
    from collections import Counter
    strip = orig.crop((0, 0, orig.width, HEADER_STRIP_H))
    bg = Counter(list(strip.get_flattened_data()) if hasattr(strip,"get_flattened_data") else list(strip.getdata())).most_common(1)[0][0]
    im.paste(Image.new("RGB", strip.size, bg), (0, 0))
    return im

def diff_box(a, b):
    from PIL import ImageChops
    bb = ImageChops.difference(a, b).getbbox()
    return list(bb) if bb else None

def build_figures(manifest):
    d = OUT_IMG / "figures"
    if d.exists(): shutil.rmtree(d)
    d.mkdir(parents=True, exist_ok=True)
    for fid, f in FIGURES.items():
        src = SRC / "figures" / f["file"]
        orig = Image.open(src).convert("RGB")
        im = clean_header(orig)                                   # removes the baked placeholder header, nothing else changes
        im.save(d / f"stage01-ch02-fig{fid}.png", optimize=True)  # lossless PNG master, 1600 x 900
        for w in FIG_W:
            t = im if w == im.width else resize(im, w)
            save_set(t, d / f"stage01-ch02-fig{fid}-{w}", FIG_JPG_Q, FIG_WEBP_Q)
        diff = diff_box(orig, im)
        manifest["figures"][fid] = {"source": f["file"], "size": list(im.size), "widths": FIG_W,
                                    "placeholder_header_removed": True, "changed_box_px": diff}
    log(f"  figures: {len(FIGURES)} figures x {len(FIG_W)} widths x jpg+webp")

# ----------------------------------------------------------------------------- 6. pages
LAT = re.compile(r"[A-Za-z](?:[A-Za-z0-9'&/\-]|,? (?=[A-Za-z0-9])|: (?=[A-Za-z]))*")
def ltr(s): return LAT.sub(lambda m: f'<span dir="ltr">{m.group(0)}</span>', s)

def inline(s, ar):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    if ar:
        parts = re.split(r"(<[^>]+>)", s)
        s = "".join(p if p.startswith("<") else ltr(p) for p in parts)
    return s

def fig_html(fid, lang):
    f = FIGURES[fid]; base = f"images/figures/stage01-ch02-fig{fid}"
    ss = lambda ext: ", ".join(f"{base}-{w}.{ext} {w}w" for w in FIG_W)
    alt = html.escape(f[f"alt_{lang}"])
    hot = ""
    for hz, (x1, y1, x2, y2) in zip(f["tones"], f["rects"]):
        lab = TONE_LABELS.get(hz, f"{hz:g}")
        hot += (f'<button type="button" class="hot" data-hz="{hz}" aria-pressed="false" '
                f'aria-label="{"Hear" if lang == "en" else "اسمع"} {lab} Hz" '
                f'style="left:{x1/16:.3f}%;top:{y1/9:.3f}%;width:{(x2-x1)/16:.3f}%;height:{(y2-y1)/9:.3f}%"></button>')
    return (f'<figure class="fig" data-fig="{fid}" data-master="{base}.png"><picture><source type="image/webp" srcset="{ss("webp")}" sizes="{FIG_SIZES}">'
            f'<img src="{base}-960.jpg" srcset="{ss("jpg")}" sizes="{FIG_SIZES}" width="1600" height="900" loading="lazy" alt="{alt}"></picture>{hot}</figure>')

def md2html(md, lang):
    ar = lang == "ar"; out, para, lst = [], [], []
    def fp():
        nonlocal para
        for i, ln in enumerate(para):
            cls = "lead" if re.fullmatch(r"\*\*.+\*\*", ln) else ""
            out.append(f'<p{" class=lead" if cls else ""}>{inline(ln, ar)}</p>')
        para = []
    def fl():
        nonlocal lst
        if lst: out.append("<ul>" + "".join(f"<li>{inline(i, ar)}</li>" for i in lst) + "</ul>")
        lst = []
    for raw in md.splitlines():
        ln = raw.strip()
        if raw.startswith("## "): continue
        if not ln: fp(); fl(); continue
        m = re.fullmatch(r"\[\[figure:([0-9]+B?)\]\]", ln)
        if m: fp(); fl(); out.append(fig_html(m.group(1), lang)); continue
        if ln.startswith("- "): fp(); lst.append(ln[2:]); continue
        fl(); para.append(ln)
    fp(); fl()
    res = "".join(out)
    if ar:   # keep "(Figure NN)" as one LTR unit so its brackets do not jump to the other side of the line in RTL
        res = re.sub(r"\((<span dir=\"ltr\">Figure [0-9]+B?</span>)\)", r'<span dir="ltr">(\1)</span>', res)
    return res

CSS_ADD = """
/* ---- Stage 01 additions on top of the Stage 00 base CSS ---- */
/* Whole page scrolls: top bar and bottom strip are fixed; the middle row (.page) scrolls: banner, stage/chapter label, pin bar, card. */
.app{grid-template-rows:auto 1fr auto}
.page{min-height:0;overflow-y:auto;overflow-x:hidden;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;scrollbar-width:none;position:relative}
.page::-webkit-scrollbar{display:none}
.banner{background:#000;display:flex;justify-content:center;overflow:hidden}
.banner img{display:block;width:100%;height:auto;max-width:100%;max-height:none;object-fit:contain}   /* full banner, full width, native ratio, never cropped */
.banner.missing{min-height:168px;align-items:center;font-size:11px;letter-spacing:.3em;background:#F8E8D0;color:#8A7558;text-align:center;padding:24px}
/* stage and chapter label block on black, directly under the header */
.stagelabel{display:flex;align-items:center;gap:clamp(14px,1.6vw,24px);background:#000;color:var(--gold);padding:clamp(12px,1.4vw,22px) clamp(22px,9vw,173px)}
.stagelabel .n{font-weight:200;font-size:clamp(30px,2.6vw,46px);line-height:1;flex:none}
.stagelabel .col{display:flex;flex-direction:column;gap:3px;min-width:0}
.stagelabel .st{font-size:clamp(10px,.8vw,13px);letter-spacing:.3em;font-weight:500;line-height:1.4}
.stagelabel .ch{font-size:clamp(9px,.7vw,11px);letter-spacing:.32em;font-weight:400;opacity:.7;line-height:1.4;margin-top:4px}
.stagelabel .ct{font-size:clamp(14px,1.2vw,19px);font-weight:400;letter-spacing:.06em;line-height:1.3}
[dir=rtl] .stagelabel .st,[dir=rtl] .stagelabel .ch,[dir=rtl] .stagelabel .ct{letter-spacing:0;font-family:Naskh,Montserrat,serif}
[dir=rtl] .stagelabel .st{font-size:clamp(13px,1vw,16px)}
[dir=rtl] .stagelabel .ch{font-size:clamp(12px,.9vw,14px)}
[dir=rtl] .stagelabel .ct{font-size:clamp(15px,1.25vw,20px)}
[dir=rtl] .stagelabel .n{font-family:Montserrat,sans-serif}
/* compact pinned chapter title: sticky, zero height in flow, slides down into view when the label block has left the top */
.pin{position:sticky;top:0;height:0;z-index:6;pointer-events:none}
.pinbar{position:absolute;left:0;right:0;top:0;height:46px;display:flex;align-items:center;justify-content:center;gap:10px;background:#000;color:var(--gold);
  border-bottom:1px solid var(--line);font-size:10px;font-weight:500;letter-spacing:.14em;text-transform:uppercase;white-space:nowrap;overflow:hidden;padding:0 14px;text-overflow:ellipsis;
  transform:translateY(-100%);opacity:0;transition:transform .32s cubic-bezier(.2,.7,.2,1),opacity .26s ease}
.pin.on .pinbar{transform:translateY(0);opacity:1}
.pinbar .sep{opacity:.6}
[dir=rtl] .pinbar{letter-spacing:0;text-transform:none;font-family:Naskh,Montserrat,serif;font-size:15px}
@media (prefers-reduced-motion:reduce){.pinbar{transition:none}}
/* card: no longer scrolls internally; it grows with its content */
.cardwrap{min-height:0;padding:0 clamp(16px,9vw,173px) clamp(16px,1.6vw,26px)}
.card{height:auto;overflow:visible}
.card>.scroll{height:auto;overflow:visible}
.card::after{display:none}
.card p.lead{margin-bottom:6px}
.fig{position:relative;display:block;margin:6px calc(-1 * clamp(24px,4vw,80px) + 8px) 22px;border-radius:10px;overflow:hidden;background:#000;cursor:zoom-in;max-width:960px}
@media (min-width:768px){.fig{margin-inline:0}}
.fig img{display:block;width:100%;height:auto}
.fig .hot{position:absolute;border:0;border-radius:6%;background:rgba(194,173,144,0);padding:0;cursor:pointer}
.fig .hot:hover{background:rgba(194,173,144,.14)}
.fig .hot.on{background:rgba(194,173,144,.38)}
.fig .hot:focus-visible{outline:2px solid #C2AD90;outline-offset:2px}
dialog.zoom{border:0;padding:0;margin:0;max-width:none;max-height:none;width:100vw;height:100vh;background:#000;color:#C2AD90}
dialog.zoom::backdrop{background:#000}
dialog.zoom .zin{overflow:auto;width:100%;height:100%;-webkit-overflow-scrolling:touch;display:flex;align-items:center}
dialog.zoom .fig{width:clamp(1000px,100vw,1600px);max-width:none;margin:0;border-radius:0;cursor:default;flex:none}
dialog.zoom .x{position:fixed;top:14px;inset-inline-end:16px;z-index:2;background:#000;color:#C2AD90;border:1px solid #C2AD90;border-radius:20px;padding:8px 16px;font:500 11px Montserrat,sans-serif;letter-spacing:.2em}
.card p,.card li{overflow-wrap:break-word}
"""

JS = r"""
(function(){
  var strip=document.querySelector(".strip"),on=strip&&strip.querySelector(".on");
  if(on)on.scrollIntoView({inline:"center",block:"nearest"});
  var card=document.querySelector(".card"),sc=document.querySelector(".page");   /* the whole page scrolls */
  if(card){card.style.opacity="0";requestAnimationFrame(function(){requestAnimationFrame(function(){card.style.opacity="1";});});}
  var m=location.hash.match(/fig=(\w+)/);                       /* preview helper: #fig=03 scrolls to that figure */
  if(m&&sc){var f=sc.querySelector('.fig[data-fig="'+m[1]+'"]');if(f)sc.scrollTop=f.offsetTop-110;}
  var m2=location.hash.match(/scroll=(\d+)/);if(m2&&sc)sc.scrollTop=+m2[1];
  /* compact pinned chapter title: show it once the stage/chapter label block has scrolled out of the top of .page */
  var page=document.querySelector(".page"),label=document.querySelector(".stagelabel"),pin=document.querySelector(".pin");
  if(page&&label&&pin&&"IntersectionObserver" in window){
    new IntersectionObserver(function(es){pin.classList.toggle("on",!es[0].isIntersecting);},{root:page,threshold:0}).observe(label);
  }else if(page&&label&&pin){
    page.addEventListener("scroll",function(){pin.classList.toggle("on",page.scrollTop>label.offsetTop+label.offsetHeight);},{passive:true});
  }
  function go(href){if(!href)return;var here=location.pathname.split("/").pop();if(href===here)return;
    var reduce=window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if(reduce||!card){location.href=href;return;}card.style.opacity="0";setTimeout(function(){location.href=href;},280);}
  document.querySelectorAll(".strip a, .lang a").forEach(function(a){a.addEventListener("click",function(ev){
    var h=a.getAttribute("href");if(!h)return;ev.preventDefault();go(h);});});
  /* tone buttons: pure sine, 2.0 s, 50 ms fades, level 0.5, 48 kHz (same as the approved interactive prototypes) */
  var ctx=null,cur=null;
  function stop(){if(!cur)return;var t=ctx.currentTime,g=cur.g;g.gain.cancelScheduledValues(t);g.gain.setValueAtTime(g.gain.value,t);
    g.gain.linearRampToValueAtTime(0,t+.05);try{cur.o.stop(t+.06);}catch(e){}
    cur.b.classList.remove("on");cur.b.setAttribute("aria-pressed","false");cur=null;}
  function play(hz,b){if(!ctx){var AC=window.AudioContext||window.webkitAudioContext;try{ctx=new AC({sampleRate:48000});}catch(e){ctx=new AC();}}
    ctx.resume();var t=ctx.currentTime,o=ctx.createOscillator(),g=ctx.createGain();o.type="sine";o.frequency.value=hz;
    g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.5,t+.05);g.gain.setValueAtTime(.5,t+1.95);g.gain.linearRampToValueAtTime(0,t+2);
    o.connect(g).connect(ctx.destination);o.start(t);o.stop(t+2);cur={o:o,g:g,b:b};
    o.onended=function(){if(cur&&cur.o===o)stop();};b.classList.add("on");b.setAttribute("aria-pressed","true");}
  document.addEventListener("click",function(ev){
    var b=ev.target.closest&&ev.target.closest(".hot");
    if(b){ev.stopPropagation();var same=cur&&cur.b===b;stop();if(!same)play(parseFloat(b.dataset.hz),b);return;}
    var f=ev.target.closest&&ev.target.closest(".card .fig");
    if(f){                                                   /* tap or click to zoom: always opens the lossless full-resolution master */
      var d=document.getElementById("zoom"),c=f.cloneNode(true),im=c.querySelector("img");
      c.querySelectorAll("source").forEach(function(x){x.remove();});
      im.removeAttribute("srcset");im.removeAttribute("sizes");im.src=f.dataset.master;im.loading="eager";
      d.querySelector(".zin").innerHTML="";d.querySelector(".zin").appendChild(c);d.showModal();}
  });
  var z=document.getElementById("zoom");if(z)z.querySelector(".x").addEventListener("click",function(){stop();z.close();});
})();
"""

def banner_html(ch, rtl):
    cid = ch["id"]; ent = MANIFEST["banners"].get(cid, {})
    if ent.get("status") != "ok":
        return f'<div class="banner missing" data-chapter="{ch["n"]:02d}">CHAPTER {ch["n"]:02d} HEADER TO BE SUPPLIED</div>'
    alt = html.escape(f"RATEENA SOUND, Stage 01, Chapter {ch['n']:02d}, {ch['title_en']}")
    b = f"images/banners/{cid}/stage01-{cid}-banner"
    W, H = ent["source_size"]
    srcs = ""
    for ext in ("webp", "jpg"):
        mime = "webp" if ext == "webp" else "jpeg"
        ss = ", ".join(f"{b}-{e['w']}.{ext} {e['w']}w" for e in ent["full"])
        srcs += f'<source type="image/{mime}" srcset="{ss}" sizes="100vw">'
    return (f'<div class="banner" data-chapter="{ch["n"]:02d}"><picture>{srcs}'
            f'<img src="{b}-780.jpg" width="{W}" height="{H}" alt="{alt}"></picture></div>')

def page(ch, lang, md):
    rtl = lang == "ar"; other = "en" if rtl else "ar"
    n = ch["n"]; title = ch[f"title_{lang}"]
    css = (PKG / "templates/stage00-base.css").read_text(encoding="utf-8") + CSS_ADD
    strip = "".join(
        f'<a class="{"on" if c["n"] == n else ""}" href="stage01-{c["id"]}-{lang}.html"><i>{c["n"]:02d}</i><span>{html.escape(c[f"strip_{lang}"])}</span></a>'
        for c in CHAPTERS)
    back = "رجوع" if rtl else "BACK"
    langsw = (f'<a class="off" href="stage01-{ch["id"]}-en.html">EN</a><i></i><a class="ar on">عربي</a>' if rtl
              else f'<a class="on">EN</a><i></i><a class="ar off" href="stage01-{ch["id"]}-ar.html">عربي</a>')
    kicker = f"الفصل {n:02d}" if rtl else f"CHAPTER {n:02d}"
    meta = ("الفصول" if rtl else "CHAPTERS", f"{n:02d} / {len(CHAPTERS):02d}")
    body = md2html(md, lang)
    close = "إغلاق" if rtl else "CLOSE"
    return f"""<!doctype html><html lang="{lang}" dir="{'rtl' if rtl else 'ltr'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>{html.escape(title)} | RATEENA SOUND</title><style>
{css}</style></head><body><div class="app">
<header><span class="back"><svg viewBox="0 0 10 10"><path d="M7 1 3 5l4 4" fill="none" stroke="#C2AD90" stroke-width="1.2"/></svg>{back}</span><span class="lang">{langsw}</span><img class="logo" src="rateena-logo.svg" alt="RATEENA SOUND"></header>
<div class="page">
{banner_html(ch, rtl)}
<div class="stagelabel"><span class="n">{STAGE["number"]}</span><span class="col"><span class="st">{html.escape(STAGE["name_ar" if rtl else "name_en"])}</span><span class="ch">{kicker}</span><span class="ct">{html.escape(title.upper() if not rtl else title)}</span></span></div>
<div class="pin" aria-hidden="true"><div class="pinbar"><span>{kicker}</span><span class="sep">·</span><span>{html.escape(title.upper() if not rtl else title)}</span></div></div>
<div class="cardwrap"><article class="card"><div class="scroll"><p class="kicker">{kicker}</p><h2>{html.escape(title)}</h2><div class="rule"></div>{body}</div></article></div>
</div>
<nav><div class="meta"><span>{meta[0]}</span><span>{meta[1]}</span></div><div class="strip">{strip}</div></nav></div>
<dialog class="zoom" id="zoom"><button type="button" class="x">{close}</button><div class="zin"></div></dialog>
<script>{JS}</script></body></html>
"""

def build_pages(texts):
    for ch in CHAPTERS:
        for lang in ("en", "ar"):
            (PKG / f"stage01-{ch['id']}-{lang}.html").write_text(page(ch, lang, texts[(ch["id"], lang)]), encoding="utf-8")
    meta = {"stage": STAGE, "chapters": [
        {k: (str(v.relative_to(PKG)) if False else v) for k, v in ch.items() if not k.startswith("src_text")} |
        {"text_en": f"texts/stage01-{ch['id']}-en.md", "text_ar": f"texts/stage01-{ch['id']}-ar.md",
         "figures": figs_in(texts[(ch['id'], 'en')]),
         "banner_exports": f"images/banners/{ch['id']}/" if MANIFEST["banners"][ch["id"]].get("status") == "ok" else "TO BE SUPPLIED"}
        for ch in CHAPTERS]}
    (PKG / "chapters.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    figs = {}
    for fid, f in FIGURES.items():
        figs[fid] = {"source_file": f["file"], "baked_caption": f["baked"], "master": f"images/figures/stage01-ch02-fig{fid}.png",
                     "web": f"images/figures/stage01-ch02-fig{fid}-{{w}}.{{jpg|webp}}", "widths": FIG_W,
                     "alt_en": f["alt_en"], "alt_ar": f["alt_ar"],
                     "tone_buttons": [{"hz": hz, "label": TONE_LABELS.get(hz, f"{hz:g}"), "rect_px_1600x900": list(r),
                                       "rect_pct": [round(r[0]/16, 3), round(r[1]/9, 3), round((r[2]-r[0])/16, 3), round((r[3]-r[1])/9, 3)]}
                                      for hz, r in zip(f["tones"], f["rects"])]}
    seq = figs_in(texts[("ch02", "en")])
    out = {"tone_spec": TONE, "ch02_sequence": seq, "ch01_sequence": figs_in(texts[("ch01", "en")]), "figures": figs}
    (PKG / "figures.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

# ----------------------------------------------------------------------------- 7. previews
CHROME = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
PREVIEWS = [  # name, page, w, h, dpr, hash
    ("Stage01-Ch02-phone390-en-top", "stage01-ch02-en.html", 390, 844, 2, ""),
    ("Stage01-Ch02-phone390-en-scrolled-pinned-title", "stage01-ch02-en.html", 390, 844, 2, "#scroll=150"),
    ("Stage01-Ch02-phone390-ar-fig03-scrolled", "stage01-ch02-ar.html", 390, 844, 2, "#fig=03"),
]
def build_previews():
    if not CHROME:
        log("  Chrome not found, previews skipped"); return []
    d = PKG / "previews"; d.mkdir(exist_ok=True)
    for old in d.glob("*.png"): old.unlink()
    done = []
    for name, pg, w, h, dpr, hsh in PREVIEWS:
        out = d / f"{name}.png"
        r = subprocess.run([CHROME, "--headless=new", "--no-sandbox", "--hide-scrollbars", "--allow-file-access-from-files", "--force-prefers-reduced-motion",   # headless freezes CSS transitions, so render the end state
                            f"--force-device-scale-factor={dpr}", f"--window-size={w},{h}", "--virtual-time-budget=4000",
                            f"--screenshot={out}", f"file://{PKG / pg}{hsh}"], capture_output=True, text=True, timeout=120)
        if out.exists(): done.append(out.name)
        else: log("  preview failed:", name, r.stderr[-200:])
    log(f"  previews: {len(done)} images in previews/")
    return done

# ----------------------------------------------------------------------------- 8. zip
def build_zip():
    z = DESIGN / "RATEENA-Stage01-Chapters-v1.zip"
    skip_dirs = {"__pycache__"}
    n = 0
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for p in sorted(PKG.rglob("*")):
            if p.is_dir() or any(s in p.parts for s in skip_dirs): continue
            if p.name.endswith(".previous.png"): continue
            zf.write(p, Path("RATEENA-Stage01-Chapters-v1") / p.relative_to(PKG)); n += 1
    log(f"  zip: {z}  {n} files  {z.stat().st_size/1e6:.1f} MB  (Ch1 header {'INCLUDED' if (SRC/'banners'/'Stage01-ch01.png').exists() else 'not included, not supplied yet'})")
    return z

# ----------------------------------------------------------------------------- main
MANIFEST = {"banners": {}, "figures": {}}

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ch01", help="path to the Chapter 1 header PNG; installs it as source/banners/Stage01-ch01.png")
    ap.add_argument("--ar-digits", choices=["verbatim", "western"], default="western", help="western converts the Arabic text digits and decimal mark to 0-9 and '.'")
    ap.add_argument("--no-previews", action="store_true"); ap.add_argument("--no-zip", action="store_true")
    ap.add_argument("--skip-images", action="store_true", help="texts and pages only")
    a = ap.parse_args()
    log("1/8 sync"); sync()
    if a.ch01: supply_ch01(Path(a.ch01).expanduser())
    log("2/8 texts"); texts = build_texts()
    log("3/8 lint"); errs = lint(texts, [PKG / "PROMPT-for-Grok-App-Builder.md", PKG / "RESPONSIVE-SPEC.md", PKG / "README.md"] if all((PKG / n).exists() for n in ("PROMPT-for-Grok-App-Builder.md", "RESPONSIVE-SPEC.md", "README.md")) else [])
    if errs: sys.exit(f"lint failed with {errs} error(s), see LINT-REPORT.txt")
    if not a.skip_images:
        log("4/8 banners"); build_banners(MANIFEST)
        log("5/8 figures"); build_figures(MANIFEST)
    else:
        MANIFEST.update(json.loads((PKG / "manifest.json").read_text()))
    log("6/8 pages"); build_pages(texts)
    if not a.skip_images:
        (PKG / "manifest.json").write_text(json.dumps(MANIFEST, indent=2), encoding="utf-8")
    pv = [] if a.no_previews else (log("7/8 previews") or build_previews())
    if not a.no_zip: log("8/8 zip"); build_zip()
    log("done")

if __name__ == "__main__":
    main()
