#!/usr/bin/env python3
"""Find the speaker's face and suggest a framing focus point for build_capcut_draft.py.
Usage: face_focus.py <video> <t1> [t2 ...]
Prints the face centre per time and one suggested focus for the take: [0.5 + 0.5*(face_x - 0.5), 0.49].
Why lean only halfway to the face horizontally: Lior's frames stay centred on the frame and lean toward the
face (measured: face at 0.557 -> frame centre at 0.522 when punched in to 1.49); fully centring the face
makes the body and background look shoved sideways.
Why 0.49 vertically: the style keeps natural headroom (face in the upper third) and zooms about the
frame centre with a slight upward bias; centring the face vertically would crop the body and look odd."""
import subprocess, sys
import cv2, numpy as np
video, times = sys.argv[1], [float(t) for t in sys.argv[2:]]
casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
xs = []
for t in times:
    buf = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", video, "-frames:v", "1", "-vf",
                          "scale=1080:1920", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    g = np.frombuffer(buf, np.uint8).reshape(1920, 1080)[:1150]  # faces of a seated speaker sit in the top 60%
    g = cv2.equalizeHist(g)
    f = casc.detectMultiScale(g, 1.05, 5, minSize=(80, 80))
    if len(f) == 0:
        print(f"{t:8.2f}: no face found"); continue
    f = [r for r in f if r[2] >= 0.15 * 1080]  # a talking-head face is >= 15% of frame width; smaller = false hit
    if not f:
        print(f"{t:8.2f}: no face found"); continue
    x, y, w, h = max(f, key=lambda r: r[2] * r[3])
    cx, cy = (x + w / 2) / 1080, (y + h / 2) / 1920
    xs.append(cx)
    print(f"{t:8.2f}: face centre ({cx:.3f}, {cy:.3f}) size {w / 1080:.2f}w")
if xs:
    fx = 0.5 + 0.5 * (float(np.median(xs)) - 0.5)
    print(f"suggested focus for this take: [{fx:.3f}, 0.49]")
else:
    print("no face found - use focus [0.5, 0.49]")
