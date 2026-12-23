# Video type: Explanation (סרטון הסבר)

Someone talks to camera from a script, with b-roll. Inputs from Lior: **the script + the raw clips**
(plus optional client footage, logo, music). Styles for this type:

| Style | File | Use for |
|---|---|---|
| Marketing UGC (default) | `../styles/marketing-ugc.md` | an expert/business owner explaining one topic, with b-roll |

Read the chosen style file fully before planning the edit.

## Workflow
Work in a folder `_claude/` next to the footage (transcripts, edit list, cards, prompts, SRT, notes).

1. **Collect.** Find the raw clips, script (text, doc, pasted text or a photo of the page), and any extras
   (client b-roll, logo, music, SFX). Check every clip as in SKILL.md → "Media checks".
2. **Transcribe** every raw clip with word timings (`scripts/transcribe.py`, Hebrew model by default). Run
   long clips in the background.
3. **Script.** Clean the script into one sentence per line (fix spelling; Hebrew speech-to-text often hears
   ע as א, e.g. "אור" for "עור" — the script is the truth). Run `scripts/match_script.py` to list every take
   of every line with a match score. No script? Reconstruct it from the takes the crew approved and the
   final repeated version of each line, and mention that in the notes.
4. **Choose takes** following the style's rules. Check eye contact / paper in hand with
   `scripts/contact_sheet.py`, and set exact in/out points with `scripts/show_words.py`.
5. **Plan the edit**: framing and camera moves per section, b-roll blocks and what each clip shows,
   transitions, music, end card. Get the face position for framing from `scripts/face_focus.py`.
6. **Write the edit list** (`_claude/edl.json`, schema at the top of `scripts/build_capcut_draft.py`).
   B-roll without real footage → `scripts/make_card.py` placeholder + prompt; save all prompts to
   `_claude/broll_prompts.txt`. Even out voice levels with `scripts/loudness_gains.py`. Captions → SRT.
7. **Build** the CapCut project (SKILL.md → "Building the CapCut project"), named
   "<Client> - <topic> - v1".
8. **Captions.** Every explanation video gets word-by-word captions in one of her caption styles
   (`styles/captions.md`). Ask which one ("the green one / the white one", and the colour), then add them
   to the built project with `scripts/captions.py` → `capcut_project.py edit` (CapCut quit first).
9. **Self-check** against the style checklist before telling her it's ready.
10. **Deliver** in the SKILL.md → "Talking with Lior" format (to the point): the project name to open, what still needs her (transitions to apply,
   AI clips to generate, music/logo if missing), and where the prompts/SRT are.

Revisions: SKILL.md → "Revisions".
