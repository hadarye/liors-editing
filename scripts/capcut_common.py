"""Shared CapCut helpers for build_capcut_draft.py and capcut_project.py."""
import json, os, subprocess, time, uuid

SEC = 1_000_000
FPS = 30
DEFAULT_ROOT = os.path.expanduser("~/Movies/CapCut/User Data/Projects/com.lveditor.draft")


def uid():
    return str(uuid.uuid4()).upper()


def us(x):
    return int(round(x * SEC))


def snap(x):
    """seconds -> microseconds on CapCut's 30 fps frame grid (CapCut snaps everything it saves to frames)."""
    return int(round(round(x * FPS) / FPS * SEC))


def place(scale, focus):
    """transform (tx, ty) that puts `focus` (source fraction) at canvas centre, clamped to avoid empty edges."""
    fx, fy = focus
    lim = max(0.0, scale - 1.0)
    tx = max(-lim, min(lim, -2 * scale * (fx - 0.5)))
    ty = max(-lim, min(lim, 2 * scale * (fy - 0.5)))
    return round(tx, 4), round(ty, 4)


def keyframes(prop, pts, src_in):
    # time_offset is SOURCE-media time (segment's source_timerange.start + offset), not time from the
    # segment start - confirmed from a keyframe made by hand in CapCut 9.9 (Dec 2026).
    return {"id": uid(), "material_id": "", "property_type": prop, "keyframe_list": [
        {"curveType": "Line", "graphID": "", "id": uid(), "left_control": {"x": 0.0, "y": 0.0},
         "right_control": {"x": 0.0, "y": 0.0}, "string_value": "", "time_offset": us(src_in + t),
         "values": [v]} for t, v in pts]}


def apply_framing(seg, scale_keys, focus, src_in):
    """Set static or animated zoom on a segment (scale + position keyframes keep `focus` centred)."""
    keys = scale_keys or [[0, 1.0]]
    s0 = keys[0][1]
    tx, ty = place(s0, focus)
    seg["clip"]["scale"] = {"x": s0, "y": s0}
    seg["clip"]["transform"] = {"x": tx, "y": ty}
    seg["common_keyframes"] = []
    if len(keys) > 1:
        # CapCut keeps uniform scale on and keyframes only KFTypeScaleX (as it writes them itself)
        seg["uniform_scale"] = {"on": True, "value": 1.0}
        pts = [(t, z) for t, z in keys]
        seg["common_keyframes"] = [
            keyframes("KFTypeScaleX", pts, src_in),
            keyframes("KFTypePositionX", [(t, place(z, focus)[0]) for t, z in pts], src_in),
            keyframes("KFTypePositionY", [(t, place(z, focus)[1]) for t, z in pts], src_in)]


def capcut_running():
    return subprocess.run(["pgrep", "-x", "CapCut"], capture_output=True).returncode == 0


def wait_for_capcut_quit(root, wait):
    """CapCut saves its in-memory copy over outside edits, so only write while it is fully quit."""
    if "com.lveditor.draft" not in os.path.abspath(root) or not capcut_running():
        return
    if not wait:
        raise SystemExit("CapCut is open. Quit it fully (Cmd+Q) first, or re-run with --wait.")
    print("Waiting for CapCut to quit (Cmd+Q)...", flush=True)
    while capcut_running():
        time.sleep(2)
    time.sleep(3)


def probe(path):
    """Display width/height, duration (s) and audio presence of a media file."""
    out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format",
                          path], capture_output=True, text=True, check=True).stdout
    info = json.loads(out)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    has_audio = any(s["codec_type"] == "audio" for s in info["streams"])
    dur = float(info["format"].get("duration", 0))
    if v is None:
        return {"w": 0, "h": 0, "dur": dur, "audio": has_audio, "video": False}
    w, h = int(v["width"]), int(v["height"])
    rot = 0
    for sd in v.get("side_data_list", []):
        rot = int(sd.get("rotation", rot) or 0)
    rot = int(v.get("tags", {}).get("rotate", rot) or rot)
    if abs(rot) % 180 == 90:  # vertical camera files stored landscape with a rotation flag
        w, h = h, w
    return {"w": w, "h": h, "dur": dur, "audio": has_audio, "video": True}
