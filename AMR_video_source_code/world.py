import numpy as np, cv2, math, heapq
from scipy.ndimage import gaussian_filter1d

CELL = 0.25; WM, HM = 24.0, 16.0; GW, GH = 96, 64
RACKS = [(4, 3.5, 6, 1.2), (4, 6, 6, 1.2), (13, 3.5, 6, 1.2), (13, 6, 6, 1.2), (4, 10, 6, 1.2), (13, 10, 6, 1.2)]
BOXES = [(14.0, 12.6, 1.0, 0.9), (1.8, 11.5, 1.0, 1.0), (20.6, 5.0, 0.9, 1.5), (15.5, 7.6, 0.9, 0.9)]
LOOP = [(2, 2), (11.5, 2), (11.5, 9), (2, 9), (2, 2)]
EXPLORE = [(2, 2), (11.5, 2), (11.5, 9), (2, 9), (2, 14), (11.5, 14), (21.5, 14), (21.5, 9), (11.5, 9)]


def build_gt():
    g = np.zeros((GH, GW), bool)
    g[0, :] = g[-1, :] = True; g[:, 0] = g[:, -1] = True
    for (x, y, w, h) in RACKS + BOXES:
        g[int(y / CELL):int((y + h) / CELL), int(x / CELL):int((x + w) / CELL)] = True
    return g


GT = build_gt()


def densify(wps, step=0.25):
    pts = [wps[0]]
    for a, b in zip(wps[:-1], wps[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(int(d / step), 1)
        for i in range(1, n + 1): pts.append((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n))
    return np.array(pts)


def path_poses(wps, step=0.25, smooth=4):
    p = densify(wps, step)
    x = gaussian_filter1d(p[:, 0], smooth, mode='nearest'); y = gaussian_filter1d(p[:, 1], smooth, mode='nearest')
    th = np.unwrap(np.arctan2(np.gradient(y), np.gradient(x)))
    return np.stack([x, y, th], 1)


def cast(gt, x, y, ang0, n=120, rng=6.0, step=0.1):
    angs = ang0 + np.linspace(0, 2 * np.pi, n, endpoint=False)
    r = np.arange(step, rng + step, step)
    px = x + np.cos(angs)[:, None] * r[None, :]; py = y + np.sin(angs)[:, None] * r[None, :]
    ix = (px / CELL).astype(int); iy = (py / CELL).astype(int)
    oob = (ix < 0) | (ix >= GW) | (iy < 0) | (iy >= GH)
    ixc = np.clip(ix, 0, GW - 1); iyc = np.clip(iy, 0, GH - 1)
    hit = gt[iyc, ixc] | oob
    anyh = hit.any(1); first = np.where(anyh, hit.argmax(1), len(r) - 1)
    return angs, r[first], anyh, first, ixc, iyc


class Grid:
    def __init__(s): s.L = np.zeros((GH, GW), np.float32)

    def update(s, x, y, ang0, n=120, rng=6.0, lf=-0.45, lo=0.9):
        angs, rr, hit, first, ixc, iyc = cast(GT, x, y, ang0, n, rng)
        flat = iyc * GW + ixc; K = flat.shape[1]
        dup = np.zeros_like(flat, bool); dup[:, 1:] = flat[:, 1:] == flat[:, :-1]
        free = (np.arange(K)[None, :] < first[:, None]) & ~dup
        Lf = s.L.reshape(-1)
        np.add.at(Lf, flat[free], lf)
        hr = np.where(hit)[0]
        np.add.at(Lf, flat[hr, first[hr]], lo)
        np.clip(s.L, -6, 6, out=s.L)
        return angs, rr, hit


def grid_tex(L, cp=9, lines=True):
    a = np.clip(L / 3.0, -1, 1)[..., None]
    unk = np.array((34, 44, 70), np.float32); free = np.array((205, 236, 250), np.float32); occ = np.array((255, 84, 84), np.float32)
    col = np.where(a < 0, unk + (free - unk) * (-a), unk + (occ - unk) * a)
    img = cv2.resize(col.astype(np.uint8), (L.shape[1] * cp, L.shape[0] * cp), interpolation=cv2.INTER_NEAREST)
    if lines:
        img[::cp, :] = (img[::cp, :] * 0.8).astype(np.uint8); img[:, ::cp] = (img[:, ::cp] * 0.8).astype(np.uint8)
    return img


def gt_tex(cp=9):
    img = np.zeros((GH, GW, 3), np.uint8); img[:] = (40, 56, 90)
    img[GT] = (150, 170, 210)
    img = cv2.resize(img, (GW * cp, GH * cp), interpolation=cv2.INTER_NEAREST)
    img[::cp, :] = (img[::cp, :] * 0.85).astype(np.uint8); img[:, ::cp] = (img[:, ::cp] * 0.85).astype(np.uint8)
    return img


def wrap(a): return (a + np.pi) % (2 * np.pi) - np.pi


def slam_run(seed=5, bias=0.0030, scale=0.012):
    rng = np.random.RandomState(seed)
    tr = path_poses(LOOP, 0.25, 4); N = len(tr)
    est = np.zeros_like(tr); est[0] = tr[0]
    for i in range(1, N):
        d = math.hypot(*(tr[i, :2] - tr[i - 1, :2])); dth = tr[i, 2] - tr[i - 1, 2]
        dm = d * (1 + scale) + rng.randn() * 0.004; dthm = dth + bias + rng.randn() * 0.002
        est[i, 2] = est[i - 1, 2] + dthm
        est[i, 0] = est[i - 1, 0] + dm * math.cos(est[i - 1, 2] + dthm / 2); est[i, 1] = est[i - 1, 1] + dm * math.sin(est[i - 1, 2] + dthm / 2)
    scans = []
    for i in range(N):
        angs, rr, hit, _, _, _ = cast(GT, tr[i, 0], tr[i, 1], tr[i, 2], 90, 6.0)
        rr = rr + rng.randn(len(rr)) * 0.02
        la = angs - tr[i, 2]
        scans.append(np.stack([rr[hit] * np.cos(la[hit]), rr[hit] * np.sin(la[hit])], 1))
    return tr, est, scans


def pose_pts(pose, sc):
    c, s = math.cos(pose[2]), math.sin(pose[2])
    return np.stack([pose[0] + sc[:, 0] * c - sc[:, 1] * s, pose[1] + sc[:, 0] * s + sc[:, 1] * c], 1)


# ---------- grid search ----------
def wh_grid(nx=40, ny=22):
    g = np.zeros((ny, nx), bool)
    g[0:14, 12:14] = True; g[8:22, 24:26] = True
    return g


def search(grid, s, g, astar=True):
    ny, nx = grid.shape; INF = 1e9
    dist = np.full((ny, nx), INF); dist[s[1], s[0]] = 0; par = {}
    pq = [(0, 0, s)]; closed = np.zeros((ny, nx), bool); order = []; cnt = 0
    h = (lambda c: math.hypot(c[0] - g[0], c[1] - g[1])) if astar else (lambda c: 0.0)
    while pq:
        f, _, cur = heapq.heappop(pq)
        if closed[cur[1], cur[0]]: continue
        closed[cur[1], cur[0]] = True; order.append(cur)
        if cur == g: break
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx == 0 and dy == 0: continue
                nxp, nyp = cur[0] + dx, cur[1] + dy
                if not (0 <= nxp < nx and 0 <= nyp < ny) or grid[nyp, nxp] or closed[nyp, nxp]: continue
                if dx and dy and (grid[cur[1], cur[0] + dx] or grid[cur[1] + dy, cur[0]]): continue
                nd = dist[cur[1], cur[0]] + (math.sqrt(2) if dx and dy else 1)
                if nd < dist[nyp, nxp]:
                    dist[nyp, nxp] = nd; par[(nxp, nyp)] = cur; cnt += 1
                    heapq.heappush(pq, (nd + h((nxp, nyp)), cnt, (nxp, nyp)))
    path = [g]
    while path[-1] != s and path[-1] in par: path.append(par[path[-1]])
    return order, path[::-1], dist


# ---------- RRT / RRT* ----------
RRT_OBS = [(4.5, 3.5, 1.5, 5.5), (8.5, 0.0, 1.5, 5.5), (11.5, 3.0, 1.2, 6.0)]
RRT_W, RRT_H = 16.0, 9.0


def free_seg(a, b):
    for k in range(9):
        x = a[0] + (b[0] - a[0]) * k / 8; y = a[1] + (b[1] - a[1]) * k / 8
        if x < 0 or y < 0 or x > RRT_W or y > RRT_H: return False
        for (ox, oy, w, h) in RRT_OBS:
            if ox - 0.15 <= x <= ox + w + 0.15 and oy - 0.15 <= y <= oy + h + 0.15: return False
    return True


def rrt(seed=2, star=False, iters=1600, step=0.6, snaps=40):
    rng = np.random.RandomState(seed); start = np.array((1.0, 4.5)); goal = np.array((14.8, 1.5))
    nodes = [start]; par = [-1]; cost = [0.0]; snapshots = []; reached = -1; every = max(iters // snaps, 1)
    for it in range(iters):
        smp = goal if rng.rand() < 0.08 else np.array((rng.rand() * RRT_W, rng.rand() * RRT_H))
        arr = np.array(nodes); d = np.hypot(*(arr - smp).T); j = int(d.argmin())
        v = smp - arr[j]; L = np.hypot(*v)
        new = arr[j] + v / L * min(step, L) if L > 1e-6 else None
        if new is not None and free_seg(arr[j], new):
            bj, bc = j, cost[j] + np.hypot(*(new - arr[j]))
            near = []
            if star:
                dn = np.hypot(*(arr - new).T); near = [int(i) for i in np.where(dn < 1.6)[0] if free_seg(arr[i], new)]
                for i in near:
                    c = cost[i] + dn[i]
                    if c < bc: bj, bc = i, c
            nodes.append(new); par.append(bj); cost.append(bc); ni = len(nodes) - 1
            if star:
                for i in near:
                    c = bc + np.hypot(*(arr[i] - new))
                    if c < cost[i] - 1e-9: par[i] = ni; cost[i] = c
            if np.hypot(*(new - goal)) < 0.5 and free_seg(new, goal):
                if reached < 0 or cost[ni] < cost[reached]: reached = ni
        if not star and reached >= 0: pass
        if it % every == 0 or (not star and reached >= 0):
            snapshots.append((len(nodes), list(par), _rpath(nodes, par, reached)))
            if not star and reached >= 0: break
    snapshots.append((len(nodes), list(par), _rpath(nodes, par, reached)))
    return np.array(nodes), snapshots, start, goal


def _rpath(nodes, par, r):
    if r < 0: return None
    p = []; i = r
    while i >= 0: p.append(tuple(nodes[i])); i = par[i]
    return p[::-1]


def plen(p): return sum(math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(p[:-1], p[1:])) if p else 0


# ---------- potential field ----------
def seg_nearest(p, a, b):
    ab = b - a; L2 = (ab ** 2).sum()
    t = 0 if L2 < 1e-9 else clamp01(((p - a) * ab).sum() / L2)
    return a + ab * t


def clamp01(x): return max(0.0, min(1.0, x))


def pf_force(q, goal, segs, katt=1.0, eta=1.0, rho0=1.0, sat=3.0):
    Fa = -katt * (q - goal)
    n = np.hypot(*Fa)
    if n > sat: Fa = Fa / n * sat
    Fr = np.zeros(2)
    for (a, b, rad) in segs:
        nn = seg_nearest(q, np.array(a, float), np.array(b, float)); v = q - nn; d = max(np.hypot(*v) - rad, 0.05)
        if d <= rho0: Fr += eta * (1 / d - 1 / rho0) * (1 / d ** 2) * v / max(np.hypot(*v), 1e-6)
    return Fa, Fr


def pf_path(start, goal, segs, steps=900, step=0.03, **kw):
    q = np.array(start, float); goal = np.array(goal, float); path = [q.copy()]
    for _ in range(steps):
        Fa, Fr = pf_force(q, goal, segs, **kw); F = Fa + Fr; n = np.hypot(*F)
        if n < 0.05 or np.hypot(*(q - goal)) < 0.08: break
        q = q + F / n * min(step, n * 0.1); path.append(q.copy())
    return np.array(path)


# ---------- DWA ----------
DWA_OBS = [(4.2, 3.9, 0.5), (6.4, 3.1, 0.55), (8.4, 4.0, 0.5)]


def dwa_traj(x, y, th, v, w, T=2.0, dt=0.1):
    pts = []
    for _ in range(int(T / dt)):
        th += w * dt; x += v * math.cos(th) * dt; y += v * math.sin(th) * dt; pts.append((x, y, th))
    return pts


def dwa_run(goal=(11.0, 3.5), steps=70):
    x, y, th, v, w = 1.0, 3.5, 0.0, 0.0, 0.0
    ctl = 0.25; amax = 1.2; wmax_acc = 4.0; log = []
    for k in range(steps):
        cands = []
        for vv in np.linspace(max(v - amax * ctl, 0), min(v + amax * ctl, 1.0), 5):
            for ww in np.linspace(max(w - wmax_acc * ctl, -1.5), min(w + wmax_acc * ctl, 1.5), 9):
                tr = dwa_traj(x, y, th, vv, ww, 1.6)
                clear = min(min(math.hypot(px - ox, py - oy) - r - 0.3 for ox, oy, r in DWA_OBS) for px, py, _ in tr)
                clear = min(clear, 2.0)
                adm = clear > 0 and vv <= math.sqrt(2 * max(clear, 0) * 1.5)
                ex, ey, eth = tr[-1]
                ang = abs(wrap(math.atan2(goal[1] - ey, goal[0] - ex) - eth))
                heading = 1 - ang / math.pi
                score = 0.6 * heading + 0.2 * (clear / 2.0) + 0.8 * (vv / 1.0) if adm else -1
                cands.append((vv, ww, score, adm, [(p[0], p[1]) for p in tr]))
        bi = int(np.argmax([c[2] for c in cands]))
        log.append(dict(pose=(x, y, th, v, w), cands=cands, best=bi))
        v, w = cands[bi][0], cands[bi][1]
        th += w * ctl; x += v * math.cos(th) * ctl; y += v * math.sin(th) * ctl
        if math.hypot(goal[0] - x, goal[1] - y) < 0.4: break
    log.append(dict(pose=(x, y, th, v, w), cands=[], best=-1))
    return log


if __name__ == '__main__':
    tr, est, sc = slam_run()
    print('N', len(tr), 'end err', est[-1] - tr[-1], np.hypot(*(est[-1, :2] - tr[-1, :2])))
    g = wh_grid(); o1, p1, _ = search(g, (2, 11), (37, 11), False); o2, p2, _ = search(g, (2, 11), (37, 11), True)
    print('dijkstra', len(o1), 'astar', len(o2), len(p1), len(p2))
    n, sn, s, gl = rrt(); print('rrt nodes', len(n), 'path', plen(sn[-1][2]) if sn[-1][2] else None)
    n2, sn2, _, _ = rrt(star=True, iters=1600); print('rrt*', len(n2), plen(sn2[-1][2]) if sn2[-1][2] else None)
    segs = [((4, 3), (4, 3), 0.4)]
    p = pf_path((1, 1), (5, 4), [((2.6, 2.4), (2.6, 2.4), 0.4)]); print('pf', p[-1], len(p))
    U = [((3.5, 2), (6, 2), 0.05), ((3.5, 6), (6, 6), 0.05), ((6, 2), (6, 6), 0.05)]
    p = pf_path((1, 4), (8, 4), U, steps=2500); print('trap', p[-1], len(p))
    log = dwa_run(); print('dwa steps', len(log), log[-1]['pose'])
