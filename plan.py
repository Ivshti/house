"""Floor plan as SVG from scene.json: python3 plan.py"""
import json
s = json.load(open("scene.json")); w, l, k, t = s["length"], s["width"], 60, .3
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-40 -40 {w * k + 80} {l * k + 80}" font-family="sans-serif" font-size="16">']
o.append(f'<rect width="{w * k}" height="{l * k}" fill="#333"/>')
rooms = [("Living and kitchen", 0, 0, w * .55, l), ("Bedroom", w * .55, 0, w * .45, l * .5), ("Bath", w * .55, l * .5, w * .2, l * .5), ("Entrance", w * .75, l * .5, w * .25, l * .5)]
for name, x, y, a, b in rooms:
    o.append(f'<rect x="{(x + t / 2) * k:.0f}" y="{(y + t / 2) * k:.0f}" width="{(a - t) * k:.0f}" height="{(b - t) * k:.0f}" fill="#f6f3ec"/>')
    o.append(f'<text x="{(x + a / 2) * k:.0f}" y="{(y + b / 2) * k:.0f}" text-anchor="middle">{name}</text><text x="{(x + a / 2) * k:.0f}" y="{(y + b / 2) * k + 20:.0f}" text-anchor="middle" fill="#777">{(a - t) * (b - t):.1f} m²</text>')
open("plan.svg", "w").write("\n".join(o + ["</svg>\n"]))
