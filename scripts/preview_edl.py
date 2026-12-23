"""Low-res 540x960 preview of an EDL with its "captions" burned in (one line + emoji, vlog look).
Usage: preview_edl.py _claude/edl.json [-o preview.mp4]   (default: preview.mp4 next to _claude/)
Apple Color Emoji only renders at fixed sizes (20/32/40/48/64/96/160): render at 160 and scale down.
Caption PNGs are looped (-loop 1) so every caption shows, not just the first."""
import json, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

import argparse
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("edl"); ap.add_argument("-o", "--out")
ap.add_argument("--caption-y", type=float, default=0.64, help="caption centre, fraction of height")
A = ap.parse_args()
EDL = os.path.abspath(A.edl)
FONT = os.path.expanduser("~/Movies/CapCut/User Data/Cache/effect/3912520/d9b01b0f3c2256a42fbf4ba926aaeeb8/Rubik-Bold.ttf")
EMOJI = "/System/Library/Fonts/Apple Color Emoji.ttc"
W, H = 540, 960
edl = json.load(open(EDL))
tmp = tempfile.mkdtemp()
parts = []
for i, c in enumerate(edl["main"]):
    s = edl["sources"][c["src"]]
    dur = c["out"] - c["in"]
    vf = [f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"]
    keys = c.get("scale_keys")
    if keys and len(keys) > 1:
        t0, z = keys[-1]
        fy = c.get("focus", [0.5, 0.5])[1]
        vf.append(f"crop='if(gte(t,{t0}),iw/{z},iw)':'if(gte(t,{t0}),ih/{z},ih)':"
                  f"'(iw-out_w)/2':'max(0,min(ih-out_h,ih*{fy}-out_h/2))'")
        vf.append(f"scale={W}:{H},setsar=1")
    vf.append("fps=30,format=yuv420p")
    p = f"{tmp}/p{i:02d}.mp4"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{c['in']:.3f}", "-t", f"{dur:.3f}",
                    "-i", s["path"], "-vf", ",".join(vf), "-af", f"volume={c.get('gain', 1.0)},aresample=48000",
                    "-ac", "2", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-c:a", "aac",
                    "-frames:v", str(round(dur * 30)), p], check=True)
    parts.append(p)
lst = f"{tmp}/list.txt"
open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
body = f"{tmp}/body.mp4"
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", body], check=True)

# caption PNGs
f = ImageFont.truetype(FONT, 40)
EF = ImageFont.truetype(EMOJI, 160)
inputs, filt, last = ["-i", body], [], "0:v"
for k, cap in enumerate(edl["captions"]):
    txt = cap["text"]
    word, emo = (txt.rsplit(" ", 1) + [""])[:2] if any(ord(ch) > 0x2000 for ch in txt[-2:]) else (txt, "")
    im = Image.new("RGBA", (W, 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, 40)
    while d.textlength(word, font=f) > W * 0.82 and f.size > 24:   # keep long lines on screen
        f = ImageFont.truetype(FONT, f.size - 2)
    tw = d.textlength(word, font=f)
    ew = 48 if emo else 0
    x0 = (W - tw - ew - 8) / 2
    # emoji on the left (end of an RTL line)
    if emo:
        em = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
        ImageDraw.Draw(em).text((0, 0), emo, font=EF, embedded_color=True)
        em = em.crop(em.getbbox()).resize((44, 44))
        im.alpha_composite(em, (int(x0), 38))
    tx = x0 + ew + 8
    d.text((tx + 2, 32), word, font=f, fill=(0, 0, 0, 120), direction="rtl")
    d.text((tx, 30), word, font=f, fill="white", direction="rtl", stroke_width=1, stroke_fill=(0, 0, 0, 160))
    png = f"{tmp}/c{k}.png"
    im.save(png)
    inputs += ["-loop", "1", "-i", png]
    y = int(H * A.caption_y) - 60
    filt.append(f"[{last}][{k + 1}:v]overlay=0:{y}:shortest=1:enable='between(t,{cap['start']},{cap['end']})'[v{k}]")
    last = f"v{k}"
out = A.out or os.path.join(os.path.dirname(os.path.dirname(EDL)), "preview.mp4")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt),
                "-map", f"[{last}]", "-map", "0:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                "-c:a", "copy", out], check=True)
print(out)
