# Video type: Funny vlog (ולוג מצחיק)

Behind-the-scenes / day-in-the-life videos from phone footage: a shoot, backstage, an event. No script.
The funny comes from what people say and how they react. Inputs from Lior: **the day's phone clips**
(folder or Drive), and if she has one **a reference video** (TikTok/Instagram link) for the vibe.

| Style | File | Use for |
|---|---|---|
| Funny vlog (default) | `../styles/funny-vlog.md` | BTS / backstage / day-of-shoot vlogs |

Read the style file fully before planning.

## Workflow
Work in a folder `_claude/` next to the footage.

1. **Collect.** The clips (Drive: preview first with `scripts/drive_fetch.py`, as in `types/ambience.md`
   step 1; download only what's needed). A reference link: download it with
   `~/.liors-editing/venv/bin/python -m yt_dlp -o ref.mp4 <url>` and measure it
   (`references/learning-a-new-style.md`) if it differs from the style file.
   Phone clips are often 4K/60fps HEVC and rotated: check them as in SKILL.md → "Media checks".
2. **Transcribe every clip** (`scripts/transcribe.py`, Hebrew). This is the main material: the jokes are in
   the words. Run it in the background; it takes about real time per clip.
3. **Find the moments.** Read the transcripts and a contact sheet per clip. List every candidate moment:
   a funny line, a reaction (laugh, shock, eye-roll), a chaotic bit (someone runs in, a prop falls), a
   setup that pays off later. For each: clip, in/out (word-exact, from the transcript), why it's funny.
   Cut each moment tight: start on the first word of the line or the start of the reaction, end on the
   laugh / face.
4. **Pick the hook** (funniest / strangest moment, first 1–3 s) and the **ending** (a punchline or goofy
   goodbye). Order the rest roughly as the day went, in small scenes.
5. **Plan captions**: only the punchlines, one line + one emoji, the way she'd write a story caption
   (style §4). About one per 4–8 s.
6. **Plan the chaos**: 1–3 per minute (style §3): whip-pan cuts, a "no signal" break, a punch-in on a reaction.
   Make the "no signal" clip with `scripts/no_signal.py <footage>/fx/no_signal.mp4` and add it as a source.
   Find whip pans by looking for big sideways motion in the clips (they make natural chaos cuts).
7. **Write the EDL** (schema at the top of `scripts/build_capcut_draft.py`). Clip audio stays ON (natural
   sound). Even out voice levels with `scripts/loudness_gains.py` (then set the no-signal gain to ~0.6 by hand).
   Punch-ins = zoom keyframes (1.3–1.6×). Put the captions in the EDL as
   `"captions": [{"text": "line 😳", "start": s, "end": s}]` in timeline seconds.
8. **Preview**: `scripts/preview_edl.py _claude/edl.json` → `preview.mp4` (540x960, captions burned in).
   Check frames at every caption, watch the timing of every joke, and show it to her before building.
9. **Build** (SKILL.md → "Building the CapCut project"), named "<Who/where> - vlog - v1", then add the
   captions: `scripts/vlog_captions.py _claude/edl.json -o _claude/caption_ops.json`, then
   `capcut_project.py edit "<Project>" _claude/caption_ops.json` (CapCut quit first; re-running replaces them).
10. **Deliver** in the SKILL.md → "Talking with Lior" format (to the point): the project name, what's left for her (CapCut transition/effect for the chaos
   moments, optional music bed), where the notes are.

## Worked example
The first funny vlog (approved: "it's nice"): 15 phone clips from a day on a shoot → 67 s, 24 cuts,
8 captions. Hook = a crew member's surprised question to the camera (1.9 s), then a 0.6 s "no signal"
break, then the day in order, ending on the director summing up the chaos in one line + 😂.
(The project files are on the computer where the skill was built, not on hers.)
Transcripts of phone audio on a noisy set are rough: only caption lines that came through clearly, and
ask her to check the wording.

## Known gaps
- CapCut effects (glitch, shake, "no signal") can't be created from outside: the "no signal" card is a
  generated clip; other effects are listed in the notes for her to drop in.
- Music bed: optional and quiet; only if she gives a track.
