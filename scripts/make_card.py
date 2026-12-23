"""Render a 1080x1920 B-roll placeholder card video.
Usage: make_card.py <out.mp4> <seconds> <hebrew_label> <english_prompt> <index>"""
import os, subprocess, sys, tempfile, textwrap
from PIL import Image, ImageDraw, ImageFont

out, secs, label, prompt, idx = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
W, H = 1080, 1920
img = Image.new("RGB", (W, H))
d = ImageDraw.Draw(img)
for y in range(H):  # warm beige vertical gradient
    k = y / H
    d.line([(0, y), (W, y)], fill=(int(236 - 30 * k), int(226 - 34 * k), int(212 - 40 * k)))
F = "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"
big, mid, small = ImageFont.truetype(F, 84), ImageFont.truetype(F, 56), ImageFont.truetype(F, 40)
ink, accent = (60, 48, 40), (170, 110, 80)
d.rounded_rectangle([60, 300, W - 60, H - 300], radius=40, outline=accent, width=6)
d.text((W / 2, 420), f"AI B-ROLL #{idx}", font=mid, fill=accent, anchor="mm")
d.text((W / 2, 560), label, font=big, fill=ink, anchor="mm", direction="rtl", language="he")
y = 720
d.text((110, y), "Prompt:", font=small, fill=accent)
y += 70
for line in textwrap.wrap(prompt, 38):
    d.text((110, y), line, font=small, fill=ink)
    y += 56
d.text((W / 2, H - 380), "Replace with generated clip", font=small, fill=accent, anchor="mm")
png = tempfile.mktemp(suffix=".png")
img.save(png)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", png, "-t", str(secs), "-r", "30",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", out], check=True)
os.remove(png)
