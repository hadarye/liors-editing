# CapCut project files — what we know and the traps we hit

Tested with **CapCut desktop 9.9.0 on macOS** (international version). Project files are plain JSON
(not encrypted). Re-check this file if CapCut updates and something stops opening.

## Where projects live
- macOS: `~/Movies/CapCut/User Data/Projects/com.lveditor.draft/<Project Name>/`
- Windows: `%LOCALAPPDATA%\CapCut\User Data\Projects\com.lveditor.draft\<Project Name>\`
- The project list is `root_meta_info.json` in that folder (`all_draft_store`, newest first).
  A project only shows up in CapCut if it is registered there.

## Copies of the timeline (CapCut 9.9+, format 195)
After CapCut opens a project it keeps the timeline JSON in **four identical files**: `draft_info.json`,
`template-2.tmp`, and the same two inside `Timelines/<main_timeline_id>/` (id in `Timelines/project.json`).
`draft_info.json.bak` (in both places) is the *previous* save, used for crash recovery. CapCut also re-saves
the project on every open, even with no changes. To edit a saved project, write all four copies and remove
the `.bak` files, as `capcut_project.py` does (it backs everything up first).
Not yet confirmed which copy CapCut actually loads; writing all of them avoids depending on it.

## Files the builder writes
`draft_info.json` (the timeline; also copied to `draft_content.json` for older builds),
`draft_meta_info.json` (id, name, imported media list), `draft_settings`. On first open CapCut adds its
own files (`.locked`, `draft_info.json.bak`, `template-2.tmp`, `Resources/`, …) and upgrades the format
(`new_version` 139 → 164 → 195). That upgrade is a good sign: it means CapCut accepted the project.

## Traps (each one cost us a round-trip)
1. **CapCut overwrites projects that are open.** If a project is open (a `.locked` file exists in its
   folder) or CapCut is running, edits made from outside are lost: CapCut saves its in-memory copy over
   them and can restore from `draft_info.json.bak` / `template-2.tmp`. Only write while CapCut is fully
   quit (Cmd+Q). The builder refuses otherwise, and `--wait` waits for the quit.
2. **Muted main track inherited from a template.** `config.video_mute = true` or track `attribute = 1`
   mutes the main track. The builder always writes `video_mute = false` and `attribute = 0`.
3. **Audio codec.** Sony XAVC files store PCM as `twos`. Re-muxing with ffmpeg (`-c copy`) turns it into
   `ipcm`, which CapCut can't play (silent video). Point the project at the **original camera files**; if
   you must re-mux, convert the audio to AAC (`-c:v copy -c:a aac -b:a 320k`).
4. **Rotation.** Vertical camera files are often stored 3840×2160 with a 90° rotation flag. Give the
   material its *display* size (`w: 2160, h: 3840`); CapCut handles the rotation.
5. **Partial downloads.** MP4s from cameras keep their index (`moov`) at the end; a half-downloaded file is
   unreadable. Google Drive links: download with parallel range requests; check size before use.

## Coordinates and units
- Times are microseconds. `source_timerange` = which part of the media; `target_timerange` = where on the
  timeline. Main-track segments must be back to back.
- `clip.scale` 1.0 = the source fills the canvas (when aspect ratios match). `clip.transform` is in
  **half-canvas units, +y = up** (x = 1.0 moves the clip right by half the canvas width).
- To keep source point (fx, fy) (fractions from top-left) at the canvas centre at zoom s:
  `tx = −2·s·(fx − 0.5)`, `ty = 2·s·(fy − 0.5)`, each clamped to ±(s − 1) so no empty edge shows.

## Keyframes (animated zoom) — confirmed against a hand-made keyframe (CapCut 9.9, Dec 2026)
Segments carry `common_keyframes`: one entry per property, each with a `keyframe_list` of
`{id, curveType: "Line", time_offset, left_control, right_control, values: [v], string_value: "", graphID: ""}`.
- **`time_offset` is in SOURCE-media time**: `source_timerange.start + offset`, in µs. Offsets counted from
  the segment start (as open-source JianYing tools do) land before the clip's source range and never play
  (cost us v1 and v2 of the first project).
- With `uniform_scale.on = true` (CapCut's default) CapCut keyframes **only `KFTypeScaleX`**; it dropped our
  `KFTypeScaleY` entries when it re-saved. The builder writes ScaleX + PositionX/PositionY.
- `KFTypePositionX/Y` names follow the same pattern but are not yet confirmed from a hand-made sample.

## Transitions, effects, stickers, fonts
These reference CapCut's downloadable effect resources (ids + local cache paths), so they can't be
invented from scratch. Plan for later: ask Lior to save one project with her favourite transitions,
whoosh and font applied; copy those material entries (`materials.transitions`, `audio_effects`, …) into
`assets/capcut_template/` and teach the builder to reuse them. Until then, list them in the delivery notes.

## Template
`assets/capcut_template/` holds a cleaned copy of an app-written project (one video, text and audio
segment plus their helper materials, personal paths and device ids removed). The builder deep-copies
these entries for every new item, which keeps the JSON in the exact shape CapCut expects.
