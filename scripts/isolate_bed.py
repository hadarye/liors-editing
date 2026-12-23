"""Subtract the (aligned, EQ-matched) raw voice from the final mix -> music + SFX bed.
Usage: isolate_bed.py <final> <raw> <align.json> <out_dir>"""
import json, os, subprocess, sys
import numpy as np, librosa, soundfile as sf

FINAL, RAW, ALIGN, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
SR = 16000


def load(p):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).astype(np.float64)


fin, raw = load(FINAL), load(RAW)
al = [a for a in json.load(open(ALIGN)) if a["ncc"] > 0.85]
# group into segments of constant offset
segs = []
for a in al:
    off = a["raw"] - a["final"]
    if segs and abs(segs[-1]["off"] - off) < 0.02 and a["final"] - segs[-1]["end"] <= 0.5:
        segs[-1]["end"] = a["final"] + 1.0
    else:
        segs.append({"off": off, "start": a["final"], "end": a["final"] + 1.0})
pred = np.zeros_like(fin)
TAPS = 96
for s in segs:
    a, b = int(s["start"] * SR), min(len(fin), int(s["end"] * SR))
    # refine offset to the sample
    o = int(round(s["off"] * SR))
    best = max(range(-8, 9), key=lambda d: np.dot(fin[a:b], raw[a + o + d:b + o + d]))
    o += best
    x = raw[a + o - TAPS // 2: b + o + TAPS // 2]
    X = np.lib.stride_tricks.sliding_window_view(x, TAPS)[: b - a]
    h, *_ = np.linalg.lstsq(X[::4], fin[a:b][::4], rcond=None)
    pred[a:b] = X @ h
    s["off_exact"] = round(o / SR, 4)
res = fin - pred
sf.write(f"{OUT}/bed.wav", res.astype(np.float32), SR)
sf.write(f"{OUT}/voice_pred.wav", pred.astype(np.float32), SR)


def db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


print("segments:", [(round(s["start"], 2), round(s["end"], 2), s["off_exact"]) for s in segs])
print(f"mix {db(fin):.1f} dBFS | voice {db(pred):.1f} | bed (music+sfx) {db(res):.1f}")
# envelope of the bed, 10 Hz
hop = SR // 10
env = [db(res[i:i + hop]) for i in range(0, len(res) - hop, hop)]
print("bed envelope (dB, every 0.1s):")
for i in range(0, len(env), 10):
    print(f"{i / 10:5.1f}s " + " ".join(f"{v:5.0f}" for v in env[i:i + 10]))
tempo, beats = librosa.beat.beat_track(y=res.astype(np.float32), sr=SR)
print("bed tempo estimate:", tempo, "first beats:", np.round(librosa.frames_to_time(beats[:12], sr=SR), 2))
json.dump(segs, open(f"{OUT}/segments.json", "w"), indent=1)
