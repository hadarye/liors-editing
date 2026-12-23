#!/usr/bin/env python3
"""Build a CapCut desktop project (draft) from an edit decision list (EDL JSON).

Usage:
  python3 build_capcut_draft.py <edl.json> "<Project Name>" [--projects-root DIR] [--wait] [--replace]

  --wait     wait until CapCut is fully quit before writing (CapCut overwrites projects it has open)
  --replace  overwrite an existing project with the same name (in place)

EDL schema (times in seconds; "src" keys refer to entries in "sources"):
{
  "sources":  {"A": {"path": "/abs/C0172.MP4", "w": 2160, "h": 3840, "dur": 857.76, "audio": true}},
  "main": [                      # main track, played back to back
    {"src": "A", "in": 87.5, "out": 90.8, "gain": 0.8,
     "focus": [0.52, 0.49],      # point of the SOURCE frame (0-1, from top-left) to keep centred; usually the face
     "scale_keys": [[0, 1.0], [1.4, 1.0], [1.6, 1.49]]}   # [time from segment start, zoom]; 1 key = static
  ],
  "overlays": [                  # b-roll / graphics above the main track ("at" = timeline time)
    {"src": "card1", "in": 0, "out": 2.5, "at": 3.0, "volume": 0.0, "focus": [0.5, 0.5], "scale_keys": [[0, 1.0]]}
  ],
  "audio": [                     # music bed, whooshes, pops ...
    {"path": "/abs/music.mp3", "in": 0, "out": 63.0, "at": 0.0, "volume": 0.12, "name": "music"}
  ],
  "captions": [{"text": "...", "start": 0.0, "end": 1.2}],
  "captions_in_project": false,  # marketing-ugc: captions are added later in another program -> SRT only
  "caption_style": {"size": 7.0, "y": -0.42},
  "srt_path": "/abs/out/captions.srt"
}

Coordinates: CapCut clip transform is in half-canvas units, +y = up. Sources are assumed to have the
canvas aspect (9:16), so zoom 1.0 = fills the frame exactly. Framing is always computed from "focus" and
clamped so the frame is never left with empty edges - never top-align a zoom by hand.
"""
import copy, json, os, sys, time, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from capcut_common import (DEFAULT_ROOT, SEC, uid, us, apply_framing, wait_for_capcut_quit)
TPL = os.path.join(HERE, "..", "assets", "capcut_template")

import argparse
ap = argparse.ArgumentParser()
ap.add_argument("edl")
ap.add_argument("name")
ap.add_argument("--projects-root", default=DEFAULT_ROOT)
ap.add_argument("--wait", action="store_true")
ap.add_argument("--replace", action="store_true")
A = ap.parse_args()
edl_path, name, root = A.edl, A.name, A.projects_root
flags = [f for f, on in (("--wait", A.wait), ("--replace", A.replace)) if on]
wait_for_capcut_quit(root, A.wait)
edl = json.load(open(edl_path))

tpl = json.load(open(os.path.join(TPL, "draft_info.json")))
tm = tpl["materials"]
T = {t["type"]: t for t in tpl["tracks"]}

new = copy.deepcopy(tpl)
new["id"] = uid()
for k in new["materials"]:
    new["materials"][k] = []
M = new["materials"]


def first(kind):
    return copy.deepcopy(tm[kind][0])


def refs(kinds):
    out = []
    for kind in kinds:
        m = first(kind)
        m["id"] = uid()
        if kind == "speeds":
            m["speed"] = 1.0
        M[kind].append(m)
        out.append(m["id"])
    return out


VIDEO_REFS = ("speeds", "placeholder_infos", "canvases", "material_animations", "sound_channel_mappings",
              "material_colors", "vocal_separations")
AUDIO_REFS = ("speeds", "placeholder_infos", "beats", "sound_channel_mappings", "vocal_separations")

# ---------------- materials ----------------
vmats = {}
for key, s in edl["sources"].items():
    v = first("videos")
    v.update(id=uid(), local_material_id=str(uuid.uuid4()), material_name=os.path.basename(s["path"]),
             path=s["path"], width=s["w"], height=s["h"], duration=us(s["dur"]),
             has_audio=bool(s.get("audio", True)))
    M["videos"].append(v)
    vmats[key] = v


def video_seg(spec, at, render_index, track_render_index, default_volume):
    s = copy.deepcopy(T["video"]["segments"][0])
    dur = us(spec["out"] - spec["in"])
    vol = spec.get("volume", spec.get("gain", default_volume))
    s.update(id=uid(), material_id=vmats[spec["src"]]["id"], extra_material_refs=refs(VIDEO_REFS),
             source_timerange={"start": us(spec["in"]), "duration": dur},
             target_timerange={"start": at, "duration": dur}, speed=1.0, volume=vol,
             last_nonzero_volume=vol if vol > 0 else 1.0, render_index=render_index,
             track_render_index=track_render_index, track_attribute=0, visible=True, common_keyframes=[])
    apply_framing(s, spec.get("scale_keys") or [[0, spec.get("zoom", 1.0)]], spec.get("focus", [0.5, 0.5]),
                  spec["in"])
    return s, dur


def new_track(kind):
    t = copy.deepcopy(T[kind])
    t.update(id=uid(), segments=[], attribute=0, flag=0)  # attribute bit 1 = muted track: keep 0
    return t


def free_track(tracks, kind, a, b):
    for tr in tracks:
        if all(b <= s["target_timerange"]["start"] or
               a >= s["target_timerange"]["start"] + s["target_timerange"]["duration"] for s in tr["segments"]):
            return tr
    tr = new_track(kind)
    tracks.append(tr)
    return tr


# ---------------- main track ----------------
main = new_track("video")
t = 0
for c in edl["main"]:
    seg, d = video_seg(c, t, 0, 0, 1.0)
    main["segments"].append(seg)
    t += d
total = t

# ---------------- overlays ----------------
over = []
for o in sorted(edl.get("overlays", []), key=lambda o: o["at"]):
    a = us(o["at"])
    b = a + us(o["out"] - o["in"])
    tr = free_track(over, "video", a, b)
    idx = over.index(tr) + 1
    seg, _ = video_seg(o, a, idx, idx, 0.0)
    tr["segments"].append(seg)

# ---------------- audio (music / sfx) ----------------
atracks = []
for i, a in enumerate(sorted(edl.get("audio", []), key=lambda x: x["at"])):
    mat = first("audios")
    dur_src = a.get("src_dur", a["out"])
    mat.update(id=uid(), path=a["path"], name=a.get("name", os.path.basename(a["path"])),
               duration=us(dur_src), music_id=str(uuid.uuid4()), category_name="local_music")
    M["audios"].append(mat)
    st, d = us(a["at"]), us(a["out"] - a["in"])
    tr = free_track(atracks, "audio", st, st + d)
    s = copy.deepcopy(T["audio"]["segments"][0])
    vol = a.get("volume", 1.0)
    s.update(id=uid(), material_id=mat["id"], extra_material_refs=refs(AUDIO_REFS),
             source_timerange={"start": us(a["in"]), "duration": d}, target_timerange={"start": st, "duration": d},
             volume=vol, last_nonzero_volume=vol if vol > 0 else 1.0, speed=1.0, track_attribute=0,
             common_keyframes=[])
    tr["segments"].append(s)

# ---------------- captions ----------------
caps = edl.get("captions", [])
txt = new_track("text")
if caps and edl.get("captions_in_project", False):
    style = edl.get("caption_style", {})
    size, cy = style.get("size", 7.0), style.get("y", -0.42)
    for i, c in enumerate(caps):
        label = c["text"]
        tmat = first("texts")
        styles = [{"fill": {"content": {"solid": {"color": [1, 1, 1]}}},
                   "strokes": [{"content": {"solid": {"color": [0, 0, 0]}}, "width": 0.06}],
                   "range": [0, len(label)], "size": size, "bold": True}]
        tmat.update(id=uid(), content=json.dumps({"styles": styles, "text": label}, ensure_ascii=False),
                    font_path="", font_resource_id="", fonts=[], font_size=size, font_title="none",
                    border_color="#000000", text_color="#FFFFFF", alignment=1)
        M["texts"].append(tmat)
        s = copy.deepcopy(T["text"]["segments"][0])
        st = us(c["start"])
        s.update(id=uid(), material_id=tmat["id"], extra_material_refs=refs(("material_animations",)),
                 target_timerange={"start": st, "duration": max(us(c["end"]) - st, 200000)},
                 render_index=14000 + i, track_render_index=1 + len(over))
        s["clip"]["transform"] = {"x": 0.0, "y": cy}
        txt["segments"].append(s)
if caps and edl.get("srt_path"):
    def ts(x):
        h, r = divmod(x, 3600); m_, s_ = divmod(r, 60)
        return f"{int(h):02d}:{int(m_):02d}:{int(s_):02d},{int(round((s_ % 1) * 1000)):03d}"
    with open(edl["srt_path"], "w", encoding="utf-8") as f:
        for i, c in enumerate(caps, 1):
            f.write(f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n{c['text']}\n\n")

new["tracks"] = [main] + over + ([txt] if txt["segments"] else []) + atracks
new["duration"] = total
new["canvas_config"] = {"background": None, "height": 1920, "ratio": "9:16", "width": 1080}
new["fps"] = 30.0
new["name"] = name
new["config"]["video_mute"] = False  # never inherit a muted main track

# ---------------- write ----------------
draft_dir = os.path.join(root, name)
rp = os.path.join(root, "root_meta_info.json")
rootmeta = json.load(open(rp)) if os.path.exists(rp) else {"all_draft_store": [], "draft_ids": 0, "root_path": root}
existing = [e for e in rootmeta["all_draft_store"] if e.get("draft_name") == name]
if os.path.exists(draft_dir):
    if "--replace" not in flags:
        sys.exit(f"A project named '{name}' already exists. Use another name or --replace.")
    old = json.load(open(os.path.join(draft_dir, "draft_meta_info.json")))
    new["id"] = old.get("draft_id", new["id"])
    for fn in ("draft_info.json.bak", "template-2.tmp"):  # CapCut restores from these: drop stale copies
        p = os.path.join(draft_dir, fn)
        if os.path.exists(p):
            os.remove(p)
os.makedirs(draft_dir, exist_ok=True)
for fn in ("draft_info.json", "draft_content.json"):
    json.dump(new, open(os.path.join(draft_dir, fn), "w"), ensure_ascii=False)

now_s, now_us = int(time.time()), int(time.time() * SEC)
meta = json.load(open(os.path.join(TPL, "draft_meta_info.json")))
meta.update(draft_id=new["id"], draft_name=name, draft_fold_path=draft_dir, draft_root_path=root,
            draft_cover="", tm_draft_create=now_us, tm_draft_modified=now_us, tm_duration=total)
meta["draft_materials"] = [{"type": 0, "value": [{
    "ai_group_type": "", "create_time": now_s, "duration": v["duration"], "extra_info": v["material_name"],
    "file_Path": v["path"], "height": v["height"], "width": v["width"], "id": v["local_material_id"],
    "import_time": now_s, "import_time_ms": now_us, "item_source": 1, "md5": "", "metetype": "video",
    "roughcut_time_range": {"duration": v["duration"], "start": 0},
    "sub_time_range": {"duration": -1, "start": -1}, "type": 0} for v in M["videos"]]}]
json.dump(meta, open(os.path.join(draft_dir, "draft_meta_info.json"), "w"), ensure_ascii=False)
open(os.path.join(draft_dir, "draft_settings"), "w").write(
    f"[General]\ncloud_last_modify_platform=mac\ndraft_create_time={now_s}\ndraft_last_edit_time={now_s}\n")

entry = json.load(open(os.path.join(TPL, "root_entry.json")))
entry.update(draft_cover="", draft_fold_path=draft_dir, draft_id=new["id"], draft_root_path=root,
             draft_json_file=os.path.join(draft_dir, "draft_info.json"), draft_name=name,
             tm_draft_create=now_us, tm_draft_modified=now_us, tm_duration=total, draft_timeline_materials_size=0)
rootmeta["all_draft_store"] = [entry] + [e for e in rootmeta["all_draft_store"] if e.get("draft_name") != name]
rootmeta["draft_ids"] = len(rootmeta["all_draft_store"])
rootmeta["root_path"] = root
json.dump(rootmeta, open(rp, "w"), ensure_ascii=False)
print(f"wrote '{name}': {total / SEC:.1f}s | {len(edl['main'])} main cuts | "
      f"{sum(len(x['segments']) for x in over)} overlays | {sum(len(x['segments']) for x in atracks)} audio clips | "
      f"{len(txt['segments'])} captions in project | srt: {edl.get('srt_path') if caps else '-'}")
