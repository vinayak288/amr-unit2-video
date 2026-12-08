import numpy as np, cv2, math, re
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
C = dict(bg=(9, 14, 28), panel=(16, 26, 50), panel2=(24, 38, 70), line=(52, 72, 112), cyan=(0, 208, 255),
         amber=(255, 176, 40), green=(64, 224, 140), red=(255, 84, 84), mag=(236, 84, 170), white=(236, 243, 255),
         dim=(128, 148, 184), blue=(72, 132, 255), orange=(255, 142, 36), violet=(156, 116, 255), teal=(40, 200, 190),
         dark=(6, 10, 20), floor=(24, 36, 62))


def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def sm(x): x = clamp(x); return x * x * (3 - 2 * x)
def P(t, a, b): return sm((t - a) / max(b - a, 1e-6))
def Lr(t, a, b): return clamp((t - a) / max(b - a, 1e-6))
def lerp(a, b, k): return a + (b - a) * k
def mix(c1, c2, k): return tuple(int(lerp(c1[i], c2[i], k)) for i in range(3))
def shade(c, k): return tuple(int(clamp(v * k, 0, 255)) for v in c)


FP = {'r': '/usr/share/fonts/opentype/inter/Inter-Medium.otf', 'b': '/usr/share/fonts/opentype/inter/Inter-Bold.otf',
      'x': '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', 'm': '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',
      's': '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 'sb': '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'}
_F = {}
def F(k, sz):
    if (k, sz) not in _F: _F[(k, sz)] = ImageFont.truetype(FP[k], sz)
    return _F[(k, sz)]


def _parse(s):
    out = []
    for tok in re.findall(r'_\{[^}]*\}|\^\{[^}]*\}|[^_^]+|[_^]', s):
        if tok.startswith('_{'): out.append((tok[2:-1], 1))
        elif tok.startswith('^{'): out.append((tok[2:-1], 2))
        else: out.append((tok, 0))
    return out


_T = {}
def _sprite(s, sz, k, mth):
    key = (s, sz, k, mth)
    if key in _T: return _T[key]
    f = F(k, sz); asc, desc = f.getmetrics(); pad = 3
    if not mth:
        w = int(f.getlength(s)) + 2 * pad + 2
        im = Image.new('L', (w, asc + desc + 2 * pad), 0)
        ImageDraw.Draw(im).text((pad, pad), s, font=f, fill=255)
    else:
        fs = F(k, max(8, int(sz * 0.66))); x = 0; items = []
        for txt, mode in _parse(s):
            ff = f if mode == 0 else fs
            items.append((txt, mode, x, ff)); x += ff.getlength(txt)
        w = int(x) + 2 * pad + 2; hh = int(asc + desc + sz * 0.6) + 2 * pad
        im = Image.new('L', (w, hh), 0); d = ImageDraw.Draw(im); base = pad + int(sz * 0.25)
        for txt, mode, x0, ff in items:
            dy = 0 if mode == 0 else (int(sz * 0.28) if mode == 1 else -int(sz * 0.30))
            d.text((pad + x0, base + dy), txt, font=ff, fill=255)
    m = np.asarray(im, dtype=np.float32) / 255.0
    _T[key] = (m, m.shape[1], m.shape[0])
    return _T[key]


def twidth(s, sz, k='r'): return F(k, sz).getlength(s)


def _rr(x, y, w, h, r):
    r = min(r, w / 2, h / 2); pts = []
    for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        for k in range(7):
            a = math.radians(a0 + k * 15); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return np.array(pts, np.float32)


class Canvas:
    def __init__(self, img): self.img = img

    def _s(self, bb, a, fn):
        if a >= 0.99: fn(self.img, 0, 0); return
        if a <= 0.01: return
        x0 = max(int(bb[0]), 0); y0 = max(int(bb[1]), 0); x1 = min(int(bb[2]) + 1, W); y1 = min(int(bb[3]) + 1, H)
        if x1 <= x0 or y1 <= y0: return
        sub = self.img[y0:y1, x0:x1]; lay = sub.copy()
        fn(lay, -x0, -y0)
        cv2.addWeighted(lay, a, sub, 1 - a, 0, dst=sub)

    def rect(self, x, y, w, h, col, a=1, r=0, th=-1):
        if r <= 0:
            def fn(t, ox, oy): cv2.rectangle(t, (int(x + ox), int(y + oy)), (int(x + w + ox), int(y + h + oy)), col, th if th > 0 else -1)
        else:
            pts = _rr(x, y, w, h, r)
            def fn(t, ox, oy):
                p = np.int32((pts + (ox, oy)) * 16)
                if th <= 0: cv2.fillPoly(t, [p], col, cv2.LINE_AA, 4)
                else: cv2.polylines(t, [p], True, col, th, cv2.LINE_AA, 4)
        self._s((x - 3, y - 3, x + w + 3, y + h + 3), a, fn)

    def circle(self, x, y, r, col, a=1, th=-1):
        def fn(t, ox, oy): cv2.circle(t, (int((x + ox) * 16), int((y + oy) * 16)), max(int(r * 16), 1), col, th if th > 0 else -1, cv2.LINE_AA, 4)
        self._s((x - r - 3, y - r - 3, x + r + 3, y + r + 3), a, fn)

    def line(self, x0, y0, x1, y1, col, th=2, a=1):
        def fn(t, ox, oy): cv2.line(t, (int((x0 + ox) * 16), int((y0 + oy) * 16)), (int((x1 + ox) * 16), int((y1 + oy) * 16)), col, th, cv2.LINE_AA, 4)
        self._s((min(x0, x1) - th - 2, min(y0, y1) - th - 2, max(x0, x1) + th + 2, max(y0, y1) + th + 2), a, fn)

    def poly(self, pts, col, a=1, th=-1, closed=True):
        pts = np.array(pts, np.float32)
        def fn(t, ox, oy):
            p = np.int32((pts + (ox, oy)) * 16)
            if th <= 0: cv2.fillPoly(t, [p], col, cv2.LINE_AA, 4)
            else: cv2.polylines(t, [p], closed, col, th, cv2.LINE_AA, 4)
        self._s((pts[:, 0].min() - 3, pts[:, 1].min() - 3, pts[:, 0].max() + 3, pts[:, 1].max() + 3), a, fn)

    def polyline(self, pts, col, th=2, a=1):
        if len(pts) > 1: self.poly(pts, col, a, th, closed=False)

    def arrow(self, x0, y0, x1, y1, col, th=3, a=1, head=14):
        d = math.hypot(x1 - x0, y1 - y0)
        if d < 2: return
        ux, uy = (x1 - x0) / d, (y1 - y0) / d; hh = min(head, d * 0.6)
        self.line(x0, y0, x1 - ux * hh * 0.8, y1 - uy * hh * 0.8, col, th, a)
        self.poly([(x1, y1), (x1 - ux * hh + uy * hh * 0.45, y1 - uy * hh - ux * hh * 0.45),
                   (x1 - ux * hh - uy * hh * 0.45, y1 - uy * hh + ux * hh * 0.45)], col, a)

    def dash(self, x0, y0, x1, y1, col, th=2, a=1, dl=10, gl=8):
        d = math.hypot(x1 - x0, y1 - y0)
        if d < 1: return
        ux, uy = (x1 - x0) / d, (y1 - y0) / d; s = 0
        while s < d:
            e = min(s + dl, d)
            self.line(x0 + ux * s, y0 + uy * s, x0 + ux * e, y0 + uy * e, col, th, a); s += dl + gl

    def text(self, s, x, y, sz=32, col=None, k='r', anc='l', a=1.0, mth=False):
        if a <= 0.01 or not s: return 0
        col = col or C['white']
        m, w, h = _sprite(s, sz, k, mth)
        x0 = int(x - w / 2) if anc == 'c' else int(x - w) if anc == 'r' else int(x)
        y0 = int(y - h / 2)
        xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
        if xb <= xa or yb <= ya: return w
        mm = m[ya - y0:yb - y0, xa - x0:xb - x0] * a
        roi = self.img[ya:yb, xa:xb]
        cc = np.array(col, np.float32)
        roi[:] = (roi + (cc - roi) * mm[..., None]).astype(np.uint8)
        return w

    def eq(self, s, x, y, sz=40, col=None, anc='c', a=1.0, k='s'):
        return self.text(s, x, y, sz, col, k, anc, a, mth=True)

    def para(self, s, x, y, w, sz=30, col=None, k='r', lh=1.35, a=1.0, anc='l'):
        f = F(k, sz); lines = []; cur = ''
        for wd in s.split():
            t = (cur + ' ' + wd).strip()
            if f.getlength(t) > w and cur: lines.append(cur); cur = wd
            else: cur = t
        lines.append(cur)
        for i, l in enumerate(lines): self.text(l, x, y + i * sz * lh, sz, col, k, anc, a)
        return len(lines) * sz * lh

    def panel(self, x, y, w, h, title=None, a=0.9, col=None, border=None, r=18, tcol=None):
        self.rect(x, y, w, h, col or C['panel'], a, r)
        self.rect(x, y, w, h, border or C['line'], min(1, a + .1), r, th=2)
        if title: self.text(title, x + 20, y + 26, 24, tcol or C['cyan'], 'b')

    def card(self, x, y, w, h, title, col, a=1.0, sz=26):
        if a <= 0.01: return
        self.rect(x, y, w, h, C['panel'], 0.92 * a, 14)
        self.rect(x, y, w, h, col, a, 14, th=3)
        self.text(title, x + w / 2, y + h / 2, sz, C['white'], 'b', 'c', a)

    def bar(self, x, y, w, h, frac, col, back=None):
        self.rect(x, y, w, h, back or C['line'], 1, h // 2)
        if frac > 0.01: self.rect(x, y, max(w * clamp(frac), h), h, col, 1, h // 2)


# ---------------- backgrounds ----------------
_BG = {}
def bg(kind='grid'):
    if kind in _BG: return _BG[kind]
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    top = np.array((14, 24, 48), np.float32); bot = np.array((6, 10, 22), np.float32)
    img = top * (1 - yy) + bot * yy
    img = np.broadcast_to(img, (H, W, 3)).copy()
    xx = np.linspace(-1, 1, W, dtype=np.float32)[None, :, None]; vy = np.linspace(-1, 1, H, dtype=np.float32)[:, None, None]
    vig = 1 - 0.28 * (xx ** 2 + vy ** 2)
    img *= vig
    if kind == 'grid':
        for x in range(0, W, 60): img[:, x] += 5
        for y in range(0, H, 60): img[y, :] += 5
    _BG[kind] = np.clip(img, 0, 255).astype(np.uint8)
    return _BG[kind]


# ---------------- isometric ----------------
class Iso:
    def __init__(s, ox, oy, sc): s.ox, s.oy, s.sc = ox, oy, sc
    def p(s, x, y, z=0): return (s.ox + s.sc * (x - y) * 0.8660254, s.oy + s.sc * (x + y) * 0.5 - s.sc * z)

    def prism(s, c, base, z0, z1, col, a=1.0, edge=True):
        n = len(base); cx = sum(b[0] for b in base) / n; cy = sum(b[1] for b in base) / n
        area = sum(base[i][0] * base[(i + 1) % n][1] - base[(i + 1) % n][0] * base[i][1] for i in range(n))
        sgn = 1 if area > 0 else -1
        for i in range(n):
            p0, p1 = base[i], base[(i + 1) % n]
            ex, ey = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(ex, ey) or 1
            nx, ny = sgn * ey / L, -sgn * ex / L
            if nx + ny <= 0.02: continue
            k = clamp(0.58 + 0.24 * nx - 0.04 * ny + 0.10 * ny, 0.45, 0.95)
            q = [s.p(p0[0], p0[1], z0), s.p(p1[0], p1[1], z0), s.p(p1[0], p1[1], z1), s.p(p0[0], p0[1], z1)]
            c.poly(q, shade(col, k), a)
        top = [s.p(b[0], b[1], z1) for b in base]
        c.poly(top, shade(col, 1.12), a)
        if edge: c.poly(top, shade(col, 1.45), a * 0.6, th=1)

    def box(s, c, x, y, dx, dy, dz, col, z0=0, a=1.0):
        s.prism(c, [(x, y), (x + dx, y), (x + dx, y + dy), (x, y + dy)], z0, z0 + dz, col, a)

    def rbox(s, c, cx, cy, L, Wd, ang, z0, z1, col, a=1.0):
        ca, sa = math.cos(ang), math.sin(ang); pts = []
        for dx, dy in ((L / 2, Wd / 2), (-L / 2, Wd / 2), (-L / 2, -Wd / 2), (L / 2, -Wd / 2)):
            pts.append((cx + dx * ca - dy * sa, cy + dx * sa + dy * ca))
        s.prism(c, pts, z0, z1, col, a)

    def floor(s, c, tex, x0, y0, wm, hm, alpha=1.0, z=0, am=None):
        th, tw = tex.shape[:2]
        cs = [s.p(x0, y0, z), s.p(x0 + wm, y0, z), s.p(x0 + wm, y0 + hm, z), s.p(x0, y0 + hm, z)]
        bx0 = max(int(min(q[0] for q in cs)) - 2, 0); by0 = max(int(min(q[1] for q in cs)) - 2, 0)
        bx1 = min(int(max(q[0] for q in cs)) + 3, W); by1 = min(int(max(q[1] for q in cs)) + 3, H)
        if bx1 <= bx0 or by1 <= by0: return
        X0 = s.ox + s.sc * 0.8660254 * (x0 - y0) - bx0; Y0 = s.oy + s.sc * 0.5 * (x0 + y0) - s.sc * z - by0
        M = np.array([[s.sc * 0.8660254 * wm / tw, -s.sc * 0.8660254 * hm / th, X0],
                      [s.sc * 0.5 * wm / tw, s.sc * 0.5 * hm / th, Y0]], np.float32)
        al = am if am is not None else np.full((th, tw), 255, np.uint8)
        src = np.dstack([tex, al])
        wp = cv2.warpAffine(src, M, (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR)
        roi = c.img[by0:by1, bx0:bx1]
        a_ = wp[..., 3:4].astype(np.float32) / 255 * alpha
        roi[:] = (roi + (wp[..., :3].astype(np.float32) - roi) * a_).astype(np.uint8)


# ---------------- robot drawings ----------------
def robot_td(c, x, y, ang, s=1.0, col=None, lidar=True, sweep=0.0, a=1.0):
    col = col or C['orange']; ca, sa = math.cos(ang), math.sin(ang)
    def R(px, py): return (x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s)
    for wy in (-22, 22): c.poly([R(-14, wy - 5), R(14, wy - 5), R(14, wy + 5), R(-14, wy + 5)], (30, 36, 52), a)
    c.poly([R(-32, -20), R(32, -20), R(34, -14), R(34, 14), R(32, 20), R(-32, 20), R(-34, 14), R(-34, -14)], col, a)
    c.poly([R(-32, -20), R(32, -20), R(34, -14), R(34, 14), R(32, 20), R(-32, 20), R(-34, 14), R(-34, -14)], shade(col, 1.4), a * .7, th=2)
    c.poly([R(36, -8), R(46, 0), R(36, 8)], C['white'], a * .9)
    if lidar:
        px, py = R(8, 0); c.circle(px, py, 11 * s, (20, 30, 50), a); c.circle(px, py, 8 * s, C['cyan'], a)
        c.line(px, py, px + 9 * s * math.cos(sweep), py + 9 * s * math.sin(sweep), C['white'], 2, a)


def robot_iso(iso, c, x, y, ang, col=None, a=1.0, sweep=0.0, s=1.0):
    col = col or C['orange']
    ca, sa = math.cos(ang), math.sin(ang)
    for wy in (-0.32, 0.32):
        iso.rbox(c, x - wy * sa * s, y + wy * ca * s, 0.5 * s, 0.12 * s, ang, 0, 0.22 * s, (30, 36, 52), a)
    iso.rbox(c, x, y, 0.9 * s, 0.6 * s, ang, 0.06 * s, 0.38 * s, col, a)
    lx, ly = x + 0.15 * ca * s, y + 0.15 * sa * s
    iso.rbox(c, lx, ly, 0.2 * s, 0.2 * s, ang, 0.38 * s, 0.52 * s, (30, 40, 60), a)
    px, py = iso.p(lx, ly, 0.56 * s)
    c.circle(px, py, 5 * iso.sc / 60, C['cyan'], a)


# ---------------- scene registry & chrome ----------------
REG = []
def scene(id, ch, title, lines, sfx=None):
    def deco(fn):
        REG.append(dict(id=id, ch=ch, title=title, lines=lines, fn=fn, sfx=sfx or []))
        return fn
    return deco


CH_LABEL = {0: 'INTRODUCTION', 1: 'CHAPTER 1  ·  MAPPING & OCCUPANCY GRIDS', 2: 'CHAPTER 2  ·  PATH PLANNING',
            3: 'CHAPTER 3  ·  AUTONOMOUS NAVIGATION & MISSIONS', 4: 'NUMERICAL PROBLEMS', 5: 'EXAM REVISION'}
CH_COL = {0: C['cyan'], 1: C['cyan'], 2: C['amber'], 3: C['green'], 4: C['mag'], 5: C['violet']}


class X:  # per-scene context
    def __init__(s, S, E, T): s.S, s.E, s.T, s.st = S, E, T, {}


def chrome(c, sc, caps, t, T, notitle=False):
    if not notitle:
        c.rect(0, 0, W, 84, C['dark'], 0.55)
        col = CH_COL[sc['ch']]
        c.rect(0, 0, 8, 84, col)
        c.text(CH_LABEL[sc['ch']], 40, 26, 19, col, 'b')
        c.text(sc['title'], 40, 56, 32, C['white'], 'x')
    if caps:
        w = max(twidth(l, 34, 'r') for l in caps) + 80
        h = 26 + 46 * len(caps)
        y0 = 1036 - h
        c.rect(960 - w / 2, y0, w, h, C['dark'], 0.78, 18)
        for i, l in enumerate(caps): c.text(l, 960, y0 + 36 + 46 * i, 34, C['white'], 'r', 'c')
    c.rect(0, H - 5, W * Lr(t, 0, T), 5, CH_COL[sc['ch']], 0.9)


def wrap(text, width=1500, sz=34):
    f = F('r', sz); lines = []; cur = ''
    for wd in text.split():
        t = (cur + ' ' + wd).strip()
        if f.getlength(t) > width and cur: lines.append(cur); cur = wd
        else: cur = t
    lines.append(cur)
    return lines


def transition(img, t, T):
    if t < 0.5:
        k = sm(t / 0.5); wx = int(W * k)
        img[:, wx:] = (img[:, wx:] * 0.12).astype(np.uint8) if wx < W else img[:, wx:]
        if wx < W: img[:, max(wx - 3, 0):wx + 3] = C['cyan']
    if t > T - 0.35:
        k = clamp((T - t) / 0.35)
        img[:] = (img * k).astype(np.uint8)
