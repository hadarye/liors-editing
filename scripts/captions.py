#!/usr/bin/env python3
"""Word-by-word captions in one of Lior's caption styles (styles/captions.md), as edit ops for capcut_project.py.

Words come from the transcript (scripts/transcribe.py output, source time) and are placed on the timeline
through the project's main-track clips, so they follow her cuts. Spelling comes from the script when given.

Usage:
  captions.py "<Project Name>" --transcript C0172.json [--script script.txt] --style pop-highlight \
      [--color "#8FD3F7"] -o captions_ops.json [--mockup DIR]

  --style    pop-highlight  (newest word in colour; default colour green #B2DE8C)
             white-build    (all white)
  --color    highlight colour for pop-highlight
  --mockup   also write a few PNG stills of the captions over the footage, to check the look
Then: capcut_project.py edit "<Project Name>" captions_ops.json  (after Lior quits CapCut).
The ops start with remove_text, so re-running replaces earlier captions instead of stacking them.
"""
import argparse, difflib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from capcut_common import DEFAULT_ROOT, SEC  # noqa: E402

# Rubik Bold from CapCut's own font library (closest to Lior's caption font; chosen Dec 2026).
# If the file is missing (font not downloaded in CapCut yet), CapCut falls back to its default font.
FONT = os.path.expanduser("~/Movies/CapCut/User Data/Cache/effect/3912520/d9b01b0f3c2256a42fbf4ba926aaeeb8/Rubik-Bold.ttf")
STYLES = {
    # measured from Lior's videos: line 1 ~53% of the frame width, line 2 ~1.5x line 1, block centre ~68% down.
    # Sizes are CapCut text sizes (feedback Dec 2026: 6.5/9.5 was too small and thin).
    "pop-highlight": dict(color="#B2DE8C", base="#FFFFFF", size1=12.0, size2=18.0, y=-0.35, align="right",
                          shadow=dict(alpha=0.35, diffuse=0, distance=3, angle=-45), highlight=True, line_spacing=-0.08),
    "white-build": dict(color="#FFFFFF", base="#FFFFFF", size1=10.0, size2=15.0, y=-0.15, align="right",
                        shadow=dict(alpha=0.35, diffuse=0, distance=3, angle=-45), highlight=False, line_spacing=-0.08),
}
LINE1_MAX_CHARS, LINE2_MAX_CHARS = 18, 13   # (old char limits, kept for reference)
# Max line width, measured with the real font at 100 px for line 1 (line 2 is 1.5x bigger, so it counts 1.5x).
# Keeps the caption box narrow (feedback Dec 2026: the box was much wider than the captions).
MAX_LINE = 800
LINE2_SCALE = 1.5
LINE2_MAX_WORDS = 2
PAUSE_BREAK = 0.35        # a pause this long starts a new caption
HOLD_AFTER = 0.35         # keep the last caption up this long after the last word


BIDI = re.compile("[\u200e\u200f\u202a-\u202e\u2066-\u2069]")


def norm(w):
    return re.sub(r"[^\w]", "", BIDI.sub("", w))


def clean(w):
    return re.sub(r"[.,;:\"״׳'()\-–]", "", BIDI.sub("", w)).strip()


def load_words(path):
    out = []
    for seg in json.load(open(path)):
        for w in seg.get("words", []):
            out.append({"w": w["w"].strip(), "s": w["s"], "e": w["e"]})
    return out


def respell(words, script_path):
    """Take spelling (and ?/!) from the script. Run on the words of the edit (in timeline order), so the
    retakes and chatter in the raw file don't confuse the alignment. Small mismatched stretches (a misheard
    word, "יובי" for "UV") are replaced by the script words; long ones (ad-libs) keep what was said."""
    sw = open(script_path, encoding="utf-8").read().split()
    a, b = [norm(w["w"]) for w in words], [norm(x) for x in sw]
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag == "delete" or (tag == "replace" and max(i2 - i1, j2 - j1) > 3):
            out += words[i1:i2]          # said but not in the script (or too different): keep as said
            continue
        if tag == "insert":
            continue                     # in the script but not said: nothing to show
        src, dst = words[i1:i2], sw[j1:j2]
        for k, ww in enumerate(dst):
            if k < len(src):
                out.append({**src[k], "w": ww})
            else:
                out[-1] = {**out[-1], "w": out[-1]["w"] + " " + ww}
        if len(src) > len(dst):          # fewer script words: stretch the last one over the extra time
            out[-1] = {**out[-1], "e": src[-1]["e"]}
    return out


def timeline_words(draft, words, media_name):
    """Map source-time words to timeline time through main-track clips of this camera file."""
    mats = {m["id"]: m for m in draft["materials"].get("videos", [])}
    out = []
    for s in sorted(draft["tracks"][0]["segments"], key=lambda x: x["target_timerange"]["start"]):
        m = mats.get(s["material_id"], {})
        if os.path.basename(m.get("path", "")) != media_name:
            continue
        a, d = s["source_timerange"]["start"] / SEC, s["source_timerange"]["duration"] / SEC
        t0 = s["target_timerange"]["start"] / SEC
        first = True
        for w in words:
            mid = (w["s"] + w["e"]) / 2
            if a <= mid < a + d:
                out.append({"w": w["w"], "s": t0 + max(w["s"] - a, 0), "e": t0 + min(w["e"] - a, d),
                            "cut_before": first, "clip_end": t0 + d})
                first = False
    return out


def split_lines(ws):
    """Line 2 holds the last word or two (bigger), line 1 the rest. None if it doesn't fit."""
    F = _font()
    txt = lambda xs: " ".join(clean(x["w"]) for x in xs)
    if len(ws) == 1:
        return (ws, [])          # a single word always fits (the box grows only if it is very long)
    for n2 in ([2, 1] if len(ws) >= 4 else [1]):
        l1, l2 = ws[:-n2], ws[-n2:]
        if F.getlength(txt(l1)) <= MAX_LINE and F.getlength(txt(l2)) * LINE2_SCALE <= MAX_LINE:
            return l1, l2
    return None


# words that lean on the next word: never end a caption or a line with them
CLINGY = {"את", "לא", "של", "עם", "על", "אל", "כי", "גם", "כך", "מה", "זה", "הזה", "יש", "אם", "או", "אז",
          "הכי", "יותר", "מאוד", "פחות", "ממש", "בין", "כמו", "לפני", "אחרי", "ימי", "ה", "ו"}


def best_split(g):
    """Split one phrase into captions: as few as fit, no caption or line ending on a clingy word,
    sizes as even as possible."""
    import functools
    clingy = lambda w: clean(w["w"]) in CLINGY
    n = len(g)

    @functools.lru_cache(None)
    def go(i):
        if i == n:
            return (0, ())
        best = None
        for j in range(i + 1, n + 1):
            lines = split_lines(g[i:j])
            if not lines:
                continue
            cost = 10                                   # each caption costs; fewer is better
            if j < n and clingy(g[j - 1]):
                cost += 30                              # caption ends on a clingy word
            if lines[1] and clingy(lines[0][-1]):
                cost += 8                               # line 1 ends on a clingy word
            if j - i == 1 and n > 1:
                cost += 6                               # lone word
            rest = go(j)
            if rest is None:
                continue
            c = (cost + rest[0], ((lines),) + rest[1])
            if best is None or c[0] < best[0]:
                best = c
        return best
    r = go(0)
    return list(r[1]) if r else [split_lines(g[:1]) or (g, [])]


def pages(words):
    """Group words into captions: break at sentence ends, commas, pauses and cuts; then split each phrase
    into as few captions as fit, with the words spread evenly (no one-word leftovers)."""
    groups, cur = [], []
    for w in words:
        if cur and (w["cut_before"] or w["s"] - cur[-1]["e"] > PAUSE_BREAK or re.search(r"[.?!,:]$", cur[-1]["w"])):
            groups.append(cur); cur = []
        cur.append(w)
    if cur:
        groups.append(cur)
    out = []
    for g in groups:
        out += best_split(g)
    return out



# ---- keep every caption box the same size, so CapCut never moves the words --------------------------
# CapCut centres a text box on its position, and the box is as wide as its longest line and as tall as its
# lines. So: every caption gets two lines (an invisible line 2 if needed), and line 1 is padded with
# invisible letters to one common width W. With right alignment the right edge and both lines then sit in
# exactly the same place in every caption. Widths are measured with the real font (Rubik has no kerning,
# so widths add up); the unknown CapCut size-to-pixel factor is the same for all captions, so it cancels.
PAD_LETTERS = "שתמקחעהטםצפסאבףץגלכךדרזנן"


def _font():
    from PIL import ImageFont
    return ImageFont.truetype(FONT if os.path.isfile(FONT) else "/System/Library/Fonts/ArialHB.ttc", 100)


def width(f, text, size):
    return f.getlength(text) * size / 100.0


def pad_letters(f, target, size):
    """Invisible letters whose width (at this size) is as close as possible to target."""
    w = {c: width(f, c, size) for c in PAD_LETTERS}
    big = max(w, key=w.get)
    out = ""
    while target - (len(out) and width(f, out, size)) > w[big] * 3:
        out += big
    rest = target - (width(f, out, size) if out else 0)
    best = (abs(rest), "")
    letters = list(w)
    for a in letters:
        for b in [""] + letters:
            for c in [""] + letters:
                e = abs(rest - (w[a] + (w[b] if b else 0) + (w[c] if c else 0)))
                if e < best[0]:
                    best = (e, a + b + c)
    return out + best[1]


def ops_for(pgs, st, color):
    ops = [{"op": "remove_text", "tag": "caption"}]
    F = _font()
    longest = max(max(width(F, " ".join(clean(x["w"]) for x in l1) + " ", st["size1"]),
                      width(F, " ".join(clean(x["w"]) for x in l2), st["size2"])) for l1, l2 in pgs)
    W = longest + width(F, PAD_LETTERS[-1], st["size1"]) * 1.05   # just room for the narrowest pad letter
    hl = color or st["color"]
    for pi, (l1, l2) in enumerate(pgs):
        ws = l1 + l2
        nxt = pgs[pi + 1][0][0]["s"] if pi + 1 < len(pgs) else None
        page_end = min(x for x in [ws[-1]["e"] + HOLD_AFTER, ws[-1]["clip_end"], nxt] if x is not None)
        # The whole caption is laid out from the first word on; words not said yet are fully transparent.
        # So the box never changes size and already-shown words never move (like Lior's captions).
        line1 = " ".join(clean(x["w"]) for x in l1)
        line2 = " ".join(clean(x["w"]) for x in l2)
        pad1 = pad_letters(F, W - width(F, line1 + " ", st["size1"]), st["size1"])
        line2_text = line2 if line2 else PAD_LETTERS[-1]          # invisible line 2 keeps the height
        text = line1 + " " + pad1 + "\n" + line2_text
        word_ranges, pos = [], 0
        for word in line1.split(" "):
            word_ranges.append((pos, pos + len(word), st["size1"])); pos += len(word) + 1
        pad_range = (pos, pos + len(pad1)); pos += len(pad1) + 1
        line2_start = pos
        if line2:
            for word in line2.split(" "):
                word_ranges.append((pos, pos + len(word), st["size2"])); pos += len(word) + 1
        for k, w in enumerate(ws):
            spans, last = [], 0
            for i, (a0, b0, size) in enumerate(word_ranges):
                if a0 > last:  # the space / line break before this word
                    spans.append({"range": [last, a0], "size": word_ranges[i - 1][2], "color": st["base"], "alpha": 1.0})
                col = hl if (st["highlight"] and i == k) else st["base"]
                spans.append({"range": [a0, b0], "size": size, "color": col, "alpha": 1.0 if i <= k else 0.0})
                last = b0
                if b0 == word_ranges[len(l1) - 1][1] and i == len(l1) - 1:   # end of line 1: space, pad, newline
                    spans.append({"range": [b0, pad_range[0]], "size": st["size1"], "color": st["base"], "alpha": 0.0})
                    spans.append({"range": list(pad_range), "size": st["size1"], "color": st["base"], "alpha": 0.0})
                    spans.append({"range": [pad_range[1], line2_start], "size": st["size1"], "color": st["base"], "alpha": 0.0})
                    last = line2_start
            if not line2:
                spans.append({"range": [line2_start, len(text)], "size": st["size2"], "color": st["base"], "alpha": 0.0})
            start = w["s"]
            stop = ws[k + 1]["s"] if k + 1 < len(ws) else page_end
            if stop - start < 0.04:
                continue
            ops.append({"op": "add_text", "tag": "caption", "text": text, "at": round(start, 3),
                        "dur": round(stop - start, 3), "y": st["y"], "x": 0.0, "align": st["align"],
                        "size": st["size1"], "spans": spans, "shadow": st["shadow"],
                        "line_spacing": st.get("line_spacing", 0.02), "max_width": 0.98,
                        **({"font": FONT, "font_title": "Rubik"} if os.path.isfile(FONT) else {})})
    return ops


def mockup(ops, draft, media_path, out_dir, n=4):
    """PNG stills of a few caption steps over the matching camera frame (approximate font)."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    os.makedirs(out_dir, exist_ok=True)
    font_path = FONT if os.path.isfile(FONT) else "/System/Library/Fonts/ArialHB.ttc"
    steps = [o for o in ops if o["op"] == "add_text"]
    picks = [steps[int(i * (len(steps) - 1) / (n - 1))] for i in range(n)] if len(steps) >= n else steps
    segs = sorted(draft["tracks"][0]["segments"], key=lambda x: x["target_timerange"]["start"])
    files = []
    for j, o in enumerate(picks):
        t = o["at"] + o["dur"] / 2
        s = next(x for x in segs if x["target_timerange"]["start"] / SEC <= t < (x["target_timerange"]["start"] + x["target_timerange"]["duration"]) / SEC)
        src = s["source_timerange"]["start"] / SEC + t - s["target_timerange"]["start"] / SEC
        fr = os.path.join(out_dir, f"_f{j}.png")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{src:.2f}", "-i", media_path,
                        "-frames:v", "1", "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", fr], check=True)
        im = Image.open(fr).convert("RGBA")
        lines = o["text"].split("\n")
        px = lambda size: int(size * 6.2)  # rough CapCut size -> px at 1080 wide
        sizes = [o["spans"][0]["size"], (o["spans"][-1]["size"] if len(lines) > 1 else 0)]
        fonts = [ImageFont.truetype(font_path, px(sz), index=0 if font_path == FONT else 1) for sz in sizes if sz]
        layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        cy = int((1 - o["y"]) / 2 * 1920)
        hs = [f.getbbox("אב")[3] + 2 for f in fonts]
        y = cy - sum(hs) // 2
        widths = [d.textlength(l, font=f) for l, f in zip(lines, fonts)]
        right = 540 + max(widths) / 2
        pos = 0
        for li, (l, f) in enumerate(zip(lines, fonts)):
            x = right
            for wi, word in enumerate(l.split(" ")):
                col, alpha = "#FFFFFF", 1.0
                for sp in o["spans"]:
                    if sp["range"][0] <= pos < sp["range"][1]:
                        col, alpha = sp["color"], sp.get("alpha", 1.0)
                ww = d.textlength(word, font=f)
                if alpha > 0:
                    d.text((x - ww + 3, y + 3), word, font=f, fill=(0, 0, 0, 150), direction="rtl")
                    d.text((x - ww, y), word, font=f, fill=col, direction="rtl")
                x -= ww + d.textlength(" ", font=f)
                pos += len(word) + 1
            y += hs[li]
        im = Image.alpha_composite(im, layer).convert("RGB").resize((540, 960))
        p = os.path.join(out_dir, f"mockup_{j + 1}.jpg")
        im.save(p, quality=88)
        os.remove(fr)
        files.append(p)
    return files


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("name")
    ap.add_argument("--transcript", required=True)
    ap.add_argument("--media", help="camera file name the transcript belongs to (default: transcript name + .MP4)")
    ap.add_argument("--script")
    ap.add_argument("--style", default="pop-highlight", choices=list(STYLES))
    ap.add_argument("--color")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--mockup")
    ap.add_argument("--projects-root", default=DEFAULT_ROOT)
    A = ap.parse_args()
    draft = json.load(open(os.path.join(A.projects_root, A.name, "draft_info.json")))
    media = A.media or os.path.splitext(os.path.basename(A.transcript))[0] + ".MP4"
    words = load_words(A.transcript)
    tw = timeline_words(draft, words, media)
    if not tw:
        sys.exit(f"No main-track clips of {media} in '{A.name}'")
    if A.script:
        tw = respell(tw, A.script)
    pgs = pages(tw)
    ops = ops_for(pgs, STYLES[A.style], A.color)
    json.dump(ops, open(A.out, "w"), ensure_ascii=False, indent=0)
    print(f"{len(tw)} words -> {len(pgs)} captions, {len(ops) - 1} text steps -> {A.out}")
    for l1, l2 in pgs[:6]:
        print("  ", " ".join(clean(w["w"]) for w in l1), "/", " ".join(clean(w["w"]) for w in l2))
    if A.mockup:
        mats = {m["id"]: m for m in draft["materials"]["videos"]}
        path = next(m["path"] for m in mats.values() if os.path.basename(m["path"]) == media)
        for f in mockup(ops, draft, path, A.mockup):
            print("mockup:", f)


if __name__ == "__main__":
    main()
