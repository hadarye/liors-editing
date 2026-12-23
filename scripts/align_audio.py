"""Map every moment of the final video's audio back to the raw clip (normalized cross-correlation).
Usage: align_audio.py <final.mp4> <raw.mp4> <out.json>"""
import json, subprocess, sys
import numpy as np

SR = 8000


def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


fin, raw = load(sys.argv[1]), load(sys.argv[2])
# pre-emphasis to favour voice detail over music bed
fin = np.append(fin[0], fin[1:] - 0.95 * fin[:-1])
raw = np.append(raw[0], raw[1:] - 0.95 * raw[:-1])
N = 1 << int(np.ceil(np.log2(len(raw) + SR * 2)))
RF = np.fft.rfft(raw, N)
csum = np.concatenate([[0], np.cumsum(raw.astype(np.float64) ** 2)])
W, STEP = int(1.0 * SR), int(0.25 * SR)
out = []
for st in range(0, len(fin) - W, STEP):
    c = fin[st:st + W]
    if np.sqrt(np.mean(c ** 2)) < 1e-3:
        continue
    cc = np.fft.irfft(RF * np.conj(np.fft.rfft(c, N)), N)[: len(raw) - W]
    energy = np.sqrt(csum[W:W + len(cc)] - csum[:len(cc)]) * np.sqrt(np.sum(c.astype(np.float64) ** 2))
    ncc = cc / np.maximum(energy, 1e-9)
    k = int(np.argmax(ncc))
    out.append({"final": round(st / SR, 3), "raw": round(k / SR, 3), "ncc": round(float(ncc[k]), 3)})
json.dump(out, open(sys.argv[3], "w"))
print(len(out), "chunks")
