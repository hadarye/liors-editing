# Caption styles (כתוביות)

Every explanation video gets captions. Lior has two caption looks so far, measured from her finished videos
(Dec 2026) and tuned with feedback. Ask her which one, using these names and a one-line description, with the fixed emoji
(SKILL.md → "Talking with Lior"): **💚 הירוקה** / **🤍 הלבנה**. She can
also change the highlight colour (e.g. "the green one but light blue").


## Rules for both styles

**Timing and grouping**
- **Word by word.** Each word appears the moment it is said. The caption builds up, then clears for the next one.
- **Short captions:** one short phrase (2–6 words). A new caption starts at a sentence end, a comma, a pause or a cut.
- **Never end a caption or a line on a word that leans on the next one** (את, לא, של, עם, מאוד, הכי, יותר…).
  "לא / אחיד" and "את / העור" read badly; keep such pairs together.
- No one-word leftovers at the end of a sentence; spread the words evenly over the captions.

**Layout**
- **Two lines at most.** Line 1 is smaller. Line 2 is about 1.5× bigger and holds the last word or two, so the
  words that land the point are the big ones.
- **Words never move.** A new word is added after the previous ones; nothing already on screen shifts.
- **Same place every time.** Every caption starts at the same right edge and the same height.
- **Tight box.** Lines are short enough that the box is barely wider than the longest caption (a box much
  wider than the text was rejected).
- **Tight line spacing:** the two lines sit close together, almost touching.
- **Right-aligned** (Hebrew).

**Look**
- **Font: Rubik Bold** (in CapCut's font library). Big and heavy: line 1 is about half the frame width.
  Small or thin captions were rejected.
- White text, **light, crisp drop shadow**: ~35% black, no blur, small offset down-right. Dark or
  spread-out shadows were rejected twice. No box, no outline.

**Text**
- Spelling comes from the script. Speech-to-text mishears brand words and terms ("פרקשנל", "UV", "העור").
  Where she ad-libs, caption what she said.
- No full stops or commas on screen; "?" and "!" stay.
- Captions stay on over b-roll too.

## 1. `pop-highlight` — "the green one" (event video)
- **The newest word is in colour**; the rest of the caption is white. When the next word comes, the previous one
  turns white. Her colour there: light pastel green **#B2DE8C** (the client's brand colour).
- Position: lower middle, about **68% down** the frame (over the chest of a speaker in a medium shot).
- Lively; good for events, brands and energetic speakers.

## 2. `white-build` — "the white one" (chef / kitchen video)
- All white, no colour. Line 1 small and light; line 2 bigger and bold.
- Position: a bit higher, about **55–60% down**, under the speaker's face.
- Occasionally one big word alone in the middle for a punchline ("טעים", "יאללה").
- Calmer; good when the picture is busy or colourful.

## Colour
If she names a colour, use it. Otherwise pick one that fits the client's brand and reads on the footage.
Light blue used on an earlier explanation video: **#8FD3F7**.

## Workflow
1. Ask which style and colour.
2. `scripts/captions.py "<Project>" --transcript <cam>.json --script script.txt --style pop-highlight
   --color "#8FD3F7" -o _claude/captions_ops.json --mockup _claude/caption_mockups`
3. Read the caption list it prints: fix bad breaks and spelling before anything else.
4. **Show her a mockup first** for any change to the look (size, font, shadow, colour). Put options side by
   side with her reference video. Only write to CapCut once she has picked.
5. `capcut_project.py edit "<Project>" _claude/captions_ops.json --dry-run`, then write (CapCut must be quit;
   see SKILL.md). Re-running replaces the earlier captions (they are tagged), it never stacks them.
6. Ask her to check in CapCut: size, font, shadow, and that words appear one by one without moving.

## Checklist
- [ ] Every word appears when it is said; spelling matches the script.
- [ ] No caption or line ends on a clingy word; no one-word leftovers.
- [ ] Two lines max, line 2 bigger; lines close together; box barely wider than the longest caption.
- [ ] Rubik Bold, big; white with the light crisp shadow; highlight colour on the newest word (pop-highlight).
- [ ] Words never move, and every caption sits at the same right edge and height.

## How it's done (technical)
- **Words never move:** every step holds the whole caption, and words not said yet are fully transparent
  (per-word alpha).
- **Same place every time:** CapCut centres a text box on its position, and the box is as wide as its longest
  line. So line 1 is padded with invisible letters to one common width, and captions with one line get an
  invisible line 2. Widths are measured with the real font (Rubik has no kerning). The unknown CapCut
  size-to-pixel factor is the same for every caption, so it cancels out.
- **Shadow:** per-word `shadows` in the text styles, with the material's own `has_shadow` off. Both together
  draw the shadow twice. CapCut's `diffuse` spreads much more than it looks; keep it at 0.
- The formats follow pyCapCut (github.com/GuanYixuan/pyCapCut, `text_segment.py`).
- **Font:** Rubik Bold from CapCut's font cache (`FONT` in captions.py). If that file isn't on the computer,
  CapCut shows its default font; then she selects all caption clips and picks Rubik once.
- Sizes (12 / 18), line spacing (-0.08), max line width (`MAX_LINE`) and position live in `STYLES` /
  constants in captions.py. Change them there, not by hand in CapCut.
