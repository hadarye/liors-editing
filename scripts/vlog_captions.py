"""Funny-vlog captions -> capcut_project.py edit ops.
Reads edl.json "captions": [{"text": "line 😳", "start": s, "end": s}] (timeline seconds) and writes
add_text ops in the vlog look (styles/funny-vlog.md §4): one line, white, Rubik Bold, centred, ~64% down,
the same light crisp shadow as styles/captions.md, emoji kept in the text.
Usage: vlog_captions.py _claude/edl.json -o _claude/caption_ops.json [--size 10] [--y 0.64]
Then: capcut_project.py edit "<Project>" _claude/caption_ops.json   (CapCut quit first)"""
import argparse, json, os
from captions import FONT, STYLES

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("edl"); ap.add_argument("-o", "--out", required=True)
ap.add_argument("--size", type=float, default=10.0, help="CapCut text size (12 ≈ half the width per ~20 letters)")
ap.add_argument("--y", type=float, default=0.64, help="caption centre, fraction of height from the top")
a = ap.parse_args()
shadow = STYLES["pop-highlight"]["shadow"]
ops = [{"op": "remove_text", "tag": "vlog-caption"}]
for c in json.load(open(a.edl)).get("captions", []):
    t = c["text"]
    n = len(t.encode("utf-16-le")) // 2   # emoji are 2 units; cover them so they get the same size
    ops.append({"op": "add_text", "tag": "vlog-caption", "text": t, "at": round(c["start"], 3),
                "dur": round(c["end"] - c["start"], 3), "x": 0.0, "y": round(-(a.y - 0.5) * 2, 3),
                "align": "center", "size": a.size, "max_width": 0.9,
                "spans": [{"range": [0, n], "color": "#FFFFFF", "size": a.size, "bold": True,
                           "alpha": 1.0, "shadow": shadow}],
                **({"font": FONT, "font_title": "Rubik"} if os.path.isfile(FONT) else {})})
json.dump(ops, open(a.out, "w"), ensure_ascii=False, indent=1)
print(f"{len(ops) - 1} captions -> {a.out}")
