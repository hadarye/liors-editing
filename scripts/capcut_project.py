#!/usr/bin/env python3
"""Edit an existing CapCut project IN PLACE - for revisions after Lior has opened/edited it.

Works on the project exactly as CapCut last saved it, so everything she did by hand (transitions, deleted or
moved clips, text, effects) is kept. Only the segments named in the edit list change.

Usage:
  capcut_project.py show    "<Project Name>"                     # readable timeline with segment refs (T0.3 ...)
  capcut_project.py edit    "<Project Name>" <ops.json> [--wait] [--dry-run]
  capcut_project.py backups "<Project Name>"                     # list backups
  capcut_project.py restore "<Project Name>" [<backup dir>] [--wait]   # undo: put a backup back (latest by default)
  common option: --projects-root DIR

Refs: "T<track>.<index>" as printed by `show` (tracks in file order, segments sorted by time). All refs in one
ops file refer to the timeline as it was BEFORE the edit, so run `show` first and write every op against it.

ops.json = a list of operations (times in seconds):
  {"op": "trim", "seg": "T0.4", "in": 377.9, "out": 381.3}       # new source in/out (another take of the line)
        optional "path": "/abs/other.MP4"  (take from another camera file)
        main track: later main clips move with it, and so does everything on other tracks that starts at or
        after the old end of the clip ("ripple": false to move nothing on other tracks).
  {"op": "zoom", "seg": "T0.2", "scale_keys": [[0, 1.28]], "focus": [0.5, 0.49]}   # same format as the EDL
  {"op": "replace_media", "seg": "T1.3", "path": "/abs/ai_clip.mp4"}   # swap a placeholder for the real clip
        keeps the slot's timing; optional "in" (source start, default 0), "fit": "fill" (default; zoom to fill
        9:16) or "keep" (leave scale as is)
  {"op": "add_overlay", "path": "/abs/clip.mp4", "at": 12.0, "in": 0, "out": 1.8}   # b-roll on a free track above
  {"op": "remove", "seg": "T1.2"}                                 # main track: closes the gap ("ripple" as trim)
  {"op": "volume", "seg": "T2.0", "volume": 0.1}
  {"op": "add_audio", "path": "/abs/music.mp3", "at": 0, "in": 0, "out": 63.0, "volume": 0.1}
  {"op": "add_text", "text": "line one\nline two", "at": 3.2, "dur": 0.4, "y": -0.35, "x": 0.0,
   "align": "right", "size": 7.0, "spans": [{"range": [0, 8], "color": "#FFFFFF", "size": 6.5, "bold": true}],
   "shadow": true, "tag": "caption"}                               # one caption step on a text track
        (scripts/captions.py writes these for whole videos; ranges count characters, "\n" included)
  {"op": "remove_text", "tag": "caption"}                         # delete every text segment with this tag

Writing: CapCut must be fully quit (--wait waits). A backup of every timeline file is made first, under
~/.liors-editing/backups/<Project>/<time>/. CapCut keeps the timeline in several identical copies
(draft_info.json, template-2.tmp, Timelines/<id>/draft_info.json + template-2.tmp); all are written together,
and the stale draft_info.json.bak copies (CapCut restores from them) are moved into the backup.
"""
import argparse, copy, datetime, glob, json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from capcut_common import (DEFAULT_ROOT, SEC, uid, us, snap, apply_framing, wait_for_capcut_quit, probe)

TPL = os.path.join(HERE, "..", "assets", "capcut_template")
BACKUPS = os.path.expanduser("~/.liors-editing/backups")
TIMELINE_FILES = ("draft_info.json", "template-2.tmp")
STALE_FILES = ("draft_info.json.bak",)
NO_CLONE = {"transitions"}  # never copy her transitions onto a new segment


# ---------------------------------------------------------------- files
def project_dir(root, name):
    d = os.path.join(root, name)
    if not os.path.isfile(os.path.join(d, "draft_info.json")):
        sys.exit(f"No CapCut project named '{name}' in {root}")
    return d


def timeline_copies(d):
    """Every file that holds the (main) timeline JSON, as CapCut 9.9+ keeps it."""
    main = os.path.join(d, "draft_info.json")
    out = [main]
    pj = os.path.join(d, "Timelines", "project.json")
    tl_dirs = []
    if os.path.isfile(pj):
        tid = json.load(open(pj)).get("main_timeline_id")
        if tid:
            tl_dirs.append(os.path.join(d, "Timelines", tid))
    for base in [d] + tl_dirs:
        for fn in TIMELINE_FILES:
            p = os.path.join(base, fn)
            if p != main and os.path.isfile(p):
                out.append(p)
    stale = [os.path.join(b, fn) for b in [d] + tl_dirs for fn in STALE_FILES if os.path.isfile(os.path.join(b, fn))]
    return out, stale


def load(d):
    return json.load(open(os.path.join(d, "draft_info.json")))


# ---------------------------------------------------------------- reading
def index_materials(draft):
    by_id = {}
    for kind, lst in draft["materials"].items():
        if isinstance(lst, list):
            for m in lst:
                if isinstance(m, dict) and "id" in m:
                    by_id[m["id"]] = (kind, m)
    return by_id


def sorted_segments(track):
    return sorted(track["segments"], key=lambda s: s["target_timerange"]["start"])


def refs(draft):
    """{"T0.3": (track_index, segment_dict)} in the order `show` prints."""
    out = {}
    for ti, tr in enumerate(draft["tracks"]):
        for si, s in enumerate(sorted_segments(tr)):
            out[f"T{ti}.{si}"] = (ti, s)
    return out


def show(draft):
    mats = index_materials(draft)
    print(f"duration {draft['duration'] / SEC:.2f}s | {len(draft['tracks'])} tracks")
    for ti, tr in enumerate(draft["tracks"]):
        label = "main" if ti == 0 and tr["type"] == "video" else tr["type"]
        print(f"T{ti}  {label}")
        for si, s in enumerate(sorted_segments(tr)):
            tt, st = s["target_timerange"], s.get("source_timerange") or {}
            kind, m = mats.get(s.get("material_id"), ("?", {}))
            nm = m.get("material_name") or m.get("name") or (json.loads(m["content"]).get("text", "")[:30]
                                                             if kind == "texts" and m.get("content") else kind)
            extra = []
            if st:
                extra.append(f"src {st['start'] / SEC:7.2f}-{(st['start'] + st['duration']) / SEC:7.2f}")
            sc = s.get("clip", {}) and s["clip"].get("scale", {}).get("x")
            if sc is not None:
                extra.append(f"zoom {sc:.2f}")
            kf = s.get("common_keyframes") or []
            if kf:
                sx = next((k for k in kf if k["property_type"] == "KFTypeScaleX"), None)
                if sx:
                    extra.append("→ " + "→".join(f"{k['values'][0]:.2f}" for k in sx["keyframe_list"]))
            if s.get("volume") is not None and tr["type"] != "text":
                extra.append(f"vol {s['volume']:.2f}")
            if any(mats.get(r, ("",))[0] == "transitions" for r in s.get("extra_material_refs", [])):
                extra.append("+transition")
            print(f"  T{ti}.{si:<3} {tt['start'] / SEC:6.2f}-{(tt['start'] + tt['duration']) / SEC:6.2f}  "
                  f"{nm[:28]:28} {' | '.join(extra)}")


# ---------------------------------------------------------------- building blocks
def clone_refs(draft, seg):
    """Fresh copies of a segment's helper materials (speed, canvas, ...) - but not its transition."""
    mats = index_materials(draft)
    new = []
    for r in seg.get("extra_material_refs", []):
        kind, m = mats.get(r, (None, None))
        if m is None or kind in NO_CLONE:
            continue
        c = copy.deepcopy(m)
        c["id"] = uid()
        if kind == "speeds":
            c["speed"] = 1.0
        draft["materials"][kind].append(c)
        new.append(c["id"])
    return new


def template_draft():
    return json.load(open(os.path.join(TPL, "draft_info.json")))


def new_video_material(draft, path, meta_new):
    """Reuse the material if this file is already in the project, otherwise add one."""
    for m in draft["materials"].get("videos", []):
        if os.path.abspath(m.get("path", "")) == os.path.abspath(path):
            return m
    info = probe(path)
    base = copy.deepcopy(draft["materials"]["videos"][0]) if draft["materials"].get("videos") \
        else copy.deepcopy(template_draft()["materials"]["videos"][0])
    kind = "video" if info["video"] else "audio"
    base.update(id=uid(), local_material_id=str(__import__("uuid").uuid4()), material_name=os.path.basename(path),
                path=path, width=info["w"], height=info["h"], duration=us(info["dur"]),
                has_audio=info["audio"], type=kind)
    for k in ("unique_id", "md5", "local_id", "media_path"):
        if k in base:
            base[k] = ""
    draft["materials"].setdefault("videos", []).append(base)
    meta_new.append(base)
    return base


def find_seg(draft, sid):
    for ti, tr in enumerate(draft["tracks"]):
        for s in tr["segments"]:
            if s["id"] == sid:
                return ti, tr, s
    raise KeyError(sid)


def end(s):
    return s["target_timerange"]["start"] + s["target_timerange"]["duration"]


def ripple(draft, main_ti, old_end, delta, other_tracks):
    """Shift main-track segments that start at/after old_end; optionally the other tracks too."""
    if delta == 0:
        return
    for ti, tr in enumerate(draft["tracks"]):
        if ti != main_ti and not other_tracks:
            continue
        for s in tr["segments"]:
            if s["target_timerange"]["start"] >= old_end - 1000:  # 1 ms tolerance
                s["target_timerange"]["start"] += delta


def video_track_for(draft, a, b):
    """First overlay video track (not the main one) with room for [a, b); else a new one."""
    for ti, tr in enumerate(draft["tracks"]):
        if ti == 0 or tr["type"] != "video":
            continue
        if all(b <= s["target_timerange"]["start"] or a >= end(s) for s in tr["segments"]):
            return tr
    base = next((t for t in draft["tracks"][1:] if t["type"] == "video"), draft["tracks"][0])
    tr = copy.deepcopy(base)
    tr.update(id=uid(), segments=[], attribute=0, flag=0)
    last_video = max(i for i, t in enumerate(draft["tracks"]) if t["type"] == "video")
    draft["tracks"].insert(last_video + 1, tr)
    return tr


def fill_scale(seg, mat):
    """Zoom so a clip of another aspect ratio still fills the 9:16 canvas (no empty edges)."""
    w, h = mat.get("width") or 0, mat.get("height") or 0
    if not w or not h:
        return
    r = (w / h) / (9 / 16)
    s = max(r, 1 / r)
    seg["clip"]["scale"] = {"x": round(s, 4), "y": round(s, 4)}
    seg["clip"]["transform"] = {"x": 0.0, "y": 0.0}
    seg["common_keyframes"] = []


def hex_rgb(h):
    h = h.lstrip("#")
    return [round(int(h[i:i + 2], 16) / 255, 4) for i in (0, 2, 4)]


ALIGN = {"left": 0, "center": 1, "right": 2}


def add_text(draft, op):
    """One text segment (rich text: per-range colour/size/bold) on a text track with room for it."""
    tpl = template_draft()
    text = op["text"]
    base_size = op.get("size", 7.0)
    spans = op.get("spans") or [{"range": [0, len(text)]}]
    styles = []
    any_shadow = False
    for sp in spans:
        a = sp.get("alpha", 1.0)
        st = {"fill": {"alpha": a, "content": {"render_type": "solid", "solid": {
                  "alpha": a, "color": hex_rgb(sp.get("color", op.get("color", "#FFFFFF")))}}},
              "range": list(sp["range"]), "size": sp.get("size", base_size), "bold": sp.get("bold", True),
              "italic": False, "underline": False, "strokes": []}
        if op.get("stroke") and a > 0:
            st["strokes"] = [{"content": {"solid": {"color": hex_rgb(op["stroke"])}}, "width": op.get("stroke_width", 0.06)}]
        sh = sp.get("shadow", op.get("shadow"))
        if sh and a > 0:  # format as in pyCapCut (github.com/GuanYixuan/pyCapCut): per-range "shadows"
            sh = sh if isinstance(sh, dict) else {}
            st["shadows"] = [{"diffuse": sh.get("diffuse", 20) / 100 / 6, "alpha": sh.get("alpha", 0.6),
                              "distance": sh.get("distance", 5), "angle": sh.get("angle", -45),
                              "content": {"solid": {"color": hex_rgb(sh.get("color", "#000000"))}}}]
            any_shadow = True
        if op.get("font"):
            st["font"] = {"path": op["font"], "id": ""}
        styles.append(st)
    m = copy.deepcopy(tpl["materials"]["texts"][0])
    m.update(id=uid(), name="liors-" + op.get("tag", "caption"),
             content=json.dumps({"styles": styles, "text": text}, ensure_ascii=False),
             font_path="", font_resource_id="", fonts=[], font_size=base_size, font_title="none",
             text_color="#FFFFFF", alignment=ALIGN[op.get("align", "center")], line_spacing=op.get("line_spacing", 0.02),
             line_max_width=op.get("max_width", 0.82), has_shadow=False,  # per-word "shadows" in the styles do it; both together doubles the shadow
            
             shadow_color="#000000", shadow_alpha=op.get("shadow_alpha", 0.55), shadow_distance=op.get("shadow_distance", 3.0),
             shadow_smoothing=0.6, border_color=op.get("stroke", ""),
             check_flag=7 | (8 if op.get("stroke") else 0) | (32 if any_shadow else 0))
    if op.get("font"):
        m.update(font_path=op["font"], font_title=op.get("font_title", "none"), font_name=op.get("font_title", ""),
                 fonts=[{"category_id": "", "category_name": "", "effect_id": "", "file_uri": "", "id": uid(),
                         "path": op["font"], "request_id": "", "resource_id": "", "source_platform": 0,
                         "team_id": "", "third_resource_id": "", "title": op.get("font_title", "")}])
    draft["materials"].setdefault("texts", []).append(m)
    anim = copy.deepcopy(tpl["materials"]["material_animations"][0])
    anim["id"] = uid()
    draft["materials"].setdefault("material_animations", []).append(anim)
    a = snap(op["at"])
    dur = max(snap(op["at"] + op["dur"]) - a, SEC // 30)
    tr = next((t for t in draft["tracks"] if t["type"] == "text" and
               all(a + dur <= end(x) - x["target_timerange"]["duration"] or a >= end(x) for x in t["segments"])), None)
    if tr is None:
        tr = copy.deepcopy(next(t for t in tpl["tracks"] if t["type"] == "text"))
        tr.update(id=uid(), segments=[], attribute=0, flag=0)
        last_video = max(i for i, t in enumerate(draft["tracks"]) if t["type"] in ("video", "text"))
        draft["tracks"].insert(last_video + 1, tr)
    s = copy.deepcopy(next(t for t in tpl["tracks"] if t["type"] == "text")["segments"][0])
    n_vid = sum(1 for t in draft["tracks"] if t["type"] == "video")
    s.update(id=uid(), material_id=m["id"], extra_material_refs=[anim["id"]],
             target_timerange={"start": a, "duration": dur}, render_index=14000 + len(tr["segments"]),
             track_render_index=n_vid)
    s["clip"]["transform"] = {"x": op.get("x", 0.0), "y": op.get("y", -0.35)}
    tr["segments"].append(s)


# ---------------------------------------------------------------- operations
def apply_ops(draft, ops, warn):
    R = refs(draft)
    meta_new = []
    main_ti = 0

    def get(ref):
        if ref not in R:
            sys.exit(f"Unknown segment {ref}. Run `show` and use the refs it prints.")
        return find_seg(draft, R[ref][1]["id"])

    for n, op in enumerate(ops, 1):
        kind = op["op"]
        if kind in ("trim", "zoom", "replace_media", "remove", "volume"):
            ti, tr, s = get(op["seg"])
        if kind == "trim":
            if op.get("path"):
                s["material_id"] = new_video_material(draft, op["path"], meta_new)["id"]
            old_end = end(s)
            new_in, new_dur = snap(op["in"]), snap(op["out"]) - snap(op["in"])
            s["source_timerange"] = {"start": new_in, "duration": new_dur}
            delta = new_dur - s["target_timerange"]["duration"]
            s["target_timerange"]["duration"] = new_dur
            # keyframes are in source time, so they stay on the same words; CapCut holds the first/last value
            # outside them. Warn only if a zoom moment was cut away.
            lo, hi = new_in, new_in + new_dur
            if any(not lo - 50000 <= kf["time_offset"] <= hi + 50000
                   for k in s.get("common_keyframes") or [] for kf in k["keyframe_list"]):
                warn(f"op {n}: part of the zoom on {op['seg']} falls outside the new take - check it or re-zoom")
            if ti == main_ti:
                ripple(draft, main_ti, old_end, delta, op.get("ripple", True))
            elif delta:
                warn(f"op {n}: {op['seg']} is not on the main track; nothing else was moved")
        elif kind == "zoom":
            apply_framing(s, op["scale_keys"], op.get("focus", [0.5, 0.5]),
                          s["source_timerange"]["start"] / SEC)
        elif kind == "replace_media":
            m = new_video_material(draft, op["path"], meta_new)
            s["material_id"] = m["id"]
            src_in = snap(op.get("in", 0))
            dur = s["target_timerange"]["duration"]
            if m.get("duration") and src_in + dur > m["duration"]:
                warn(f"op {n}: {os.path.basename(op['path'])} is shorter than the slot "
                     f"({(m['duration'] - src_in) / SEC:.2f}s < {dur / SEC:.2f}s) - shortened the slot")
                dur = max(m["duration"] - src_in, SEC // 10)
                s["target_timerange"]["duration"] = dur
            s["source_timerange"] = {"start": src_in, "duration": dur}
            if op.get("fit", "fill") == "fill":
                fill_scale(s, m)
            s["volume"] = op.get("volume", 0.0 if ti != main_ti else s.get("volume", 1.0))
        elif kind == "add_overlay":
            m = new_video_material(draft, op["path"], meta_new)
            a, dur = snap(op["at"]), snap(op["out"]) - snap(op.get("in", 0))
            tr = video_track_for(draft, a, a + dur)
            proto = next((x for t in draft["tracks"][1:] if t["type"] == "video" for x in t["segments"]),
                         draft["tracks"][0]["segments"][0])
            s = copy.deepcopy(proto)
            ridx = draft["tracks"].index(tr)
            s.update(id=uid(), material_id=m["id"], extra_material_refs=clone_refs(draft, proto),
                     source_timerange={"start": snap(op.get("in", 0)), "duration": dur},
                     target_timerange={"start": a, "duration": dur}, volume=op.get("volume", 0.0),
                     last_nonzero_volume=1.0, render_index=ridx, track_render_index=ridx, visible=True,
                     keyframe_refs=[], common_keyframes=[])
            s["uniform_scale"] = {"on": True, "value": 1.0}
            s["clip"]["scale"] = {"x": 1.0, "y": 1.0}
            s["clip"]["transform"] = {"x": 0.0, "y": 0.0}
            fill_scale(s, m)
            tr["segments"].append(s)
        elif kind == "remove":
            dur = s["target_timerange"]["duration"]
            old_end = end(s)
            tr["segments"].remove(s)
            if ti == main_ti:
                ripple(draft, main_ti, old_end, -dur, op.get("ripple", True))
        elif kind == "volume":
            s["volume"] = op["volume"]
            if op["volume"] > 0:
                s["last_nonzero_volume"] = op["volume"]
        elif kind == "add_audio":
            info = probe(op["path"])
            proto_mat = copy.deepcopy((draft["materials"].get("audios") or template_draft()["materials"]["audios"])[0])
            proto_mat.update(id=uid(), path=op["path"], name=op.get("name", os.path.basename(op["path"])),
                             duration=us(info["dur"]), music_id=str(__import__("uuid").uuid4()),
                             category_name="local_music")
            draft["materials"].setdefault("audios", []).append(proto_mat)
            a, dur = snap(op["at"]), snap(op["out"]) - snap(op.get("in", 0))
            atr = next((t for t in draft["tracks"] if t["type"] == "audio" and
                        all(a + dur <= x["target_timerange"]["start"] or a >= end(x) for x in t["segments"])), None)
            proto_seg = next((x for t in draft["tracks"] if t["type"] == "audio" for x in t["segments"]), None)
            if proto_seg is None:
                tpl = template_draft()
                proto_seg = next(t for t in tpl["tracks"] if t["type"] == "audio")["segments"][0]
                refs_new = []
                for k in ("speeds", "placeholder_infos", "beats", "sound_channel_mappings", "vocal_separations"):
                    c = copy.deepcopy(tpl["materials"][k][0]); c["id"] = uid()
                    draft["materials"].setdefault(k, []).append(c); refs_new.append(c["id"])
            else:
                refs_new = clone_refs(draft, proto_seg)
            if atr is None:
                base = next((t for t in draft["tracks"] if t["type"] == "audio"), None) or \
                    next(t for t in template_draft()["tracks"] if t["type"] == "audio")
                atr = copy.deepcopy(base)
                atr.update(id=uid(), segments=[], attribute=0, flag=0)
                draft["tracks"].append(atr)
            s = copy.deepcopy(proto_seg)
            v = op.get("volume", 1.0)
            s.update(id=uid(), material_id=proto_mat["id"], extra_material_refs=refs_new,
                     source_timerange={"start": snap(op.get("in", 0)), "duration": dur},
                     target_timerange={"start": a, "duration": dur}, volume=v,
                     last_nonzero_volume=v if v > 0 else 1.0, speed=1.0, common_keyframes=[])
            atr["segments"].append(s)
        elif kind == "add_text":
            add_text(draft, op)
        elif kind == "remove_text":
            tag = op.get("tag", "caption")
            mats = index_materials(draft)
            gone = set()
            for tr in draft["tracks"]:
                if tr["type"] != "text":
                    continue
                keep = []
                for x in tr["segments"]:
                    k, m = mats.get(x.get("material_id"), (None, {}))
                    if k == "texts" and m.get("name") == "liors-" + tag:
                        gone.add(m["id"])
                    else:
                        keep.append(x)
                tr["segments"] = keep
            draft["materials"]["texts"] = [m for m in draft["materials"].get("texts", []) if m["id"] not in gone]
            draft["tracks"] = [t for t in draft["tracks"] if t["type"] != "text" or t["segments"]]
            warn(f"op {n}: removed {len(gone)} text segments tagged '{tag}'")
        else:
            sys.exit(f"op {n}: unknown op '{kind}'")

    # keep the main track back to back and the project length right
    main = draft["tracks"][main_ti]
    t = 0
    for s in sorted_segments(main):
        if abs(s["target_timerange"]["start"] - t) > 1000:
            warn(f"main track: closed a gap/overlap at {t / SEC:.2f}s")
        s["target_timerange"]["start"] = t
        t = end(s)
    for tr in draft["tracks"]:
        tr["segments"].sort(key=lambda s: s["target_timerange"]["start"])
    draft["duration"] = max([end(s) for tr in draft["tracks"] for s in tr["segments"]] + [0])
    return meta_new


# ---------------------------------------------------------------- writing
def backup(d, name, files):
    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S")
    bdir = os.path.join(BACKUPS, name, stamp)
    for p in files:
        rel = os.path.relpath(p, d)
        os.makedirs(os.path.dirname(os.path.join(bdir, rel)), exist_ok=True)
        shutil.copy2(p, os.path.join(bdir, rel))
    return bdir


def write_all(d, draft, meta_new):
    copies, stale = timeline_copies(d)
    meta_p = os.path.join(d, "draft_meta_info.json")
    bdir = backup(d, os.path.basename(d), copies + stale + ([meta_p] if os.path.isfile(meta_p) else []))
    data = json.dumps(draft, ensure_ascii=False)
    for p in copies:
        with open(p, "w") as f:
            f.write(data)
    for p in stale:
        os.remove(p)  # already in the backup; CapCut would otherwise restore the old timeline from it
    if os.path.isfile(meta_p):
        meta = json.load(open(meta_p))
        meta["tm_duration"] = draft["duration"]
        now = int(datetime.datetime.now().timestamp())
        meta["tm_draft_modified"] = now * SEC
        if meta_new:
            groups = meta.setdefault("draft_materials", [])
            g = next((x for x in groups if x.get("type") == 0), None)
            if g is None:
                g = {"type": 0, "value": []}
                groups.append(g)
            for v in meta_new:
                g["value"].append({
                    "ai_group_type": "", "create_time": now, "duration": v["duration"],
                    "extra_info": v["material_name"], "file_Path": v["path"], "height": v["height"],
                    "width": v["width"], "id": v["local_material_id"], "import_time": now,
                    "import_time_ms": now * 1000, "item_source": 1, "md5": "", "metetype": "video",
                    "roughcut_time_range": {"duration": v["duration"], "start": 0},
                    "sub_time_range": {"duration": -1, "start": -1}, "type": 0})
        json.dump(meta, open(meta_p, "w"), ensure_ascii=False)
    return bdir, copies


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["show", "edit", "backups", "restore"])
    ap.add_argument("name")
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--projects-root", default=DEFAULT_ROOT)
    ap.add_argument("--wait", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    A = ap.parse_args()
    d = project_dir(A.projects_root, A.name)

    if A.cmd == "show":
        show(load(d))
    elif A.cmd == "backups":
        for b in sorted(glob.glob(os.path.join(BACKUPS, A.name, "*"))):
            print(b)
    elif A.cmd == "edit":
        if not A.arg:
            sys.exit("edit needs an ops.json file")
        ops = json.load(open(A.arg))
        if not A.dry_run:
            wait_for_capcut_quit(A.projects_root, A.wait)
        if os.path.exists(os.path.join(d, ".locked")) and not A.dry_run:
            print("note: CapCut left a .locked file (normal after a crash or while open); CapCut is not running, "
                  "so editing anyway", flush=True)
        draft = load(d)  # read AFTER CapCut quit, so her latest save is what we edit
        warnings = []
        meta_new = apply_ops(draft, ops, warnings.append)
        for w in warnings:
            print("warning:", w)
        if A.dry_run:
            show(draft)
            print("(dry run - nothing written)")
            return
        bdir, copies = write_all(d, draft, meta_new)
        show(draft)
        print(f"updated '{A.name}' in place ({len(copies)} timeline copies) | backup: {bdir}")
    elif A.cmd == "restore":
        bs = sorted(glob.glob(os.path.join(BACKUPS, A.name, "*")))
        bdir = A.arg or (bs[-1] if bs else None)
        if not bdir or not os.path.isdir(bdir):
            sys.exit("No backup found.")
        wait_for_capcut_quit(A.projects_root, A.wait)
        copies, stale = timeline_copies(d)
        for p in copies + stale:  # a stale .bak must not win over the restored files
            if not os.path.exists(os.path.join(bdir, os.path.relpath(p, d))):
                os.remove(p)
        for root_, _, files in os.walk(bdir):
            for fn in files:
                src = os.path.join(root_, fn)
                shutil.copy2(src, os.path.join(d, os.path.relpath(src, bdir)))
        print(f"restored '{A.name}' from {bdir}")


if __name__ == "__main__":
    main()
