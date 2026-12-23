# Style: Ambience (סרטוני אווירה)

**Status:** measured from 3 of Lior's finished videos (Dec 2026). The raw shots weren't available, so what
she skips and how much she slows clips down aren't measured yet. Like every style file, these are her
tendencies, not laws: she experiments, and each venue sets its own mood. Match the *feel*, don't copy
numbers.

## 1. The three reference videos

| | A: restaurant, evening | B: noodle dish (restaurant, one dish) | C: brand party |
|---|---|---|---|
| Length | 17.5 s (incl. 1.7 s logo) | 30.3 s | 14.3 s + 7.8 s outro |
| Shots | 12 | 11 | 28 |
| Shot length | 1.1–1.9 s (median ≈ 1.4) | 1.9–4.2 s (median ≈ 2.9) | intro 0.6–1.0 s, then **0.33 s** (10 frames) |
| Music | slow, moody, vocal (~112 BPM) | calm groove (~92 BPM) | upbeat (~92 BPM); cuts on every half beat |
| Mood | candle-lit, dark, warm | bright kitchen, close-up hands | night party, people, dancing |
| Story | wine pour → menu → kitchen/chef → dishes → room → bar → candles/glasses → logo | the dish being made, in order: noodles lifted → plated → sauce → garnish → served | toast "1, 2, 3!" → bar & cocktails → table & food → cheers → DJ → dancing → brand name |

## 2. Pace comes from the venue and the music
- **She picks the music first**, then cuts the shots to it. The song decides the length and the pace.
- Pick the pace by the event's energy and the song: **calm/premium dining ≈ 1–2 s shots, a single
  process (one dish, one cocktail) ≈ 2–4 s, party/brand event ≈ 0.3–0.7 s** (eighth notes).
- **Restaurant dishes (from feedback on a main-courses video, Dec 2026):** 3 s shots felt too long and
  2 s was better. Then on v2 (upbeat party track, 92 BPM, shots ≈1.3 s = 2 beats) she said **"the shots
  are too long for the music, the music is upbeat and the video is too slow"**.
- **So the song's energy wins over the subject.** Upbeat song → **one shot per beat** (≈0.6–0.7 s at
  ~90 BPM) or faster (half beats, like C). 2 beats per shot is only for calm/slow songs. Keep one longer
  closing shot (≈3 s) while the music fades.
- **Never repeat a shot**, not even another moment of the same clip: she notices. Not enough clips for
  one shot per beat → **a shorter video** (cut the song to fit), and say so in one line. Don't slow the
  cutting down instead.
- The pace can change once, with the music: in C the first 3 s run at 0.6–1 s per shot under natural sound,
  then the music drops in and the cuts snap to 0.33 s.

- **Worked example (Dec 2026, liked: "great"):** "Restaurant - Main courses - v3": the party track (upbeat,
  92 BPM), 12.4 s, 14 shots of one beat each (≈0.65 s), no shot repeated. (The dessert shots at its end were a one-off
  test; normally stay inside the group and make the video shorter.)

## 3. Cutting to the music
- **Every cut sits on an audible hit in the music** (an onset: a drum, a pluck, a vocal start). Measured:
  most cuts are within ±0.05 s of an onset, but only loosely on the strict beat grid. So detect onsets
  (librosa `onset_detect`) and cut on the nearest strong onset, rather than counting beats.
- **Cut to the moment inside the shot, not just to the shot.** Most shots have one event: something
  coming into focus, a lift, a pour, a plate sliding in, a hand setting something down and pulling away,
  a camera move starting. Choose the in-point so that event lands on a beat. Save the most satisfying
  event (e.g. a focus pull snapping sharp) for the strongest hit. Find these events by measuring the
  frames (sharpness over time for focus, motion for moves and actions), not by guessing from a thumbnail.
- Fast sections may use a fixed beat subdivision (C: every half beat, 10 frames at 30 fps).
- **Hard cuts only.** No transition effects or whooshes anywhere in the three videos.

## 4. Choosing and ordering shots
- **Open mid-action on a striking detail**, never a wide establishing shot: wine being poured (A),
  noodles lifted out of the pot (B), a group toasting at the lens (C).
- **Something moves in every shot**: pouring, hands working, a flame flickering, people dancing,
  a focus pull from a candle to the chef. A static frame is never used as is.
- **Shots start already moving.** Don't start on the camera's first frames: many clips begin with about
  0.5 s of frozen or settling frames. Start once the motion is underway, so each cut lands in the middle
  of a movement.
- **Spread out shots from the same setup** (the same table, plate or angle). Don't put them back to
  back. If more than about a third of the video would come from one setup, say so and ask for more clips.
- Mostly **close-ups and medium shots** (food, drinks, hands, faces). Wide shots of the room are rare:
  1–2 in the middle, as a breather (A).
- **Order tells a small story.** For a process: strictly chronological, cutting on the action so it reads
  as one continuous movement (B). For a venue: arrival/drink → food and kitchen → the room and the
  people → a calm detail to close (A). For a party: welcome → drinks → table → cheers → DJ → dancing (C).
- **Change subject or shot size at every cut** in montages (A, C). In a process video (B), consecutive
  shots may show the same plate, but the action moves on in each one.
- People: candid, enjoying themselves. At parties, looking and smiling into the lens is welcome (C). In
  calm dining videos, staff and guests don't look at the camera (A).
- Colour stays consistent within a video (A: everything warm and dark). Choose shots that match.

## 5. Ending and branding
- **End on a calm shot with the brand on top.** A: the venue logo over a dark, blurred shot of the room,
  1.7 s. C: the brand name in white over the last (dance) shot, then fade to black.
- C adds a separate 7.8 s outro (Instagram handle). Treat outros like this as client-specific; add one only
  if she gives it.
- A small social handle or watermark may sit on top for the whole video (C). Only add one if she asks.

## 6. Sound
- **Music carries the video.** In C the first seconds keep the clip's own sound (the toast countdown
  "1, 2, 3!") before the music drops in. Use natural sound like this for a moment that says something:
  a toast, a cheer, a sizzle. Otherwise clip audio is muted.
- The music ends with the video (no hard cut mid-note). Fade it under the logo/end card.

## 7. Shot choice and slow motion (from the person who works with her)
- **She first decides what belongs together** (e.g. desserts in one video, main courses in another), then
  picks **the most interesting, visually beautiful shot from each batch** of takes.
- **Slow motion is chosen by feel**: where it fits the shot and the music. B (60 fps) and C's last dance
  shot look slowed down. The usual factor isn't measured; 50 fps footage played at 30 fps is 0.6×.

## 7b. Not measured yet (measure when raw shots of a finished video are available)
- Zooms or reframing added in the edit, and colour grading compared with the raw shots.
- How much of the bank she uses, and what she rejects.

## 8. Quality checklist
- [ ] Pace matches the venue and the song (§2); every cut on a strong onset; hard cuts only.
- [ ] Opens mid-action on a striking detail; something moves in every shot.
- [ ] Each shot's moment (focus pull, lift, put-down, camera move) lands on a beat; the best moment
      is on the strongest hit.
- [ ] No shot starts on frozen or settling frames; every shot is already moving at the cut.
- [ ] Order reads as a small story; no two near-identical shots back to back (except a process, §4).
- [ ] No blurry, shaky or badly exposed moments.
- [ ] Ends calm with the logo/brand (if given) and the music ending cleanly.
