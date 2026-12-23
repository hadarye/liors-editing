#!/usr/bin/env python3
"""Fill "gain" for every main-track cut so the voice sits at a steady loudness.
Usage: loudness_gains.py <edl.json> [--target -12]   (edits the EDL in place)
Lior's finished videos are loud (about -11 LUFS integrated with music), so voice alone at about -12 LUFS."""
import argparse, json, re, subprocess
ap = argparse.ArgumentParser(); ap.add_argument("edl"); ap.add_argument("--target", type=float, default=-12.0)
A = ap.parse_args()
edl = json.load(open(A.edl))
for c in edl["main"]:
    src = edl["sources"][c["src"]]
    if not src.get("audio", True):
        c["gain"] = 0.0; continue
    r = subprocess.run(["ffmpeg", "-v", "info", "-ss", str(c["in"]), "-t", str(c["out"] - c["in"]), "-i",
                        src["path"], "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    L = float(m[-1]) if m else A.target
    c["gain"] = round(max(0.5, min(4.0, 10 ** ((A.target - L) / 20))), 3)
    print(f"{c['in']:8.2f}-{c['out']:8.2f}: {L:6.1f} LUFS -> gain {c['gain']}")
json.dump(edl, open(A.edl, "w"), ensure_ascii=False, indent=1)
