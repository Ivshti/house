"""Very rough cost of the shell from scene.json, round prices: python3 cost.py"""
import json, math
s = json.load(open("scene.json")); w, l, h, r = s["width"], s["length"], s["eave"], s["ridge"]
q = {"Slab": (w * l, 110), "Walls": (2 * (w + l) * h + w * (r - h), 140), "Roof": (2 * math.hypot(w / 2, r - h) * l * 1.15, 130), "Windows": (s["windows"] * 1.32 + 2.4, 420), "Door": (1, 1400)}
for k, (n, p) in q.items(): print(f"{k:10}{n:8.1f} x {p:5} = {n * p:9,.0f}")
print(f"{'Total':10}{sum(n * p for n, p in q.values()):26,.0f}")
