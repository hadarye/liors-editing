#!/usr/bin/env python3
"""Tile frames at given times into one image - to check eye contact, paper in hand, framing.
Usage: contact_sheet.py <video> <out.jpg> <t1> <t2> ... [--cols 12] [--crop-zoom 1.28]
--crop-zoom previews a centred zoom (what the viewer will see at that zoom)."""
import argparse, os, subprocess, tempfile
ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("out"); ap.add_argument("times", nargs="+", type=float)
ap.add_argument("--cols", type=int, default=12); ap.add_argument("--crop-zoom", type=float, default=1.0)
A = ap.parse_args()
d = tempfile.mkdtemp()
z = A.crop_zoom
vf = (f"crop=iw/{z}:ih/{z}," if z != 1 else "") + "scale=200:-2"
for i, t in enumerate(A.times):
    subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", A.video, "-frames:v", "1", "-vf", vf,
                    f"{d}/{i:04d}.jpg"], check=True)
n = len(A.times); cols = min(A.cols, n); rows = (n + cols - 1) // cols
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{d}/%04d.jpg", "-vf", f"tile={cols}x{rows}",
                "-frames:v", "1", A.out], check=True)
print(A.out, "| order:", " ".join(f"{t:g}" for t in A.times))
