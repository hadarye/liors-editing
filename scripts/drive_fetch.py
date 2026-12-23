#!/usr/bin/env python3
"""Look into a Google Drive folder shared by link, and download only the clips you choose.

Usage:
  drive_fetch.py list   <folder url or id> <out_dir>            # files.json + thumbs/ + labelled sheets
  drive_fetch.py get    <out_dir> <dest_dir> C9494 C9506 ...     # download these clips (names, with or without .MP4)

`list` makes one preview image per clip (Drive's own thumbnail) and tiles them into sheet_N.jpg with the
clip number on each, so a 250-clip shoot can be read in a few images without downloading anything.
`get` downloads in 8 MB range requests, 4 in parallel, and checks the size.

Why ranges: Google answers big plain downloads of a public file with a "Quota exceeded" page once a
file (or the folder) has been fetched often, but still serves bounded range requests (HTTP 206).
Don't hammer it: probing every clip with ffprobe straight from Drive triggers that quota quickly, and
after that even range requests get refused for hours (seen Dec 2026 after ~60 probes + previews). So use
the thumbnails to choose, then fetch only the shortlist, once.
"""
import json, os, re, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = "Mozilla/5.0"
CHUNK = 8 * 1024 * 1024


def fetch(url, rng=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **({"Range": f"bytes={rng[0]}-{rng[1]}"} if rng else {})})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read(), r.headers


def dl_url(fid):
    return f"https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t"


def folder_id(s):
    m = re.search(r"folders/([\w-]+)", s)
    return m.group(1) if m else s


def cmd_list(src, out):
    os.makedirs(os.path.join(out, "thumbs"), exist_ok=True)
    html = fetch(f"https://drive.google.com/embeddedfolderview?id={folder_id(src)}")[0].decode("utf-8", "replace")
    ents = re.findall(r'id="entry-([^"]+)".*?flip-entry-title">([^<]*)<', html, re.S)
    files = [{"id": i, "name": n} for i, n in ents]
    json.dump(files, open(os.path.join(out, "files.json"), "w"), indent=0)

    def thumb(f):
        p = os.path.join(out, "thumbs", os.path.splitext(f["name"])[0] + ".jpg")
        if not os.path.exists(p):
            try:
                open(p, "wb").write(fetch(f"https://drive.google.com/thumbnail?id={f['id']}&sz=w320")[0])
            except Exception:
                pass
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(thumb, files))

    from PIL import Image, ImageDraw
    tiles = []
    for f in files:
        n = os.path.splitext(f["name"])[0]
        try:
            im = Image.open(os.path.join(out, "thumbs", n + ".jpg")).convert("RGB")
        except Exception:
            im = Image.new("RGB", (160, 284), "gray")
        im.thumbnail((160, 284))
        c = Image.new("RGB", (160, 284), "black")
        c.paste(im, ((160 - im.width) // 2, (284 - im.height) // 2))
        d = ImageDraw.Draw(c)
        d.rectangle([0, 0, 60, 14], fill="black")
        d.text((2, 1), n, fill="yellow")
        tiles.append(c)
    for k in range(0, len(tiles), 50):
        chunk = tiles[k:k + 50]
        rows = (len(chunk) + 9) // 10
        sheet = Image.new("RGB", (1600, rows * 284))
        for i, c in enumerate(chunk):
            sheet.paste(c, ((i % 10) * 160, (i // 10) * 284))
        sheet.save(os.path.join(out, f"sheet_{k // 50 + 1}.jpg"), quality=85)
    print(f"{len(files)} files | sheets: {(len(tiles) + 49) // 50} in {out}")


def download(f, dest):
    path = os.path.join(dest, f["name"])
    _, h = fetch(dl_url(f["id"]), (0, 1))
    size = int(h["Content-Range"].split("/")[-1])
    if os.path.exists(path) and os.path.getsize(path) == size:
        return f"{f['name']}: already here"
    tmp = path + ".part"
    with open(tmp, "wb") as fh:
        fh.truncate(size)

    def part(start):
        end = min(start + CHUNK, size) - 1
        for _ in range(5):
            try:
                data, _ = fetch(dl_url(f["id"]), (start, end))
                if len(data) == end - start + 1:
                    with open(tmp, "r+b") as fh:
                        fh.seek(start)
                        fh.write(data)
                    return
            except Exception:
                pass
        raise SystemExit(f"{f['name']}: Google refuses the download (\"Quota exceeded\" for this public link). "
                         "Ask her to download these clips from Drive while signed in, or try again in ~24 h.")
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(part, range(0, size, CHUNK)))
    os.replace(tmp, path)
    ok = subprocess.run(["ffprobe", "-v", "error", path], capture_output=True).returncode == 0
    return f"{f['name']}: {size / 1e6:.0f} MB {'ok' if ok else 'UNREADABLE'}"


def cmd_get(out, dest, names):
    files = {os.path.splitext(f["name"])[0]: f for f in json.load(open(os.path.join(out, "files.json")))}
    os.makedirs(dest, exist_ok=True)
    for n in names:
        n = os.path.splitext(n)[0]
        if n not in files:
            print(f"{n}: not in the folder")
            continue
        print(download(files[n], dest), flush=True)


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "list":
        cmd_list(sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 5 and sys.argv[1] == "get":
        cmd_get(sys.argv[2], sys.argv[3], sys.argv[4:])
    else:
        sys.exit(__doc__)
