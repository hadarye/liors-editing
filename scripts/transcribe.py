#!/usr/bin/env python3
"""Transcribe a video/audio file with word timestamps (Hebrew by default).
Usage: transcribe.py <media> <out.json> [--lang he] [--model ivrit-ai/whisper-large-v3-turbo-ct2]
Prints one line per segment; writes [{start,end,text,words:[{w,s,e,p}]}] to out.json.
The ivrit-ai model is tuned for Hebrew; for English use --lang en --model large-v3-turbo."""
import argparse, json, os, subprocess, tempfile, wave
import numpy as np
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser()
ap.add_argument("media"); ap.add_argument("out")
ap.add_argument("--lang", default="he")
ap.add_argument("--model", default="ivrit-ai/whisper-large-v3-turbo-ct2")
A = ap.parse_args()
wav = tempfile.mktemp(suffix=".wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", A.media, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
wf = wave.open(wav)  # load ourselves: some PyAV versions break faster-whisper's own decoder
audio = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768.0
os.remove(wav)
m = WhisperModel(A.model, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 8)
segs, _ = m.transcribe(audio, language=A.lang, word_timestamps=True, vad_filter=False, beam_size=5,
                       condition_on_previous_text=False)
res = []
for s in segs:
    res.append({"start": s.start, "end": s.end, "text": s.text.strip(), "avg_logprob": s.avg_logprob,
                "words": [{"w": w.word.strip(), "s": w.start, "e": w.end, "p": w.probability} for w in s.words]})
    print(f"{s.start:7.2f}-{s.end:7.2f} {s.text.strip()}", flush=True)
json.dump(res, open(A.out, "w"), ensure_ascii=False, indent=1)
