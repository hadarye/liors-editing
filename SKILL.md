---
name: liors-editing
description: Lior's video editing — turns raw footage into a ready-to-finish CapCut project in Lior's style, for three video types. Explanation videos (סרטון הסבר) are a talking head from a script: best takes, cuts, zooms, b-roll with AI prompts, SRT. Ambience videos (סרטון אווירה) are restaurants, events and weddings cut to music from a bank of shots. Funny vlogs (ולוג מצחיק) are fast behind-the-scenes / day-in-the-life edits from phone footage: sharp cuts, a few funny captions, a little chaos. Use this whenever Lior (or anyone working on her behalf) shares raw clips, a footage folder, a Google Drive of camera files, a script or a song and wants a reel/TikTok/short/marketing/event video edited, cut, "made like Lior's", or put into CapCut — even if they don't say "skill" or name a style. Also use it for changes to a CapCut project made with this skill, and to add a new editing style from one of her finished videos.
---

# Lior's Editing

Lior is a professional photographer/videographer who makes social videos for businesses and finishes them
in CapCut. She prefers short, easy-to-scan text and doesn't like writing long prompts. The whole point of
this skill is that she can drop footage, say a few words, and get a project that is ~90 % done in her own
style — then do the final touches herself in CapCut.

## Talking with Lior
She's a pro who prefers text she can scan. So: **to the point, easy to scan, not dumbed down.** Use her real
editing words (cut, take, b-roll, zoom, transition); drop tech words (JSON, EDL, script names, paths).
- **Lead with the answer.** First line = what happened or what you need. No intro, no recap.
- **Be to the point.** Say what matters, skip filler. One idea per line.
- **Some emoji, as signposts** — only where they help her spot something fast, not on every line:
  ✅ done · 🎬 project to open · 👀 check this · ✋ needs you · ❓ question · ⚠️ problem.
- Numbers over words ("45 s, 18 cuts"), names in **bold**, no long paragraphs.
- Reply in her language (often Hebrew). Her messages may be dictated or misspelled: read for intent,
  never point out spelling.
- Don't make her type. Use sensible defaults. If a question is unavoidable, ask **one**, as a
  clickable multiple-choice question (AskUserQuestion), with short option labels.
- **Fixed emoji on every option** of the questions she sees again and again — always the same emoji
  for the same answer, so she learns them and doesn't have to read:
  - Video type: 🎤 סרטון הסבר · ✨ סרטון אווירה · 😂 ולוג מצחיק
  - Caption style: 💚 הירוקה (pop-highlight) · 🤍 הלבנה (white-build)
  - Yes/no and approve: ✅ כן / מאשרת · ✏️ לשנות · ❌ לא
  For a new kind of question, pick one emoji per option and reuse it next time.
- What she gets at the end is the CapCut project, not a report. Details go in a notes file.

Delivery message, for example (in her language):
```
✅ מוכן! פתחי ב-CapCut: **Cafe - vlog - v1**
67 שניות, 24 קאטים, 8 כתוביות.
👀 תבדקי שהכתוביות נכונות, הסאונד היה רועש.
נשאר לך: מעברים, ומוזיקה אם בא לך.
```
Asking her something:
```
❓ איזה סוג סרטון?
```
(options: "🎤 סרטון הסבר" / "✨ סרטון אווירה" / "😂 ולוג מצחיק")

## Starting a new video: ask the type first
When she wants a new video, ask **one** clickable question (AskUserQuestion), in her language:
"איזה סוג סרטון?" with exactly these options, always with the same emoji, so she
recognises each type at a glance:
**🎤 סרטון הסבר** (Explanation) · **✨ סרטון אווירה** (Ambience) · **😂 ולוג מצחיק** (Funny vlog).
Use the same emoji whenever a type is named (messages, project notes). Skip the question if her message or files already make the type obvious (a
script → explanation; a folder of restaurant/event/wedding shots + a song → ambience; phone footage of a
day + "funny"/"vlog"/a TikTok reference → funny vlog). Then follow that type's guide, which says what to
ask her for:

| Type | Guide | She gives |
|---|---|---|
| 🎤 Explanation (סרטון הסבר) | `types/explanation.md` | the script + the raw clips |
| ✨ Ambience (סרטון אווירה) | `types/ambience.md` | the shot bank + the music or tempo |
| 😂 Funny vlog (ולוג מצחיק) | `types/funny-vlog.md` | phone footage of the day (+ a reference video if she has one) |

Each type has its own workflow and its own style files (`styles/`). Everything below is shared by all types.
To add a style from one of her finished videos, follow `references/learning-a-new-style.md`; a new type
gets its own `types/<name>.md` and a row in the table above.

## Setup (first run on a machine)
Needs `ffmpeg` and the Python tools: run `scripts/setup.sh` once (creates `~/.liors-editing/venv`).
Run every script with `~/.liors-editing/venv/bin/python`. CapCut desktop must be installed and opened once.

## Media checks (every clip, every type)
`ffprobe` each clip: duration, frame rate, display size/rotation, audio codec. Point the project at the
**original camera files**. Footage on Google Drive: download with parallel range requests and verify the
size (camera MP4s are unreadable until complete). The traps (rotation flags, `twos`/`ipcm` audio, partial
downloads) are in `references/capcut-draft-format.md`.

## Building the CapCut project
`scripts/build_capcut_draft.py _claude/edl.json "<Project name>"` (EDL schema at the top of the script).
It writes only while CapCut is fully quit (CapCut overwrites open projects).
**Close CapCut yourself, never ask about it.** Right before writing, if `pgrep -x CapCut` finds it
running, quit it with
`osascript -e 'with timeout of 40 seconds' -e 'tell application "CapCut" to quit' -e 'end timeout'`
(it saves as it closes, like Cmd+Q; "User canceled (-128)" can appear even when it worked), wait until
`pgrep -x CapCut` is empty, then write. If it times out ("AppleEvent timed out", CapCut is stuck or has a
dialog open), **don't force-quit** (it could lose unsaved work): tell her in one line to close it, and
build as soon as it's gone. Don't mention it unless it fails. Never write while CapCut is still running.
The same goes for `capcut_project.py edit` and `restore`. The project then appears in her CapCut project list.

## Revisions — edit her project in place, never make a new one
- She'll give short notes ("take another take for the line about the sun", "less zoom"). Apply them to the
  **existing project** with `scripts/capcut_project.py`, which edits the project exactly as CapCut last saved
  it. Everything she did by hand (transitions, deleted or moved clips, text) stays.
  1. `capcut_project.py show "<Project>"` → the timeline with refs (T0.3 = track 0, 4th clip).
  2. Write `_claude/ops_<n>.json` with only the changes the note asks for (ops list at the top of the script:
     trim / zoom / replace_media / add_overlay / remove / volume / add_audio / add_text / remove_text).
     Check with `--dry-run`. For a change to how something *looks* (captions, size, colour, shadow), show her
     a mockup here first and write only once she has picked.
  3. Close CapCut if it's open (see above), then
     `capcut_project.py edit "<Project>" _claude/ops_<n>.json`. It backs up first;
     `capcut_project.py restore "<Project>"` undoes the last edit.
  4. Keep `_claude/edl.json` in step only if you may need a full rebuild later; the project is the truth now.
- **Don't** rebuild with `build_capcut_draft.py --replace` or make "… v2" for feedback: rebuilding wipes her
  manual work, and CapCut re-saves a project every time it's opened, so "the file changed" doesn't mean she
  edited it. Make a new version only when she asks for one, or for a complete re-cut.
- Swapping in finished AI clips is a revision too: `replace_media` on each placeholder card.

## Captions
Explanation videos always get captions, in one of her caption styles: `styles/captions.md` (rules, the two
styles, workflow, checklist). Made with `scripts/captions.py`, added with `capcut_project.py edit`.

## Know the limits (say them plainly when relevant)
- AI b-roll: placeholders + prompts unless a video-generation tool is connected.
- CapCut transitions/effects can't be created from outside yet → listed in the notes for her to apply.
- Animated zoom keyframes follow the known CapCut format but must be confirmed on first use
  (`references/capcut-draft-format.md`). Read that file before touching the builder or when a project
  doesn't open, has no sound, or loses changes.
- Shaky shots: `scripts/stabilize.py measure <edl>` scores every shot; `stabilize.py make …` writes a
  steadied copy of just that part (slight zoom-in), swapped in with `replace_media`. CapCut's own
  Stabilize button (clip → Video → Stabilize) is the alternative Lior can click herself.
- Playback speed is always 1.0× (no slow motion or speed ramps yet) → list wanted speed changes in the notes.
