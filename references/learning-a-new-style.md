# Adding a new style from one of Lior's finished videos

A style file is only as good as its measurements. Get **the finished video + the raw clip(s) it was cut
from** (and the script if there is one), then measure instead of eyeballing. Scripts are in `scripts/`;
run them with `~/.liors-editing/venv/bin/python`.

1. **Transcribe both** (`transcribe.py`) — what was kept, what was dropped, pause lengths
   (gaps between consecutive words in the final), and where speech starts/ends.
2. **Align audio** (`align_audio.py final raw align.json`) — maps every 0.25 s of the final back to the raw
   clip. Constant offset = untouched take; offset jumps = edit points; the slope tells playback speed
   (1.0 = not sped up); small jumps inside a sentence = micro pause trims. Run once per raw clip.
3. **Measure framing over time** (`analyze_zoom.py final raw align.json zoom.json`) — scale and position of
   the final frame relative to the raw frame, 10× per second. Reveals static framings, punch-ins
   (fast scale step), push-ins (steady slope), pans (shift drifting), and where b-roll covers the speaker
   ("no match").
4. **Look at the transitions** — 8-frame strips around every cut
   (`ffmpeg -ss T -i final -vf "scale=180:-1,tile=8x1" -frames:v 1 strip.jpg`); also look at a 1 fps
   contact sheet of the whole video to catalogue b-roll (what, how long, how it matches the words).
5. **Isolate music & SFX** (`isolate_bed.py final raw align.json outdir`) — subtracts the EQ-matched voice;
   gives voice vs bed levels, the bed's tempo, and (comparing high-frequency energy against the voice
   around each cut) which cuts carry a whoosh. A `showspectrumpic` of `bed.wav` shows whether the music is
   tonal and continuous.
6. **Colour** — compare a raw frame with the matching final frame (mean RGB, Lab, saturation, skin patch).
7. **Write `styles/<name>.md`** with the same sections as `marketing-ugc.md`: a reference timeline table,
   then rules with the measured numbers *and the reason behind each*, then EDL recipes and a checklist.
   Add the style to the list in `SKILL.md`.

Describe recurring patterns, not one video's exact cut list — the next video will have a different script.
When two finished videos of the same style disagree, write the range and when each choice is used.

## Music-driven styles (no speech, e.g. ambience)
Steps 1, 2 and 5 rely on a voice, so measure differently:
- **Cuts:** detect every cut in the finished video (`ffmpeg … select='gt(scene,0.25)',showinfo`, then check
  the list against a 2–3 fps contact sheet; lower the threshold for soft cuts).
- **Music:** beat and downbeat times with librosa on the finished video's audio. For each cut, its distance
  to the nearest beat, and how many beats each shot lasts, per section of the song.
- **Source matching:** if the shot bank is available, find which clip and which part of it each shot came
  from (match a small frame per shot against the bank's frames). This shows what she picks and what she
  skips, and the slow-motion factor (her shot length vs. the source part it covers).
- **Content:** catalogue every shot (subject, shot size, camera motion) to find her order and variety rules.
