"""Heat loss at 30 degrees difference from scene.json: python3 heat.py"""
import json, math
s = json.load(open("scene.json")); w, l, h, r = s["width"], s["length"], s["eave"], s["ridge"]; win = s["windows"] * 1.32 + 2.4
a = {"walls": (2 * (w + l) * h + w * (r - h) - win, .20), "roof": (2 * math.hypot(w / 2, r - h) * l, .15), "floor": (w * l, .15), "windows": (win, .90), "air": (w * l * (h + r) / 2 * .4 * .34, 1)}
for k, (n, u) in a.items(): print(f"{k:9}{n * u * 30:7.0f} W")
print(f"{'total':9}{sum(n * u for n, u in a.values()) * 30:7.0f} W")
