# Style: Marketing UGC

A business owner or expert talks straight to camera in their own space, explaining one topic from a
script. The goal is a polished, credible short (Reels / TikTok / Shorts) that still feels personal.
Everything here was **measured** from Lior's finished reference video (frame-by-frame framing analysis,
audio aligned to the raw clip, the music/SFX bed isolated by subtracting the voice). Treat the numbers as
her taste, not as a template to paste: every video should *feel* like this, not *be* this.

Contents: 1 Reference timeline · 2 Story & takes · 3 Speech timing · 4 Framing · 5 Camera moves ·
6 Transitions · 7 B-roll · 8 Sound · 9 Colour · 10 Captions · 11 End card & export · 12 EDL recipes ·
13 Quality checklist

---

## 1. The reference video at a glance (62 s, 14 script lines, one raw clip)

| Final time | What's on screen | Framing / move | Cut into it |
|---|---|---|---|
| 0.0–1.5 | Speaker, hook question ("why is this treatment best in winter?") | Wide 1.00, static | starts on the first word at 0.0 s |
| 1.5–2.9 | Same take | **Punch-in** 1.00→1.49 animated in ~0.2 s on the key words ("in winter"), then hold | – |
| 2.9–5.6 | B-roll block 1: treatment close-up (gloved hand + laser handpiece, stock/AI, not the speaker) and a laser micro-dot grid macro, 2 clips × 1.3 s | – | hard cut |
| 5.6–18.4 | Speaker, **one continuous 15 s take** covering 3 script lines | **Slow push-in** 1.00→1.31, linear, centred | hard cut back from b-roll |
| 18.4–30.7 | B-roll block 2: 7 clips × 1.2–1.9 s, each illustrating the exact words (wrinkles → eye wrinkles macro; "fills from within" → 3D light beams in skin layers; texture → skin macro; tightening → jawline with lifting grid; pores → nose close-up) | – | hard cuts; one quick dissolve, one morph |
| 30.7–36.3 | Speaker, 2 takes (question + "first reason") | Static **medium 1.28** | **transition + whoosh** between takes |
| 36.3–41.7 | B-roll block 3: blazing sun with lens flare (3 s) → glitch-stretch → face with pigmentation (2.2 s) | – | hard cut (+ soft hit) |
| 41.7–55.1 | Speaker, 4 takes (end of reason 1, reason 2 title, reason 2 body, collagen) | Static medium 1.28 | transition + whoosh at every cut |
| 55.1–62.2 | Speaker, closing line | **Faster push-in** 1.05→1.42 over 7 s, panning to keep face centred | transition + whoosh |
| 62.2–63.1 | End card: brand logo on soft beige marble | – | whoosh |

Totals: talking head ≈ 67 %, b-roll ≈ 33 % (20 s) in **3 blocks**, 13 voice edits, playback speed 1.0.

## 2. Story & take selection

- **Follow the script exactly, in order.** The script is the client-approved text; drop anything the
  speaker said that isn't in it (extra explanations, false starts, crew talk), even if it's good.
- For each script line, list every take (`match_script.py`) and choose by, in order:
  1. **Complete and faithful** to the script wording (small natural paraphrases are fine).
  2. **Fluent**: no stumble, restart, or sentence-final pitch that sounds unsure.
  3. **Eyes to camera, no paper in hand** (check with `contact_sheet.py`). A great-sounding take where
     she reads from paper is still usable *if* the line will be covered by b-roll.
  4. **Crew approval right after** ("מעולה", "מושלם/ת", "יופי", "זה טוב") is a strong signal; the
     last take before the crew moves on is usually the keeper.
- **Prefer one continuous take across several lines** when the speaker delivered them in one go.
  Lior used a single 15 s take for three lines rather than assembling three "best" fragments — continuity
  of voice and energy beats micro-perfection.
- Use a pickup (a re-said fragment) only when the flaw is clearly audible. Lior kept an ending the crew
  called "not great" because it sounded fine in context.

## 3. Speech timing

- **Never change speed** (measured 1.00×). The pace comes from cutting, not from speeding up.
- **First word at 0.0 s.** No lead-in, no silence, no title card before the hook.
- Gaps between sentences: **0.12–0.24 s** (median ≈ 0.17 s). Everything longer gets trimmed.
- Inside a take, trim pauses longer than ~0.3 s down to ~0.15 s (Lior removed three 0.15–0.4 s pauses
  inside one sentence). Hide these micro-cuts under b-roll or under a cut with a transition.
- Cut ~0.05–0.1 s before the first word and ~0.08 s after the last, so breaths and consonants aren't clipped.

## 4. Framing — the speaker is always the centre

- Source is 4K vertical (2160×3840) into a 1080×1920 canvas, so zooms up to 2.0× cost no quality.
- Three framings only:
  - **Wide 1.00** – the opening seconds only.
  - **Medium ≈ 1.28** – the workhorse for explanatory/list sections.
  - **Tight ≈ 1.49** – emphasis moments (reached by an animated punch-in, never by a cut).
- **Zoom about the centre of the frame, leaning toward the face.** Measured: at 1.28 the frame centre sits
  ~0.7 % above the source centre; at 1.49 it shifts ~2 % sideways, about halfway toward the face (face at
  0.557 → frame centre 0.522). The speaker's body stays in the middle, the face is the visual centre,
  natural headroom is kept (face in the upper third). **Never top-align a zoom** — it leaves the speaker
  small at the top with dead space below and looks wrong. In the EDL give `focus` from `face_focus.py`
  (≈ `[0.5 + 0.5·(face_x − 0.5), 0.49]`) and let the builder compute and clamp the position.

## 5. Camera moves — zoom changes only with a new thought, and always animated

1. **Emphasis punch-in** (1–2× per video, typically in the hook): hold, then animate to ~1.49 over
   **0.2 s** on the key word, then hold to the end of the take. Ease-out feel; no motion blur needed.
2. **Slow push-in** on long continuous statements (6–16 s): linear zoom **1.00→~1.31 (~2 %/s)**. The
   **closing line** gets a stronger one: **1.05→~1.42 over ~7 s (~5 %/s)** with the position tracking
   the face — it gives the ending lift.
3. **Static medium 1.28** for the list/"reasons" part: consecutive takes are cut at the *same* scale and
   the cut is dressed with a transition (§6) rather than with a zoom change.

Don't zoom in or out mid-sentence at random, and don't jump-cut between different zoom levels; a change
of framing marks a new idea or a follow-up sentence and happens as an animation.

## 6. Transitions

- **Every talking-head → talking-head cut gets a short transition (3–4 frames ≈ 0.10–0.13 s) and a whoosh.**
  Alternate between:
  - **Zoom-blur pull-in**: the outgoing shot rushes in with radial/motion blur, the incoming one settles
    from slightly wider (~1.25 → 1.28) — CapCut "Pull in" / "Zoom" family, shortest duration.
  - **White light wipe**: bright white panels sweep across for 2–3 frames — CapCut "Flash"/white "Wipe"/light-leak family.
- **Cuts into and out of b-roll are hard cuts** (no transition). Inside a b-roll block, mostly hard cuts on
  word boundaries, with at most one quick dissolve/morph or glitch-stretch for variety.
- The builder can't create CapCut transitions yet (they need CapCut's own effect files). List each
  transition (time + type) in the delivery notes so Lior can apply them in a few clicks — or, once she has
  saved a project with her favourites, harvest them (see `references/capcut-draft-format.md`).

## 7. B-roll: when to show the speaker and when to show the thing

Lior edits with two goals in mind:
- **Show, don't make them imagine.** When the words name something you can see, put that thing on screen.
- **Variety.** Viewers get bored looking at one unchanged picture.

The patterns below come from matching each shot in her reference video to the words spoken under it
(table 7.4). **They are tendencies, not laws.** Use them as a starting point and use your judgment:
- **Lior likes to experiment.** A choice that breaks a pattern on purpose is fine when it serves the video.
- **Go for the meaning, not the literal word.** Don't illustrate a word just because it is a noun. If a
  literal visual would look odd, obvious or off-topic, choose a visual that carries the idea, or stay on
  the speaker.
- When you depart from a pattern, note it briefly in `notes.md` so Lior can see the choice.

### 7.1 What are the words doing? (her usual choice)

| The words… | She usually shows | Reference examples |
|---|---|---|
| **Name a visible thing**: the device or technology, a skin problem, a body part, the sun | **B-roll of that thing** | the treatment's name → laser handpiece on a face · "wrinkles" → eye wrinkles · "scars" → acne-scar macro · "open pores" → nose/pores · "in the sun" → sun · "pigmentation" → freckled cheek |
| **Describe what happens inside the skin or body**: a process the camera can't film | **3D/AI visualisation of the process** | "works in a smart way" → laser micro-dot grid on skin · "fills them from within" → light beams entering skin layers, then glowing collagen columns · "tightens and firms" → lifting grid on the jawline |
| **Describe a change or result** | **The change on screen**: before→after, a morph or a light sweep | "improves uneven skin texture" → rough texture with a light sweep, then smooth skin |
| **Open a list** ("what does it treat?") | Start the b-roll block **on the question**, with the first item's visual | eye wrinkles start on the question, 1.6 s before "wrinkles" |
| **Hook, a framing question, signposting** ("so why…?", "the first / second reason") | **Speaker** | 0–3 s, 30.7–36.3 s, 43.6 s |
| **Reasons, opinion, reassurance, feelings** ("more comfortable", "no overheating or sweat", "takes time") | **Speaker**. Trust comes from her face. | 41.7–55.1 s |
| **Closing promise / call to action** | **Speaker**, with a push-in | 55.1–62.2 s |

Rule of thumb: **the speaker carries the *why*, and b-roll shows the *what* and the *how***.

**She tends not to repeat a visual.** If a process was already shown, she usually explains it on camera next time.
At 5.6–18.4 s she explains the micro-dots on her face, because the dot grid was shown 2 s earlier. The
collagen line at 52.6 s stays on her because collagen was shown at 21.9 s.

### 7.2 Variety: keep the picture changing

- **In the reference, nothing stays unchanged on screen for more than ~6 s.** Long speaker stretches usually get one of these:
  - a cut to another take with a transition (§6), every **2–6 s**
  - a continuous **push-in** when one take runs longer (her 12.8 s and 7.1 s runs both move the whole time)
  - a punch-in on a key word
- **B-roll clips last 1.2–3.2 s** (most are 1.3–1.9 s), and the clip changes when the words change. Most
  clips also move inside the shot: an animation, a light sweep, a morph, a slow drift.
- **Alternate speaker and b-roll.** There are three b-roll blocks, and between them she is back on camera.
  Her face always opens and closes the video.
- **Budget: b-roll ≈ ⅓ of the runtime.** In the reference it is 20.3 s of 62 s. A short block when the
  technology is introduced, the longest block over the list of benefits, one block for a vivid reason.
  Don't cover every noun: if b-roll would run past ~⅓, keep the visuals for the most concrete items.

### 7.3 Cut timing and source

- She usually cuts to the visual **on its word or up to ~0.5 s before it**, rarely after. Return to the speaker on a
  sentence boundary.
- **Source.** In the reference all b-roll is generic or AI footage. None of it was filmed in the speaker's
  clinic. The treatment close-up (gloved hand, laser handpiece) is stock-style footage, not the speaker
  herself. If the client supplies their own treatment footage, use it for the "names the device/treatment"
  rows. Otherwise use AI clips for everything.
- Look: bright, clean, warm-neutral, premium beauty-commercial, no text inside b-roll.
- B-roll also covers practical problems: reading from paper, a weaker delivery, a micro-cut inside a take.
  This is a reason to place b-roll **only where the words also justify it** (7.1).
- Without an AI video tool connected, place `make_card.py` placeholders with a ready-to-paste English
  prompt (end prompts with "vertical 9:16"), and save all prompts to a text file for Lior.

### 7.4 Reference: every shot and the words under it

| Time | Shot | What's said (summary) |
|---|---|---|
| 0.0–3.0 | Speaker, punch-in at 1.6 | hook: why this treatment suits winter |
| 3.0–4.3 | Gloved hand + laser handpiece on a face | the treatment's name |
| 4.3–5.6 | Micro-dot laser grid on a cheek | how it works |
| 5.6–18.4 | Speaker, one take, slow push-in | how it works (one long explanation) |
| 18.4–19.9 | Eye wrinkles macro | what does it treat? |
| 19.9–21.6 | 3D light beams into skin layers | wrinkles |
| 21.6–23.5 | 3D glowing collagen columns (morph) | fills them from within |
| 23.5–25.3 | Rough texture + light sweep → smooth skin | improves uneven texture |
| 25.3–26.5 | Acne-scar / pore macro on a cheek | treats scars |
| 26.5–27.5 | Pore macro with glowing dots | tightens |
| 27.5–29.2 | Jawline with a lifting grid | firms the skin |
| 29.2–30.7 | Nose/cheek close-up | open pores |
| 30.7–36.3 | Speaker, 3 takes with transitions | why autumn/winter? reason 1: less UV |
| 36.3–39.5 | Sun with lens flare | skin is more exposed in the sun |
| 39.5–41.7 | Freckled / pigmented face | pigmentation after treatment |
| 41.7–55.1 | Speaker, 4 takes (1.9 / 2.8 / 6.3 / 2.4 s) | skin is protected in winter; reason 2: cool weather; collagen takes time |
| 55.1–62.2 | Speaker, closing push-in | closing promise: fresh, healthy, glowing skin |
| 62.2–63.1 | End card | – |

## 8. Sound

- **Voice first.** Final mix ≈ **−11 LUFS integrated**, peaks limited near 0 dBFS; voice alone ≈ −12 LUFS
  (`loudness_gains.py --target -12` evens out the takes).
- **Music bed**: one continuous soft, tonal track (plucks/piano/pad, sustained notes), ~144 BPM
  (or half-time feel ~72), starting with the first word and running under everything, **~20 dB under the
  voice** — you feel it more than hear it. It never ducks out; it fills the tiny gaps.
- **SFX**: a short **whoosh (0.1–0.2 s, ~8–10 dB under the voice) on every talking-head transition**, a
  whoosh into the end card, and occasionally a soft hit on a hero b-roll cut (e.g. the sun). Nothing else —
  no pops or dings on words.
- If Lior has a music/SFX folder, use it; otherwise leave an empty music slot and say so.

## 9. Colour

- **No grade.** The finished video's colour matches the camera file (measured: same brightness, contrast,
  saturation and skin tone). The look comes from bright, even, white-clinic lighting. Don't add filters
  or LUTs; just choose b-roll that matches: bright, warm-neutral, clean whites.

## 10. Captions

- Not burned in for this style — Lior adds captions afterwards in another program. Deliver a **.srt**
  with spelling taken from the script (not from speech-to-text), short 2–4 word chunks.

## 11. End card & export

- End card: client logo on a soft beige/marble texture, **~0.9 s**, hard cut ~0.2 s after the last word,
  with a whoosh. Use the client's logo file; otherwise a placeholder card.
- Export: 9:16, 30 fps, highest resolution CapCut offers (Lior exports 8K HEVC ~80 Mbps; at least 4K).
- Typical length: **55–70 s** for a 12–15-line script.

## 12. EDL recipes (for `build_capcut_draft.py`)

```json
{"src":"A","in":87.70,"out":90.80,"focus":[0.52,0.49],
 "scale_keys":[[0,1.0],[1.45,1.0],[1.65,1.49]]}                 // hook + emphasis punch-in
{"src":"A","in":113.40,"out":129.00,"focus":[0.50,0.49],
 "scale_keys":[[0,1.0],[15.6,1.31]]}                            // slow push-in across one long take
{"src":"A","in":378.30,"out":381.14,"focus":[0.50,0.49],"scale_keys":[[0,1.28]]}  // static medium
{"src":"A","in":811.40,"out":818.70,"focus":[0.50,0.49],
 "scale_keys":[[0,1.05],[7.3,1.42]]}                            // closing push-in
```
Overlays (b-roll) sit on top at timeline times with `"volume": 0`. Audio items: the music bed
(`"volume"` ≈ 0.1 to sit ~20 dB under the voice) and one whoosh per talking-head transition starting
~0.05 s before the cut.

## 13. Quality checklist (run it before delivering)

- [ ] Script order kept; nothing off-script; every line present.
- [ ] First word at 0.0 s; no gap > 0.25 s anywhere; speed 1.0.
- [ ] Hook and closing line on the speaker's face; hook has a punch-in on its key words.
- [ ] Speaker centred in every frame — no top-aligned or off-centre crops, no empty edges.
- [ ] Zoom changes only at new thoughts, always animated; static 1.28 through list sections.
- [ ] Every talking-head cut has a transition + whoosh noted/placed; b-roll cuts are hard.
- [ ] B-roll ≈ ⅓, in 2–3 blocks, no paper visible anywhere.
- [ ] B-roll choices follow §7.1 by meaning, not word by word; any deliberate departures are noted.
- [ ] No long stretch where the picture doesn't change (about 6 s or more).
- [ ] Music bed under everything, far below the voice; voice levels even.
- [ ] End card present; SRT spelled from the script.
