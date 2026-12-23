#!/usr/bin/env python3
"""Stabilize one part of a clip: measure shake, or write a steadied copy of that part.

Usage:
  stabilize.py measure <edl.json>                         # shake score for every main shot
  stabilize.py make <clip> <in> <out> <dest.mp4> [--zoom 1.08] [--smooth 0.6] [--handle 0.5]

`make` writes only the part in..out (plus --handle seconds on each side, so the cut can still be
trimmed), upright, at full resolution and the clip's frame rate, as high-quality H.264 without audio.
Put it in the project with capcut_project.py `replace_media` ("in" = --handle) or in a new EDL.

How it works: camera motion is tracked on small frames (optical flow on corner features), the path is
smoothed with a moving average (--smooth seconds), and each full-size frame is shifted/rotated by the
difference and zoomed in slightly (--zoom) so no black edges show. Smooth camera moves (a slow push or
pan) are kept; only the jitter is removed. Hands or plates moving through the frame can confuse it:
always look at the result.
Shake score: jitter as % of frame width. Under ~1 looks steady, 1.5–2.5 visible, over 3 clearly shaky.
"""
import argparse, json, subprocess, sys
import cv2
import numpy as np


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate:stream_side_data=rotation", "-of", "json", path],
                         capture_output=True, text=True, check=True).stdout
    s = json.loads(out)["streams"][0]
    n, d = s["r_frame_rate"].split("/")
    w, h = s["width"], s["height"]
    rot = next((x.get("rotation", 0) for x in s.get("side_data_list", [])), 0)
    if abs(int(rot)) % 180 == 90:
        w, h = h, w
    return w, h, int(n) / int(d)


def read(path, a, d, w, h, gray=False):
    """Yield upright frames (ffmpeg applies the rotation flag) of size w x h."""
    pix = "gray" if gray else "bgr24"
    ch = 1 if gray else 3
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(a), "-t", str(d), "-i", path,
                          "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", pix, "-"], stdout=subprocess.PIPE)
    size = w * h * ch
    while True:
        b = p.stdout.read(size)
        if len(b) < size:
            break
        yield np.frombuffer(b, np.uint8).reshape(h, w) if gray else np.frombuffer(b, np.uint8).reshape(h, w, 3)
    p.wait()


def motion(path, a, d, sw=360):
    W, H, fps = probe(path)
    sh = int(round(sw * H / W / 2) * 2)
    T, prev, p0 = [], None, None
    for f in read(path, a, d, sw, sh, gray=True):
        if prev is not None:
            m = None
            if p0 is not None and len(p0) > 10:
                p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, f, p0, None)
                g = st.flatten() == 1
                if g.sum() > 10:
                    m, _ = cv2.estimateAffinePartial2D(p0[g], p1[g])
            if m is None:
                m = np.eye(2, 3)
            T.append([m[0, 2] / sw, m[1, 2] / sh, np.arctan2(m[1, 0], m[0, 0])])  # fractions of frame
        prev = f
        p0 = cv2.goodFeaturesToTrack(f, 300, 0.01, 15)
    T = np.array(T) if T else np.zeros((0, 3))
    return np.vstack([[0, 0, 0], np.cumsum(T, axis=0)]), fps, (W, H)


def smooth(tr, k):
    pad = np.pad(tr, ((k, k), (0, 0)), mode="edge")
    return np.array([pad[i:i + 2 * k + 1].mean(0) for i in range(len(tr))])


def jitter(path, a, d):
    tr, fps, _ = motion(path, a, d)
    res = tr - smooth(tr, max(1, int(fps * 0.5)))
    return float(np.sqrt((res[:, 0] ** 2 + res[:, 1] ** 2).mean()) * 100)


def make(path, a, b, dest, zoom, smooth_s, handle):
    a0 = max(0.0, a - handle)
    d = (b + handle) - a0
    tr, fps, (W, H) = motion(path, a0, d)
    corr = smooth(tr, max(1, int(fps * smooth_s))) - tr  # how far to move each frame back onto the smooth path
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                            "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "slow",
                            "-crf", "14", "-pix_fmt", "yuv420p", "-movflags", "+faststart", dest], stdin=subprocess.PIPE)
    c = (W / 2, H / 2)
    for i, f in enumerate(read(path, a0, d, W, H)):
        dx, dy, da = corr[min(i, len(corr) - 1)]
        m = cv2.getRotationMatrix2D(c, np.degrees(da), zoom)
        m[0, 2] += dx * W
        m[1, 2] += dy * H
        enc.stdin.write(cv2.warpAffine(f, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).tobytes())
    enc.stdin.close()
    enc.wait()
    print(f"{dest}: {d:.2f}s at {fps:g} fps | shake {jitter(path, a, b - a):.2f} -> {jitter(dest, handle, b - a):.2f} "
          f"| clip starts {a0:.2f}s into {path.split('/')[-1]}; use in={a - a0:.2f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["measure", "make"])
    ap.add_argument("args", nargs="+")
    ap.add_argument("--zoom", type=float, default=1.08)
    ap.add_argument("--smooth", type=float, default=0.6)
    ap.add_argument("--handle", type=float, default=0.5)
    A = ap.parse_args()
    if A.cmd == "measure":
        e = json.load(open(A.args[0]))
        for i, m in enumerate(e["main"], 1):
            print(f"shot {i} {m['src']} {m['in']:.2f}-{m['out']:.2f}: shake "
                  f"{jitter(e['sources'][m['src']]['path'], m['in'], m['out'] - m['in']):.2f}")
    else:
        clip, a, b, dest = A.args[0], float(A.args[1]), float(A.args[2]), A.args[3]
        make(clip, a, b, dest, A.zoom, A.smooth, A.handle)
