# Video type: Ambience (סרטון אווירה)

Restaurants, events, weddings. No script and no talking to camera: a short piece cut to music from a
large bank of shots, chosen purely for what works visually. Inputs from Lior: **the shot bank (a folder)
+ the music track or the tempo she wants** (plus optional logo, client name, target length).

| Style | File | Use for |
|---|---|---|
| Ambience (default) | `../styles/ambience.md` | restaurant / event / wedding atmosphere videos |

Read the style file fully before planning. It was measured from 3 finished videos, but not yet from raw
shots: slow motion and what she rejects are still open (style §7).

## Workflow
Work in a folder `_claude/` next to the shot bank.

1. **Collect.** The shot bank (often dozens to hundreds of clips, sometimes in sub-folders), the music
   (file, link or just a BPM / "fast" / "slow"), logo, client name, and the target length if she gives one
   (default: the style's typical length). Check every clip as in SKILL.md → "Media checks". Also note each
   clip's **frame rate**: 50/60/100/120 fps clips are slow-motion material.
   **A Google Drive folder: preview before downloading.** Camera clips are 0.2–0.6 GB each, so never
   download the whole bank. If the folder is shared by link, `scripts/drive_fetch.py list <folder> <dir>`
   makes one preview per clip, tiled into numbered sheets, without downloading any clip. Choose from those,
   then `drive_fetch.py get <dir> <dest> C9494 C9506 …` downloads only the shortlist. Don't probe clips one
   by one on Drive: Google then blocks downloads of the public link for hours ("Quota exceeded"). If that
   happens, give her the list of clip names to download while signed in to Drive.
2. **Group the bank into videos.** One shoot usually holds material for several videos. Like Lior, decide
   first what belongs together: e.g. desserts vs. main courses, the kitchen/behind-the-scenes, the room and
   guests. Groups follow the food or event part, and also the **look** (bright table shots and dark, moody
   kitchen shots don't mix well). Show her the suggested groups in a few short lines and let her pick
   which video(s) to make.
   **Music comes first.** Lior always picks the song before cutting: the song sets the length, the pace
   and the mood the shots are chosen for. If she hasn't given one, ask for it (or offer the track of one of
   her earlier videos) before choosing shots.
3. **Catalogue the chosen group.** The camera shoots in **batches**: several clips in a row of the same
   dish or moment, from different angles. For every clip: what it shows, shot size (wide / medium / close /
   macro), camera motion, the best usable part (in/out), and quality problems (blur, shake, exposure; note
   who looks into the lens: fine at parties, not in calm dining). Write `_claude/catalog.json`.
   **From each batch, pick the most interesting and visually beautiful clip** (sometimes two, if they show
   clearly different things); skip the rest.
4. **Read the music.** Find the onsets (the audible hits she cuts on), the beats and the sections (intro,
   build, drop, outro) with librosa (`onset_detect`, `beat_track`; sections from changes in loudness). If she gave only a
   tempo, plan on that beat grid and leave a music slot. Write the grid to `_claude/beats.json`.
5. **Plan the edit** following the style: the story order (e.g. arrival → details → people → peak →
   closing/logo), shot lengths on the beat grid, where the energy peaks, variety of subject and shot size.
   **The song sets the pace** (style §2): an upbeat song gets one shot per beat or faster, even for food;
   2 beats per shot only for calm songs. Count the slots this gives (song length ÷ shot length).
   Pick the best part of each chosen clip. **Never reuse a clip**, not even another moment of it: she
   notices. Stay inside the chosen group (don't pull in shots from another group, e.g. desserts into a
   mains video). If there are fewer clips than slots, **make the video shorter**: cut the song to fit
   (end on a phrase, fade the music out) and tell her in one line ("⚠️ only 10 clips, so it's 8 s").
   Don't ask, and never slow the cutting down to fill the song. Slow clips down where it fits the shot and the music (calm
   moments, pours, flames, movement that looks better slower); use the 50/60 fps clips for this.
6. **Write the edit list** (`_claude/edl.json`): every shot on the main track back to back, the music on an
   audio track from 0. Clip audio is usually muted (`"gain": 0`) unless the style says otherwise.
7. **Build** the CapCut project (SKILL.md → "Building the CapCut project"), named
   "<Client> - <event> - v1".
8. **Self-check** against the style checklist.
9. **Deliver** in the SKILL.md → "Talking with Lior" format (to the point): the project name, what still needs her (speed ramps, transitions, music if
   missing, logo), where the notes are.

Revisions: SKILL.md → "Revisions".

## Known gaps (for this type)
- Slow motion / speed ramps: the builder plays everything at 1.0×. List wanted speed changes in the notes
  until speed is added to the builder and tested in CapCut.
- No catalogue or beat-grid script yet: do steps 2–3 with ffmpeg / `contact_sheet.py` / librosa directly.
  Turn them into scripts once the steps are settled.
