"""Small ray tracer for house studies: python3 render.py scene.json out.jpg"""
import json, sys
import numpy as np
from PIL import Image

def quad(a, b, c, d): return [(a, b, c), (a, c, d)]

def house(s):
    w, l, h, r, o = s["width"], s["length"], s["eave"], s["ridge"], s["overhang"]
    x, y = w / 2, l / 2; T = []; C = []
    def add(t, c): T.extend(t); C.extend([c] * len(t))
    wall, roof, glass, wood = s["wall"], s["roof"], (.10, .14, .18), (.36, .22, .12)
    add(quad((-x, -y, 0), (x, -y, 0), (x, -y, h), (-x, -y, h)), wall); add(quad((-x, y, 0), (x, y, 0), (x, y, h), (-x, y, h)), wall)
    add(quad((x, -y, 0), (x, y, 0), (x, y, h), (x, -y, h)), wall); add(quad((-x, -y, 0), (-x, y, 0), (-x, y, h), (-x, -y, h)), wall)
    for v in (-y, y): add([((-x, v, h), (x, v, h), (0, v, r))], wall)
    k = (r - h) / x; e = h - o * k + .05
    for m in (-1, 1): add(quad((m * (x + o), -y - o, e), (m * (x + o), y + o, e), (0, y + o, r + .05), (0, -y - o, r + .05)), roof)
    cx, cy = x * .45, y * .3; c0, c1 = r - .9, r + .7
    for a, b in (((cx, cy), (cx + .6, cy)), ((cx + .6, cy), (cx + .6, cy + .6)), ((cx + .6, cy + .6), (cx, cy + .6)), ((cx, cy + .6), (cx, cy))): add(quad((*a, c0 - 1), (*b, c0 - 1), (*b, c1), (*a, c1)), (.45, .25, .2))
    n = s["windows"]
    for i in range(n):
        v = -y + l * (i + .5) / n; add(quad((x + .02, v - .55, .9), (x + .02, v + .55, .9), (x + .02, v + .55, 2.1), (x + .02, v - .55, 2.1)), glass)
    add(quad((-.5, -y - .02, 0), (.5, -y - .02, 0), (.5, -y - .02, 2.1), (-.5, -y - .02, 2.1)), wood)
    for m in (-1, 1): add(quad((m * x * .6 - .5, -y - .02, .9), (m * x * .6 + .5, -y - .02, .9), (m * x * .6 + .5, -y - .02, 2.1), (m * x * .6 - .5, -y - .02, 2.1)), glass)
    for tx, ty, th in s["trees"]:
        for z0, z1, q in ((.8, th * .65, 1.5), (th * .4, th, 1.0)):
            for i in range(9):
                a, b = 2 * np.pi * i / 9, 2 * np.pi * (i + 1) / 9; add([((tx + q * np.cos(a), ty + q * np.sin(a), z0), (tx + q * np.cos(b), ty + q * np.sin(b), z0), (tx, ty, z1))], (.12, .24, .11))
    return np.array(T, np.float32), np.array(C, np.float32)

def hit(o, d, T, any_=False):
    best = np.full(len(d), 1e9, np.float32); idx = np.full(len(d), -1)
    for i, (a, b, c) in enumerate(T):
        e1, e2 = b - a, c - a; p = np.cross(d, e2); det = p @ e1; det = np.where(np.abs(det) < 1e-8, 1e-8, det); t0 = o - a; u = (t0 * p).sum(-1) / det; q = np.cross(t0, e1); v = (d * q).sum(-1) / det; t = q @ e2 / det
        m = (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-3) & (t < best); best[m] = t[m]; idx[m] = i
    return best, idx

def main(scene, out):
    s = json.load(open(scene)); W, H = s["size"]; S = 2; T, C = house(s); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True)
    a = np.radians(s["orbit"]); eye = np.array([np.sin(a) * s["distance"], -np.cos(a) * s["distance"], s["height"]], np.float32); f = np.array([0, 0, 1.9]) - eye; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); up = np.cross(r, f)
    X, Y = np.meshgrid((np.arange(W * S) + .5) / (W * S) * 2 - 1, 1 - (np.arange(H * S) + .5) / (H * S) * 2); k = np.tan(np.radians(s["fov"]) / 2)
    d = (f + X.reshape(-1, 1) * k * r + Y.reshape(-1, 1) * k * H / W * up).astype(np.float32); d /= np.linalg.norm(d, axis=1, keepdims=True); o = np.broadcast_to(eye, d.shape)
    az, el = np.radians(s["sun"]); L = np.array([np.sin(az) * np.cos(el), -np.cos(az) * np.cos(el), np.sin(el)], np.float32); warm = np.clip(1 - s["sun"][1] / 45, 0, 1); sunc = np.array([1.0, .95 - .25 * warm, .88 - .5 * warm]) * 1.5
    t, i = hit(o, d, T); g = np.where(d[:, 2] < -1e-4, -eye[2] / np.minimum(d[:, 2], -1e-4), 1e9); ground = (g < t) & (g < 400); any_ = ground | (i >= 0); h = np.clip(d[:, 2:3], 0, 1) ** .5
    col = np.array([.80, .86, .92]) * (1 - h) + np.array([.28, .47, .75]) * h; tt = np.where(ground, g, t)[any_]; p = o[any_] + d[any_] * tt[:, None]; gr = ground[any_]
    n = np.where(gr[:, None], (0, 0, 1), N[i[any_]]); n = np.where(((n * d[any_]).sum(-1) > 0)[:, None], -n, n); base = np.where(gr[:, None], np.array([.25, .33, .15]) * (1 + .12 * np.sin(p[:, :1] * 2.1) * np.sin(p[:, 1:2] * 1.7)), C[i[any_]])
    sh, j = hit((p + n * .01).astype(np.float32), np.broadcast_to(L, p.shape), T); lit = np.clip(n @ L, 0, 1) * (j < 0); amb = .35 + .25 * n[:, 2:3]; c = base * (lit[:, None] * sunc + amb * np.array([.85, .95, 1.1])); fog = np.clip(tt / 300, 0, 1)[:, None]; col[any_] = c * (1 - fog) + np.array([.80, .86, .92]) * fog
    im = np.clip(col, 0, 1).reshape(H, S, W, S, 3).mean((1, 3)) ** (1 / 2.2); Image.fromarray((im * 255).astype(np.uint8)).save(out, quality=90)

if __name__ == "__main__": main(*sys.argv[1:3])
