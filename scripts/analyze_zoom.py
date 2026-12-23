"""Usage: analyze_zoom.py <final.mp4> <raw.mp4> <align.json from align_audio.py> <out.json>
Measure framing (scale + position) of the final video relative to the raw clip over time.
For each sampled final frame, find the raw frame at the audio-aligned time and fit a similarity
transform raw->final with ORB features.  Output: per-sample scale, face-centre shift, inliers."""
import json, subprocess, sys
import cv2
import numpy as np

FINAL, RAW, ALIGN, OUT = sys.argv[1:5]
FPS = 10
W, H = 540, 960
align = json.load(open(ALIGN))


def offset_at(t):
    best = min(align, key=lambda a: abs(a["final"] + 0.5 - t))  # chunk centre
    return best["raw"] - best["final"]


def frames(path, ss, dur, fps):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-i", path, "-vf",
           f"fps={fps},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    buf = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(buf) // (W * H)
    return np.frombuffer(buf[: n * W * H], np.uint8).reshape(n, W, H)[:, :, :].reshape(n, H, W)


dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", FINAL], capture_output=True, text=True).stdout)
fin = frames(FINAL, 0, dur + 1, FPS)
orb = cv2.ORB_create(3000)
bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
# group samples by offset so each raw range is decoded once
res = []
cache = {}
for i, f in enumerate(fin):
    t = i / FPS
    off = round(offset_at(t), 2)
    rt = t + off
    key = round(off, 1)
    if key not in cache:
        st = max(0, rt - 1)
        cache[key] = (st, frames(RAW, st, 25, FPS))
    st, rf = cache[key]
    j = int(round((rt - st) * FPS))
    if j < 0 or j >= len(rf):
        res.append({"t": t, "ok": False})
        continue
    r = rf[j]
    k1, d1 = orb.detectAndCompute(r, None)
    k2, d2 = orb.detectAndCompute(f, None)
    if d1 is None or d2 is None:
        res.append({"t": t, "ok": False})
        continue
    m = bf.match(d1, d2)
    if len(m) < 20:
        res.append({"t": t, "ok": False})
        continue
    p1 = np.float32([k1[x.queryIdx].pt for x in m])
    p2 = np.float32([k2[x.trainIdx].pt for x in m])
    A, inl = cv2.estimateAffinePartial2D(p1, p2, method=cv2.RANSAC, ransacReprojThreshold=3)
    ninl = int(inl.sum()) if inl is not None else 0
    if A is None or ninl < 25:
        res.append({"t": t, "ok": False, "inl": ninl})
        continue
    s = float(np.hypot(A[0, 0], A[1, 0]))
    # where does the raw frame centre land in the final frame (pixels, 540x960)?
    cx = A[0, 0] * W / 2 + A[0, 1] * H / 2 + A[0, 2]
    cy = A[1, 0] * W / 2 + A[1, 1] * H / 2 + A[1, 2]
    res.append({"t": t, "ok": True, "scale": round(s, 4), "cx": round(cx - W / 2, 1), "cy": round(cy - H / 2, 1),
                "inl": ninl, "raw_t": round(rt, 2)})
json.dump(res, open(OUT, "w"))
for r in res:
    if r["ok"]:
        print(f"{r['t']:5.1f} raw {r['raw_t']:7.2f} scale {r['scale']:.3f} shift ({r['cx']:6.1f},{r['cy']:6.1f}) inl {r['inl']}")
    else:
        print(f"{r['t']:5.1f} -- no match (b-roll/graphic) inl {r.get('inl', 0)}")
