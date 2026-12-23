#!/usr/bin/env python3
"""Print word-level timings inside time ranges, to set exact cut points.
Usage: show_words.py <transcript.json> 87-91 113-129.5 ..."""
import json, sys
d = json.load(open(sys.argv[1]))
words = [w for s in d for w in s["words"]]
for r in sys.argv[2:]:
    a, b = map(float, r.split("-"))
    print(f"== {a}-{b}")
    print(" ".join(f"{w['w']}[{w['s']:.2f}-{w['e']:.2f}]" for w in words if a <= w["s"] <= b))
