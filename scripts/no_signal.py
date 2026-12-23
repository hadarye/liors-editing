"""Make the "no signal" chaos clip: SMPTE colour bars + a quiet 1 kHz beep.
Usage: no_signal.py out.mp4 [--dur 0.6] [--size 1080x1920] [--beep 0.25]
Put it in the EDL as its own source and cut to it for ~0.6 s (styles/funny-vlog.md §3)."""
import argparse, subprocess
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("out"); ap.add_argument("--dur", type=float, default=0.6)
ap.add_argument("--size", default="1080x1920"); ap.add_argument("--beep", type=float, default=0.25)
a = ap.parse_args()
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y",
                "-f", "lavfi", "-i", f"smptebars=size={a.size}:rate=30:duration={a.dur}",
                "-f", "lavfi", "-i", f"sine=frequency=1000:sample_rate=48000:duration={a.dur}",
                "-af", f"volume={a.beep}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
                "-shortest", a.out], check=True)
print(a.out)
