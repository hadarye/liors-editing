"""Find every take of each script line in the transcripts.
Usage: match_script.py <script.txt> <src_key>=<transcript.json> ... > candidates.json"""
import difflib, json, re, sys

script = [l.strip() for l in open(sys.argv[1]) if l.strip()]
FIX = {  # ASR mishearings, mostly ע<->א; extend per client
    "אור": "עור", "לאור": "לעור", "באור": "בעור", "מאור": "מעור", "האור": "העור", "הכריר": "הקריר",
       "קולאגן": "קולגן", "סתב": "סתיו", "בסתב": "בסתיו", "לסתב": "לסתיו"}


def norm(w):
    w = re.sub(r"[֑-ׇ‎‏‪-‮‫\-]", "", w)
    w = re.sub(r"[.,!?:;\"']", "", w).strip()
    return FIX.get(w, w)


words = []  # (src, idx, word-dict)
for arg in sys.argv[2:]:
    key, path = arg.split("=", 1)
    for s in json.load(open(path)):
        for w in s["words"]:
            if norm(w["w"]):
                words.append((key, w))

out = []
for li, line in enumerate(script):
    target = [norm(w) for w in line.split() if norm(w)]
    n = len(target)
    cands = []
    for i in range(len(words)):
        best = None
        for L in range(max(2, n - 3), n + 5):
            j = i + L
            if j > len(words) or words[j - 1][0] != words[i][0]:
                break
            seg = [norm(w["w"]) for _, w in words[i:j]]
            r = difflib.SequenceMatcher(None, target, seg).ratio()
            if not best or r > best[0]:
                best = (r, j)
        if best and best[0] >= 0.55:
            r, j = best
            ws = [w for _, w in words[i:j]]
            after = " ".join(w["w"] for _, w in words[j:j + 4])
            cands.append({"src": words[i][0], "s": ws[0]["s"], "e": ws[-1]["e"], "score": round(r, 3),
                          "conf": round(sum(w["p"] for w in ws) / len(ws), 3),
                          "text": " ".join(w["w"] for w in ws), "after": after})
    # keep local maxima: drop candidates overlapping a better one
    cands.sort(key=lambda c: -c["score"])
    kept = []
    for c in cands:
        if all(c["src"] != k["src"] or c["e"] <= k["s"] or c["s"] >= k["e"] for k in kept):
            kept.append(c)
    kept.sort(key=lambda c: (c["src"], c["s"]))
    out.append({"line": li, "text": line, "takes": kept})
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
