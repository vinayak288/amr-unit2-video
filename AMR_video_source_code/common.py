import numpy as np, cv2, math
from lib import *
import world as wd

CART = [(255, 170, 60), (90, 170, 255), (230, 96, 96), (120, 220, 150)]
RACK_COL = (64, 96, 160)


def a_in(t, t0, d=0.6): return P(t, t0, t0 + d)


def robot_pos(path, frac):
    i = clamp(frac) * (len(path) - 1); k = int(i); k2 = min(k + 1, len(path) - 1); f = i - k
    return path[k] * (1 - f) + path[k2] * f


_EXP = None
def explore_path():
    global _EXP
    if _EXP is None: _EXP = wd.path_poses(wd.EXPLORE, 0.1, 12)
    return _EXP


def explore_state(st, frac, nrays=120, rng=6.0):
    """advance occupancy grid along EXPLORE path up to frac; returns pose, last scan"""
    if 'grid' not in st: st['grid'] = wd.Grid(); st['k'] = 0; st['scan'] = None
    path = explore_path(); idx = int(clamp(frac) * (len(path) - 1))
    while st['k'] <= idx:
        p = path[st['k']]
        if st['k'] % 3 == 0 or st['k'] == idx: st['scan'] = (p, st['grid'].update(p[0], p[1], p[2] + 0.0 * st['k'], nrays, rng))
        st['k'] += 1
    return path[idx], st['scan']


def draw_iso_world(c, iso, tex, robots=(), beams=None, hide_boxes=False, extra=None):
    iso.floor(c, tex, 0, 0, wd.WM, wd.HM)
    iso.box(c, 0, 0, wd.WM, 0.25, 0.9, (70, 90, 130)); iso.box(c, 0, 0, 0.25, wd.HM, 0.9, (70, 90, 130))
    if beams is not None:
        for (x0, y0, x1, y1, hit) in beams:
            a, b = iso.p(x0, y0, 0.3), iso.p(x1, y1, 0.02)
            c.line(a[0], a[1], b[0], b[1], (0, 150, 190) if hit else (0, 110, 150), 1)
            if hit: c.circle(b[0], b[1], 2.2, C['white'])
    objs = []
    for i, r in enumerate(wd.RACKS): objs.append((r[0] + r[1] + (r[2] + r[3]) / 2, 'r', i))
    if not hide_boxes:
        for i, r in enumerate(wd.BOXES): objs.append((r[0] + r[1] + (r[2] + r[3]) / 2, 'b', i))
    for j, rb in enumerate(robots): objs.append((rb[0] + rb[1], 'x', j))
    objs.sort()
    for _, k, i in objs:
        if k == 'r':
            x, y, w, h = wd.RACKS[i]; iso.box(c, x, y, w, h, 1.5, RACK_COL)
            for q in range(5):
                cc = CART[(i + q) % 4]; iso.box(c, x + 0.2 + q * (w - 0.8) / 5, y + 0.15, 0.9, h - 0.3, 0.45, cc, z0=1.5)
        elif k == 'b':
            x, y, w, h = wd.BOXES[i]; iso.box(c, x, y, w, h, 0.9, (176, 130, 80))
        else:
            rb = robots[i]; robot_iso(iso, c, rb[0], rb[1], rb[2], rb[3] if len(rb) > 3 else None)
    if extra: extra()


def topdown(c, tex, x0, y0, a=1.0):
    h, w = tex.shape[:2]
    c.img[y0:y0 + h, x0:x0 + w] = tex if a >= 0.99 else (c.img[y0:y0 + h, x0:x0 + w] * (1 - a) + tex * a).astype(np.uint8)


def plot_pts(img, pts, ox, oy, sc, col, size=1):
    px = (ox + pts[:, 0] * sc).astype(int); py = (oy + pts[:, 1] * sc).astype(int)
    ok = (px > 2) & (px < W - 3) & (py > 2) & (py < H - 3); px, py = px[ok], py[ok]
    for dx in range(-size, size + 1):
        for dy in range(-size, size + 1): img[py + dy, px + dx] = col


def title_card(c, t, X, num, line1, line2, col):
    c.rect(0, 0, W, H, C['dark'], 0.35)
    cx, cy = 1350, 520
    for i, r in enumerate((120, 220, 320, 420)):
        c.circle(cx, cy, r * P(t, 0.1 + i * 0.1, 1.0), col, 0.25 + 0.1 * (i % 2), 2)
    ang = t * 1.3
    c.line(cx, cy, cx + 420 * math.cos(ang), cy + 420 * math.sin(ang), col, 3, 0.8)
    for k in range(1, 18): c.line(cx, cy, cx + 420 * math.cos(ang - k * 0.05), cy + 420 * math.sin(ang - k * 0.05), col, 2, 0.04 * (18 - k) / 3)
    c.text(num, 130, 330, 260, col, 'x', 'l', P(t, 0.2, 0.9))
    c.rect(130, 470, 700 * P(t, 0.5, 1.3), 6, col)
    c.text(line1, 130 + 60 * (1 - P(t, 0.6, 1.3)), 560, 62, C['white'], 'x', 'l', P(t, 0.6, 1.3))
    c.text(line2, 130 + 60 * (1 - P(t, 0.8, 1.5)), 640, 62, C['white'], 'x', 'l', P(t, 0.8, 1.5))
    X.st['notitle'] = True


def table(c, x, y, colw, rowh, header, rows, alphas, hcol=None, sz=24, hsz=24, first_col_bold=True):
    hcol = hcol or C['cyan']; tw = sum(colw)
    c.rect(x, y, tw, rowh, C['panel2'], 0.95, 8)
    cx = x
    for j, h in enumerate(header):
        c.text(h, cx + colw[j] / 2, y + rowh / 2, hsz, hcol, 'b', 'c'); cx += colw[j]
    for i, row in enumerate(rows):
        a = alphas[i] if i < len(alphas) else 0
        if a <= 0.01: continue
        yy = y + rowh * (i + 1) + 6
        c.rect(x, yy, tw, rowh - 6, C['panel'], 0.9 * a, 8)
        cx = x
        for j, v in enumerate(row):
            if j == 0 and first_col_bold: c.text(v, cx + 16, yy + (rowh - 6) / 2, sz, C['white'], 'b', 'l', a)
            else:
                if twidth(v, sz) > colw[j] - 24: c.para(v, cx + 14, yy + 10 + sz * .5, colw[j] - 24, sz - 3, C['white'], 'r', 1.15, a)
                else: c.text(v, cx + colw[j] / 2, yy + (rowh - 6) / 2, sz, C['white'], 'r', 'c', a)
            cx += colw[j]


def checklist(c, x, y, items, alphas, sz=30, col=None, gap=64, w=1500):
    col = col or C['green']
    for i, it in enumerate(items):
        a = alphas[i]
        if a <= 0.01: continue
        yy = y + i * gap
        c.circle(x + 18, yy, 17, col, a, 3); 
        c.polyline([(x + 9, yy), (x + 16, yy + 8), (x + 28, yy - 8)], col, 4, a)
        c.para(it, x + 54, yy - sz * 0.6, w, sz, C['white'], 'r', 1.2, a)


def flow_dots(c, pts, t, col, n=4, speed=0.5, r=6):
    d = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts[:-1], pts[1:])]; L = sum(d)
    for k in range(n):
        s = ((t * speed + k / n) % 1.0) * L; acc = 0
        for i, di in enumerate(d):
            if acc + di >= s:
                f = (s - acc) / max(di, 1e-6); c.circle(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f, r, col); break
            acc += di


def block(c, x, y, w, h, title, sub, col, a=1.0, tsz=26):
    c.rect(x, y, w, h, C['panel'], 0.95 * a, 14); c.rect(x, y, w, h, col, a, 14, th=3)
    c.text(title, x + w / 2, y + h / 2 - (14 if sub else 0), tsz, C['white'], 'b', 'c', a)
    if sub: c.text(sub, x + w / 2, y + h / 2 + 20, 20, C['dim'], 'r', 'c', a)


def pin(c, x, y, col, a=1.0, r=16):
    c.circle(x, y - r, r, col, a); c.poly([(x - r * .8, y - r * .5), (x + r * .8, y - r * .5), (x, y + r * .6)], col, a); c.circle(x, y - r, r * .4, C['dark'], a)


def sweep_cur(X, t):
    return max([i for i, s in enumerate(X.S) if s <= t] or [-1])
