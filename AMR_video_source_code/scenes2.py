from common import *
import world as wd
from scenes1 import eqfrac, grid_cells, UNK, FREEC, OCCC

CYAN, AMB, GRN, RED, MAG, WHT, DIM, ORG, BLU, VIO = (C[k] for k in ('cyan', 'amber', 'green', 'red', 'mag', 'white', 'dim', 'orange', 'blue', 'violet'))


def fast_lines(img, segs, col, th=1):
    for (a, b) in segs: cv2.line(img, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), col, th, cv2.LINE_AA)


def grid_img(arr, cs):
    img = cv2.resize(arr.astype(np.uint8), (arr.shape[1] * cs, arr.shape[0] * cs), interpolation=cv2.INTER_NEAREST)
    img[::cs, :] = (img[::cs, :] * 0.8).astype(np.uint8); img[:, ::cs] = (img[:, ::cs] * 0.8).astype(np.uint8)
    return img


def search_state(st, astar):
    key = 'A' if astar else 'D'
    if key not in st:
        g = wd.wh_grid(); order, path, dist = wd.search(g, (2, 11), (37, 11), astar); st[key] = (g, order, path, dist)
    return st[key]


def search_img(grid, order, n, total_hint):
    ny, nx = grid.shape; img = np.zeros((ny, nx, 3), np.uint8); img[:] = (24, 36, 62); img[grid] = (80, 100, 140)
    if n > 0:
        o = np.array(order[:n]); cols = np.array([mix((30, 70, 150), (0, 208, 255), i / max(total_hint, 1)) for i in range(0)] or [(0, 0, 0)])
        k = np.arange(len(o)) / max(total_hint, 1); k = np.clip(k, 0, 1)[:, None]
        img[o[:, 1], o[:, 0]] = (np.array((30, 70, 150)) * (1 - k) + np.array((0, 208, 255)) * k).astype(np.uint8)
    return img


# ===================== CHAPTER 2 =====================
@scene('ch2_title', 2, '', ["Chapter two. Path planning for mobile robots."], sfx=[('ping', 1.0)])
def ch2_title(c, t, X): title_card(c, t, X, '02', 'PATH PLANNING', 'FOR MOBILE ROBOTS', AMB)


@scene('c2_hier', 2, 'Global and local planning', ["Path planning finds a collision-free route from a start to a goal. A mobile robot plans at two levels.",
       "The global planner uses the whole map to find a good route. It runs slowly, about once per second, and assumes the map is correct.",
       "The local planner looks only at the area around the robot, follows the global path, and avoids obstacles that were not on the map, such as people and trolleys. It runs fast, at ten to twenty hertz.",
       "A controller then turns the chosen velocities into wheel commands."], sfx=[('motor', 6, 30), ('alarm', 20.0), ('blip', 3.0)])
def c2_hier(c, t, X):
    S = X.S
    bl = [(70, 190, 'Map + Goal', '', (255, 210, 120)), (350, 300, 'Global planner', 'Dijkstra / A*   ~1 Hz', BLU), (750, 330, 'Local planner', 'DWA / potential field   ~10–20 Hz', GRN),
          (1170, 300, 'Controller', '(v, ω)   ~50 Hz', VIO), (1560, 270, 'Motors', '', (255, 210, 120))]
    sched = [0.3, S[1] - 0.5, S[2] - 0.5, S[3] - 0.5, S[3] + 1.5]
    for i, (x, w, ttl, sub, col) in enumerate(bl):
        a = a_in(t, sched[i], .7); block(c, x, 150, w, 120, ttl, sub, col, a, 25)
        if i < 4 and a > .3:
            xs = x + w; xe = bl[i + 1][0]; c.arrow(xs + 4, 210, xe - 4, 210, WHT, 3, a)
            if i == 1: c.text('path', (xs + xe) / 2, 186, 20, DIM, 'b', 'c', a)
            if i == 2: c.text('cmd', (xs + xe) / 2, 186, 20, DIM, 'b', 'c', a)
        rate = (0, 0.5, 2.5, 5, 0)[i]
        if rate and a > .5:
            pl = (t * rate) % 1.0; c.rect(x - 4 - pl * 10, 146 - pl * 10, w + 8 + pl * 20, 128 + pl * 20, (BLU, BLU, GRN, VIO, VIO)[i], (1 - pl) * 0.5, 16, th=3)
    c.text('LiDAR / costmap feed both planners — the local layer reacts to obstacles the map did not show', 960, 300, 22, DIM, 'r', 'c', a_in(t, S[2], .8))
    # warehouse
    c.panel(100, 340, 1720, 540, None, .85)
    for (x, y, w, h) in ((250, 570, 380, 60), (740, 410, 560, 60), (1480, 520, 260, 60), (1480, 770, 260, 60), (250, 800, 700, 50)): c.rect(x, y, w, h, (62, 90, 150), .95, 6)
    planned = [(180, 650), (700, 650), (700, 530), (1400, 530), (1400, 720), (1740, 720)]
    actual = [(180, 650), (700, 650), (700, 530), (880, 530), (930, 595), (1090, 595), (1140, 530), (1400, 530), (1400, 720), (1740, 720)]
    a = a_in(t, S[1], .8)
    for p, q in zip(planned[:-1], planned[1:]): c.dash(p[0], p[1], q[0], q[1], BLU, 3, a)
    c.circle(180, 650, 14, GRN, a); c.circle(1740, 720, 14, RED, a); c.text('start', 180, 690, 20, GRN, 'b', 'c', a); c.text('goal', 1740, 760, 20, RED, 'b', 'c', a)
    dense = wd.densify([(p[0] / 100, p[1] / 100) for p in actual], 0.04)
    u = Lr(t, S[1] + 1.0, X.T - 2.0); k = int(u * (len(dense) - 1)); pos = dense[k] * 100
    for i in range(0, k, 4): pass
    c.polyline([tuple(p * 100) for p in dense[:k:3]] + [tuple(pos)], GRN, 4, a)
    nxt = dense[min(k + 1, len(dense) - 1)] * 100; ang = math.atan2(nxt[1] - pos[1], nxt[0] - pos[0]) if k < len(dense) - 2 else 0
    robot_td(c, pos[0], pos[1], ang, .7, ORG, True, t * 6)
    tp = S[1] + 1.0 + 0.40 * (X.T - 2 - S[1] - 1.0) - 3.0
    pa = P(t, tp, tp + 1.0) * (1 - P(t, tp + 7, tp + 8))
    if pa > .02:
        py = 380 + 150 * min(1, (t - tp) / 2.5) if t < tp + 2.5 else 530
        c.circle(1000, py, 22, MAG, pa); c.circle(1000, py - 36, 12, MAG, pa); c.text('person (not on the map)', 1000, py + 50, 20, MAG, 'b', 'c', pa)
        c.text('local planner swerves', 1000, 660, 24, GRN, 'b', 'c', pa)


@scene('c2_graph', 2, 'Graph-based planning', ["Graph planners need the map as a graph. Nodes are places, such as grid cells, junctions and stations, and edges are possible moves with a cost, such as distance, time or energy.",
       "An occupancy grid becomes a graph by joining each free cell to its four or eight free neighbours. Straight moves cost one cell, and diagonal moves cost root two. A topological map is already a graph."], sfx=[('blip', 4.0), ('blip', 14.0)])
def c2_graph(c, t, X):
    S = X.S; cs = 64; x0, y0 = 150, 190; nx, ny = 9, 7
    grid_cells(c, x0, y0, nx, ny, cs, lambda i, j: (80, 100, 140) if (i, j) in ((3, 2), (3, 3), (6, 4), (6, 5)) else (30, 44, 74), 1)
    g = a_in(t, S[0] + 3.0, .8)
    for j in range(ny):
        for i in range(nx):
            if (i, j) not in ((3, 2), (3, 3), (6, 4), (6, 5)): c.circle(x0 + i * cs + cs / 2, y0 + j * cs + cs / 2, 7, CYAN, g)
    ci, cj = 4, 3; cx, cy = x0 + ci * cs + cs / 2, y0 + cj * cs + cs / 2
    k4 = a_in(t, S[1] + 1.0, .8); k8 = a_in(t, S[1] + 5.0, .8)
    for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        c.arrow(cx, cy, cx + dx * cs, cy + dy * cs, GRN, 4, k4, 14); c.text('1', cx + dx * cs * .5 + dy * 16, cy + dy * cs * .5 + dx * 16, 22, GRN, 'x', 'c', k4)
    for (dx, dy) in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        c.arrow(cx, cy, cx + dx * cs, cy + dy * cs, AMB, 4, k8, 14); c.text('√2', cx + dx * cs * .5 + 18, cy + dy * cs * .5 - 12 * dy, 20, AMB, 'x', 'c', k8)
    c.circle(cx, cy, 11, ORG)
    c.text('4 neighbours: straight moves cost 1', 1000, 250, 28, GRN, 'b', 'l', k4); c.text('8 neighbours: diagonal moves cost √2', 1000, 300, 28, AMB, 'b', 'l', k8)
    ta = a_in(t, S[1] + 10.0, .8)
    c.panel(960, 400, 800, 360, 'A topological map is already a graph', ta, tcol=VIO)
    nodes = [(1100, 600), (1300, 500), (1500, 620), (1650, 520)]
    for (u, v, w) in ((0, 1, '5'), (1, 2, '3'), (2, 3, '4'), (1, 3, '7')):
        c.line(*nodes[u], *nodes[v], (110, 130, 160), 4, ta); c.text(w, (nodes[u][0] + nodes[v][0]) / 2, (nodes[u][1] + nodes[v][1]) / 2 - 18, 22, AMB, 'x', 'c', ta)
    for n in nodes: c.circle(*n, 26, (220, 236, 255), ta); c.circle(*n, 26, BLU, ta, 3)
    c.text('nodes = places     edges = moves with a cost', 1360, 730, 22, DIM, 'r', 'c', ta)


@scene('c2_dijkstra', 2, "Dijkstra's algorithm", ["Dijkstra's algorithm finds the lowest-cost path from the start to every node, provided all edge costs are non-negative. It grows outward from the start like a ripple, always expanding the cheapest unexpanded node next.",
       "Set the start cost to zero and every other cost to infinity. Remove the open node with the smallest cost and mark it expanded. Relax each neighbour: if d of u plus w of u v is smaller than d of v, update d of v and remember u as its parent.",
       "Repeat until the goal is expanded, then trace the parents back to get the path."], sfx=[('scan', 5, 30), ('chime', 33.0), ('blip', 14)])
def c2_dijkstra(c, t, X):
    S = X.S; st = X.st; g, order, path, dist = search_state(st, False); cs = 34; x0, y0 = 90, 130
    n = int(P(t, S[0] + 3.0, S[1] + 22.0) * len(order)); img = search_img(g, order, n, len(order))
    gi = grid_img(img, cs); c.img[y0:y0 + gi.shape[0], x0:x0 + gi.shape[1]] = gi
    px = lambda p: (x0 + p[0] * cs + cs / 2, y0 + p[1] * cs + cs / 2)
    c.circle(*px((2, 11)), 12, GRN); c.circle(*px((37, 11)), 12, RED)
    pa = P(t, S[2], S[2] + 4.0)
    if pa > 0: 
        k = int(pa * (len(path) - 1)); c.polyline([px(p) for p in path[:k + 1]], AMB, 6)
        robot_td(c, *px(path[k]), 0, 0.35, ORG, True, t * 6)
    c.text(f'expanded: {n}', x0 + 20, y0 + 770, 26, CYAN, 'b', 'l')
    c.panel(1480, 130, 380, 750, 'STEPS', .9)
    for i, s in enumerate(('1  d(start) = 0, all others ∞', '2  take the open node with the smallest d → expanded', '3  relax each neighbour v of u', '4  repeat until goal is expanded; trace parents')):
        a = a_in(t, S[1] + 0.5 + i * 3.3, .6); c.para(s, 1500, 200 + i * 110, 340, 22, WHT, 'r', 1.25, a)
    a = a_in(t, S[1] + 12, .8); c.rect(1500, 660, 340, 90, C['dark'], .8 * a, 12); c.eq('d(v) = min( d(v), d(u) + w(u,v) )', 1670, 705, 22, CYAN, 'c', a)
    c.text('ripple from start', 700, 105, 22, DIM, 'b', 'c', a_in(t, S[0] + 3, .6))


@scene('c2_astar', 2, 'The A* algorithm', ["Dijkstra searches equally in all directions, wasting effort on nodes that lead away from the goal.",
       "A star adds a heuristic h of n, an estimate of the remaining cost from n to the goal, and always expands the node with the smallest f of n equals g of n plus h of n. Here g of n is the known cost from the start. The heuristic pulls the search towards the goal, so far fewer nodes are expanded.",
       "If h never overestimates the true remaining cost, it is admissible, and A star still returns the optimal path. Straight-line distance is admissible for eight-connected grids, and Manhattan distance for four-connected grids. With h equal to zero, A star becomes exactly Dijkstra."],
       sfx=[('scan', 3, 24), ('chime', 36.0)])
def c2_astar(c, t, X):
    S = X.S; st = X.st; cs = 22; y0 = 250
    gD, oD, pD, dD = search_state(st, False); gA, oA, pA, dA = search_state(st, True)
    rate = len(oD) / 14.0; q = max(0, t - (S[0] + 2.0)) * rate
    for (x0, nm, g, order, path, col) in ((50, 'DIJKSTRA  (h = 0)', gD, oD, pD, BLU), (1000, 'A*  (f = g + h, Euclidean h)', gA, oA, pA, AMB)):
        c.panel(x0 - 20, 160, 910, 640, None, .8); c.text(nm, x0 + 440, 195, 28, col, 'x', 'c')
        n = int(min(q, len(order))); gi = grid_img(search_img(g, order, n, len(order)), cs); c.img[y0:y0 + gi.shape[0], x0:x0 + gi.shape[1]] = gi
        px = lambda p: (x0 + p[0] * cs + cs / 2, y0 + p[1] * cs + cs / 2)
        c.circle(*px((2, 11)), 9, GRN); c.circle(*px((37, 11)), 9, RED)
        if n >= len(order): c.polyline([px(p) for p in path], AMB if col == BLU else GRN, 5)
        c.text(f'expanded: {n}', x0 + 440, 765, 30, WHT, 'x', 'c')
    a = a_in(t, S[1] + 2, .8)
    c.eq('f(n) = g(n) + h(n)', 960, 130, 48, WHT, 'c', a)
    b = a_in(t, S[1] + 14, .8)
    if b > .02:
        k = len(pA) // 2; node = pA[k]; gg = dA[node[1], node[0]]; hh = math.hypot(node[0] - 37, node[1] - 11); x0 = 1000
        nx_, ny_ = x0 + node[0] * cs + cs / 2, y0 + node[1] * cs + cs / 2
        c.circle(nx_, ny_, 12, WHT, b, 3); c.rect(nx_ - 150, ny_ + 40, 300, 100, C['dark'], .9 * b, 12); c.rect(nx_ - 150, ny_ + 40, 300, 100, WHT, b, 12, th=2)
        c.text(f'g(n) = {gg:.1f}   h(n) = {hh:.1f}', nx_, ny_ + 72, 24, WHT, 'b', 'c', b); c.text(f'f(n) = {gg + hh:.1f}', nx_, ny_ + 112, 26, AMB, 'x', 'c', b)
    d = a_in(t, S[2] + 1, .8)
    c.text('admissible: h(n) ≤ true remaining cost  →  A* is optimal', 960, 840, 28, GRN, 'b', 'c', d)
    e = a_in(t, S[2] + 22, .8)
    c.text(f'this demo: Dijkstra {len(oD)} cells,  A* {len(oA)} cells', 960, 880, 24, DIM, 'b', 'c', e)


@scene('c2_rrt', 2, 'Sampling-based planning: RRT and RRT*', ["Grids become huge when the space is large or has many dimensions, for example a car-like robot with heading, or a robot arm.",
       "Rapidly-exploring Random Trees avoid building a grid. Pick a random point, find the nearest tree node, step a short distance towards the random point, and add the new node if the step is collision-free.",
       "Every few iterations the goal itself is used as the sample. Stop when the tree reaches the goal.",
       "RRT is probabilistically complete, but it is not optimal, and its paths are jagged. RRT* adds two steps: choosing the cheapest parent nearby, and rewiring neighbours through the new node, so its path converges towards the optimum as sampling continues."],
       sfx=[('blip', 11), ('blip', 20), ('chime', 24), ('blip', 33)])
def c2_rrt(c, t, X):
    S = X.S; st = X.st
    if 'r' not in st: st['r'] = wd.rrt(2, False, 1600); st['rs'] = wd.rrt(2, True, 1600)
    sc, x0, y0 = 82, 60, 135
    PX = lambda p: (x0 + p[0] * sc, y0 + p[1] * sc)
    c.rect(x0, y0, 16 * sc, 9 * sc, (26, 40, 70), 1, 8)
    for (ox, oy, w, h) in wd.RRT_OBS: c.rect(x0 + ox * sc, y0 + oy * sc, w * sc, h * sc, (70, 96, 150), 1, 4)
    a0 = 1 - P(t, S[1] - 0.3, S[1] + 0.5)
    if a0 > .01:
        c.text('LARGE or HIGH-DIMENSIONAL space', 700, 380, 40, AMB, 'x', 'c', a0 * a_in(t, S[0] + 1, .6))
        c.text('(x, y, heading)  ·  robot arm joints  →  a grid explodes', 700, 440, 28, WHT, 'b', 'c', a0 * a_in(t, S[0] + 5, .6))
    nodes, snaps, start, goal = st['r']; nodes2, snaps2, _, _ = st['rs']
    c.circle(*PX(start), 11, GRN); c.circle(*PX(goal), 11, RED)
    pr = P(t, S[1] + 4.0, S[2] + 6.0); si = min(int(pr * (len(snaps) - 1)), len(snaps) - 1)
    ph2 = P(t, S[3] + 6.0, S[3] + 17.0)
    if t < S[3] + 3.0:
        if t > S[1] - 0.3:
            n, par, pth = snaps[si]; col = (90, 170, 230)
            fast_lines(c.img, [(PX(nodes[i]), PX(nodes[par[i]])) for i in range(1, n)], col, 1)
            if pth and si == len(snaps) - 1: c.polyline([PX(p) for p in pth], RED, 5)
            if t > S[1] + 1 and si < len(snaps) - 1:
                rs_ = np.random.RandomState(int(t * 5)); rp = (rs_.rand() * 16, rs_.rand() * 9); c.line(PX(rp)[0] - 8, PX(rp)[1], PX(rp)[0] + 8, PX(rp)[1], MAG, 2); c.line(PX(rp)[0], PX(rp)[1] - 8, PX(rp)[0], PX(rp)[1] + 8, MAG, 2)
    else:
        sj = min(int(ph2 * (len(snaps2) - 1)), len(snaps2) - 1); n, par, pth = snaps2[sj]
        fast_lines(c.img, [(PX(nodes2[i]), PX(nodes2[par[i]])) for i in range(1, n)], (90, 200, 160), 1)
        pr0 = snaps[-1][2]
        if pr0: c.polyline([PX(p) for p in pr0], RED, 3, 0.8)
        if pth: c.polyline([PX(p) for p in pth], GRN, 6)
    c.panel(1400, 135, 440, 740, None, .85)
    steps = ['1  pick a random point', '2  find the nearest tree node', '3  step a short distance toward it', '4  add the new node if collision-free']
    for i, s in enumerate(steps): c.text(s, 1425, 190 + i * 62, 24, WHT, 'r', 'l', a_in(t, S[1] + 0.5 + i * 3.5, .6))
    c.text('goal used as the sample every few iterations', 1425, 470, 21, AMB, 'b', 'l', a_in(t, S[2] + 0.3, .6))
    c.text('RRT:  jagged · not optimal', 1425, 560, 26, RED, 'b', 'l', a_in(t, S[3] + 0.3, .6)); c.text('probabilistically complete', 1425, 595, 22, DIM, 'r', 'l', a_in(t, S[3] + 0.8, .6))
    r = a_in(t, S[3] + 5.0, .6)
    c.text('RRT*  adds two steps:', 1425, 670, 26, GRN, 'x', 'l', r); c.text('• cheapest nearby parent', 1425, 710, 23, WHT, 'r', 'l', r); c.text('• rewire neighbours via new node', 1425, 745, 23, WHT, 'r', 'l', r)
    c.text('→ converges toward the optimum', 1425, 790, 22, GRN, 'b', 'l', r)


def pf_scene_world(c, ox, oy, sc, w_m, h_m):
    c.rect(ox, oy, w_m * sc, h_m * sc, (22, 34, 60), 1, 8)


@scene('c2_pf1', 2, 'Potential field method', ["The potential field method treats the robot like a charged particle. The goal attracts it, and every obstacle repels it.",
       "The robot moves in the direction of the total force, the negative gradient of the total potential U, where U is the attractive potential plus the repulsive potential.",
       "The attractive force grows with distance from the goal. The repulsive force grows sharply as the robot gets close to an obstacle, and is zero beyond the influence radius rho zero.",
       "At every instant the two forces are added as vectors, and the robot moves along the resultant: it heads towards the goal, but bends away from the obstacle."], sfx=[('motor', 20, 40), ('blip', 12), ('blip', 20)])
def c2_pf1(c, t, X):
    S = X.S; st = X.st; sc = 100; ox, oy = 80, 160
    if 'p' not in st:
        obs = [((4.0, 2.6), (4.0, 2.6), 0.5), ((6.0, 4.0), (6.0, 4.0), 0.6), ((3.4, 4.6), (3.4, 4.6), 0.4)]
        st['p'] = (obs, wd.pf_path((1, 1), (8.6, 4.4), obs, 1400, 0.035))
    obs, path = st['p']; goal = (8.6, 4.4)
    pf_scene_world(c, ox, oy, sc, 10, 6.4)
    PX = lambda q: (ox + q[0] * sc, oy + q[1] * sc)
    f = a_in(t, S[0] + 3.0, .8)
    for (a_, b_, r) in obs:
        p = PX(a_); c.circle(*p, r * sc, (90, 110, 160)); c.circle(*p, (r + 1.0) * sc, RED, .5 * f, 2)
    c.text('ρ₀', PX((4.0, 2.6))[0] + 0.5 * sc + 90, PX((4.0, 2.6))[1] - 90, 22, RED, 'b', 'c', f)
    c.circle(*PX(goal), 18, AMB); c.text('GOAL', PX(goal)[0], PX(goal)[1] - 34, 20, AMB, 'b', 'c')
    k = int(Lr(t, S[0] + 2.0, X.T - 2.5) * (len(path) - 1)); q = path[k]
    for gx in range(1, 20):
        for gy in range(1, 12):
            qq = np.array((gx * 0.5, gy * 0.5)); Fa, Fr = wd.pf_force(qq, np.array(goal), obs); F = Fa + Fr; n = np.hypot(*F)
            if n > 1e-6 and (qq[0] > 0.3):
                p = PX(qq); d = F / n * 18; col = (70, 90, 130) if np.hypot(*Fr) < 0.3 else (130, 80, 100)
                c.arrow(p[0], p[1], p[0] + d[0], p[1] + d[1], col, 2, f * .8, 8)
    c.polyline([PX(p) for p in path[:k + 1]], GRN, 4)
    Fa, Fr = wd.pf_force(q, np.array(goal), obs); p = PX(q); s_ = 28
    fa = a_in(t, S[2], .8); fr = a_in(t, S[2] + 3, .8); fs = a_in(t, S[3] + 0.5, .8)
    if fa > .02: c.arrow(p[0], p[1], p[0] + Fa[0] * s_, p[1] + Fa[1] * s_, GRN, 5, fa); c.text('F_att', p[0] + Fa[0] * s_ + 4, p[1] + Fa[1] * s_ - 16, 20, GRN, 'b', 'l', fa)
    if fr > .02 and np.hypot(*Fr) > 0.05: c.arrow(p[0], p[1], p[0] + Fr[0] * s_, p[1] + Fr[1] * s_, RED, 5, fr); c.text('F_rep', p[0] + Fr[0] * s_, p[1] + Fr[1] * s_ - 16, 20, RED, 'b', 'l', fr)
    if fs > .02: Ft = Fa + Fr; c.arrow(p[0], p[1], p[0] + Ft[0] * s_, p[1] + Ft[1] * s_, WHT, 5, fs); c.text('F', p[0] + Ft[0] * s_ + 4, p[1] + Ft[1] * s_ + 18, 22, WHT, 'x', 'l', fs)
    robot_td(c, p[0], p[1], math.atan2(*(path[min(k + 3, len(path) - 1)] - q)[::-1]), .45, ORG, True, t * 6)
    c.panel(1130, 160, 720, 640, 'EQUATIONS', .9)
    rows = [(S[1] + 1, 'U = U_{att} + U_{rep}      F = −∇U', 245, WHT), (S[2] + 0.5, 'U_{att} = ½ k_{att} ρ_{goal}^{2}   ⇒   F_{att} = −k_{att}(q − q_{goal})', 340, GRN),
            (S[2] + 4.0, 'U_{rep} = ½ η (1/ρ − 1/ρ_{0})^{2}   for ρ ≤ ρ_{0}', 435, RED), (S[2] + 7.0, 'U_{rep} = 0   for ρ > ρ_{0}', 510, RED), (S[3] + 1.0, 'F = F_{att} + F_{rep}', 610, WHT)]
    for (tt, s, y, col) in rows: c.eq(s, 1490, y, 27 if len(s) > 28 else 34, col, 'c', a_in(t, tt, .7))
    c.text('ρ = distance to nearest obstacle    ρ₀ = influence radius', 1490, 700, 22, DIM, 'r', 'c', a_in(t, S[2] + 7.5, .7)); c.text('negative gradient  →  move downhill in U', 1490, 740, 22, DIM, 'r', 'c', a_in(t, S[1] + 2, .7))


@scene('c2_pf2', 2, 'Potential field: limitations', ["The method is simple, fast and smooth, and works as a local planner in real time. But it has limitations.",
       "First, local minima. In a U-shaped obstacle, or between two obstacles, the forces cancel and the robot stops short of the goal.",
       "Second, oscillation in narrow corridors, where walls on both sides push alternately. Third, the goal may be unreachable when it lies close to an obstacle, because repulsion outweighs attraction.",
       "Remedies include random-walk escapes, navigation functions without local minima, and using the field only locally under a global planner."], sfx=[('alarm', 9), ('alarm', 19), ('blip', 28), ('chime', 33)])
def c2_pf2(c, t, X):
    S = X.S; st = X.st; sc = 62
    if 'p' not in st:
        U = [((3.5, 2.0), (6.0, 2.0), 0.05), ((3.5, 6.0), (6.0, 6.0), 0.05), ((6.0, 2.0), (6.0, 6.0), 0.05)]
        p1 = wd.pf_path((1, 4), (8, 4), U, 1500, 0.03)
        W2 = [((0, 1.3), (9, 1.3), 0.05), ((0, 3.3), (9, 3.3), 0.05)]
        xs = np.linspace(0.8, 8.6, 160); p2 = np.stack([xs, 2.3 + 0.55 * np.sin(xs * 4.2) * np.exp(-0.0 * xs)], 1)
        O3 = [((6.4, 3.0), (6.4, 3.0), 0.45)]; p3 = wd.pf_path((1, 3), (6.0, 3.0), O3, 1500, 0.03)
        st['p'] = (U, p1, W2, p2, O3, p3)
    U, p1, W2, p2, O3, p3 = st['p']
    panels = [(70, 'LOCAL MINIMUM', RED), (690, 'OSCILLATION', AMB), (1310, 'GOAL NEAR OBSTACLE', MAG)]
    for i, (x0, nm, col) in enumerate(panels):
        a = a_in(t, S[1 + (i > 0)] + (0 if i == 0 else (0 if i == 1 else 7.0)), .8)
        c.panel(x0, 150, 560, 560, nm, a, tcol=col)
        PXp = lambda q, x0=x0: (x0 + 20 + q[0] * sc, 200 + q[1] * sc)
        if a < .02: continue
        if i == 0:
            for (aa, bb, r) in U: c.line(*PXp(aa), *PXp(bb), (110, 130, 180), 8, a)
            k = int(Lr(t, S[1] + 1, S[1] + 9) * (len(p1) - 1)); c.polyline([PXp(q) for q in p1[:k + 1]], GRN, 3, a)
            pos = PXp(p1[k]); robot_td(c, *pos, 0, .4, ORG, True, t * 6, a); c.circle(*PXp((8, 4)), 12, AMB, a)
            if k > len(p1) * .8: c.text('forces cancel → stuck', PXp((4.8, 4.9))[0], PXp((4.8, 4.9))[1], 22, RED, 'x', 'c', a)
        elif i == 1:
            for (aa, bb, r) in W2: c.line(*PXp(aa), *PXp(bb), (110, 130, 180), 8, a)
            k = int(Lr(t, S[2] + 1, S[2] + 8) * (len(p2) - 1)); c.polyline([PXp(q) for q in p2[:k + 1]], GRN, 3, a)
            pos = PXp(p2[k]); robot_td(c, *pos, math.atan2(*(p2[min(k + 1, len(p2) - 1)] - p2[k])[::-1]), .4, ORG, True, t * 6, a); c.text('walls push alternately', PXp((4.3, 4.6))[0], PXp((4.3, 4.6))[1], 22, AMB, 'x', 'c', a)
        else:
            for (aa, bb, r) in O3: c.circle(*PXp(aa), r * sc, (110, 130, 180), a); c.circle(*PXp(aa), (r + 1) * sc, RED, a * .5, 2)
            k = int(Lr(t, S[2] + 8, S[2] + 15) * (len(p3) - 1)); c.polyline([PXp(q) for q in p3[:k + 1]], GRN, 3, a)
            c.circle(*PXp((6.0, 3.0)), 12, AMB, a); c.text('GOAL', PXp((6.0, 3.0))[0], PXp((6.0, 3.0))[1] + 26, 18, AMB, 'b', 'c', a)
            robot_td(c, *PXp(p3[k]), 0, .4, ORG, True, t * 6, a)
            if k > len(p3) * .8: c.text('repulsion > attraction', PXp((4.0, 1.3))[0], PXp((4.0, 1.3))[1], 22, MAG, 'x', 'c', a)
    b = a_in(t, S[3] + 0.3, .8)
    for i, s in enumerate(('random-walk escapes', 'navigation functions without local minima', 'use the field only locally, under a global planner')):
        c.rect(120 + i * 600, 750, 560, 90, C['panel'], .95 * b, 18); c.rect(120 + i * 600, 750, 560, 90, GRN, b, 18, th=3); c.para(s, 150 + i * 600, 772, 500, 26, WHT, 'b', 1.2, a_in(t, S[3] + 0.5 + i * 3, .7))


@scene('c2_dwa1', 2, 'Dynamic Window Approach: the search space', ["The Dynamic Window Approach is a local planner that searches directly in velocity space, linear velocity v and angular velocity omega, so every command it picks is one the robot can actually execute.",
       "The candidates are restricted to three sets. V s: all velocities within the robot's limits. V a: admissible velocities that still allow the robot to stop before the nearest obstacle. And V d: the dynamic window of velocities reachable within the next control period, given the acceleration limits.",
       "The search space is the intersection of the three."], sfx=[('blip', 12), ('blip', 20), ('blip', 29), ('chime', 36)])
def c2_dwa1(c, t, X):
    S = X.S; x0, y0, w, h = 160, 170, 880, 640
    c.panel(x0 - 60, y0 - 50, w + 120, h + 130, 'VELOCITY SPACE  (v, ω)', .88)
    vx = lambda v: x0 + v / 1.2 * w; wy = lambda om: y0 + h / 2 - om / 1.5 * (h / 2)
    c.line(x0, wy(0), x0 + w, wy(0), DIM, 2); c.line(x0, y0, x0, y0 + h, DIM, 2)
    for v in (0, .4, .8, 1.2): c.text(f'{v:.1f}', vx(v), y0 + h + 20, 18, DIM, 'r', 'c')
    for om in (-1.5, -1, -.5, 0, .5, 1, 1.5): c.text(f'{om:.1f}', x0 - 24, wy(om), 18, DIM, 'r', 'r')
    c.text('linear velocity v (m/s)', x0 + w / 2, y0 + h + 50, 22, DIM, 'r', 'c'); c.text('ω (rad/s)', x0 - 20, y0 - 22, 22, DIM, 'r', 'l')
    s1 = a_in(t, S[1] + 4.0, .8)
    c.rect(vx(0), wy(1.5), vx(1.2) - vx(0), wy(-1.5) - wy(1.5), BLU, .12 * s1); c.rect(vx(0), wy(1.5), vx(1.2) - vx(0), wy(-1.5) - wy(1.5), BLU, s1, 0, th=2)
    c.text('Vs : robot limits', vx(.6), wy(1.38), 24, BLU, 'b', 'c', s1)
    s2 = a_in(t, S[1] + 11.0, .8)
    c.rect(vx(0.78), wy(-0.95), vx(1.2) - vx(0.78), wy(-1.5) - wy(-0.95), RED, .35 * s2); c.text('violates Va', vx(1.0), wy(-1.22), 20, RED, 'b', 'c', s2)
    c.rect(vx(0), wy(1.5), vx(0.78) - vx(0), wy(-1.5) - wy(1.5), GRN, .08 * s2); c.text('Va : can stop before the obstacle', vx(.39), wy(1.1), 20, GRN, 'b', 'c', s2)
    s3 = a_in(t, S[1] + 19.0, .8); cv_, cw_ = 0.5, 0.0
    c.rect(vx(cv_ - .125), wy(cw_ + .4), vx(cv_ + .125) - vx(cv_ - .125), wy(cw_ - .4) - wy(cw_ + .4), VIO, .4 * s3); c.rect(vx(cv_ - .125), wy(cw_ + .4), vx(cv_ + .125) - vx(cv_ - .125), wy(cw_ - .4) - wy(cw_ + .4), VIO, s3, 0, th=3)
    for i in range(6):
        for j in range(9): c.circle(vx(cv_ - .125 + i * .05), wy(cw_ - .4 + j * .1), 3, WHT, s3)
    c.circle(vx(cv_), wy(cw_), 9, GRN, s3); c.text('Vd : dynamic window', vx(cv_) + 20, wy(cw_ + .4) - 26, 22, VIO, 'b', 'c', s3); c.text('current (v, ω)', vx(cv_) + 70, wy(0) + 24, 18, GRN, 'b', 'c', s3)
    s4 = a_in(t, S[2] + 0.3, .8)
    c.rect(vx(.375), wy(.4), vx(.625) - vx(.375), wy(-.4) - wy(.4), AMB, s4, 0, th=5)
    c.panel(1200, 170, 640, 330, 'THREE SETS', .9)
    for i, (nm, d, col) in enumerate((('Vs', 'all velocities within the robot\u2019s limits', BLU), ('Va', 'admissible: can still stop before the nearest obstacle', GRN), ('Vd', 'dynamic window: reachable in the next control period', VIO))):
        a = a_in(t, S[1] + 3.0 + i * 8.0, .7); c.text(nm, 1235, 235 + i * 90, 36, col, 'x', 'l', a); c.para(d, 1310, 218 + i * 90, 500, 23, WHT, 'r', 1.2, a)
    c.rect(1200, 540, 640, 130, C['dark'], .85 * s4, 18); c.rect(1200, 540, 640, 130, AMB, s4, 18, th=3)
    c.eq('Search space  =  V_{s}  ∩  V_{a}  ∩  V_{d}', 1520, 605, 36, WHT, 'c', s4)


@scene('c2_dwa2', 2, 'Dynamic Window Approach: scoring and selection', ["Each candidate pair is simulated for a short time and scored: G of v and omega equals alpha times heading, plus beta times dist, plus gamma times vel.||Each candidate pair is simulated for a short time and scored with G(v, ω) = α · heading + β · dist + γ · vel.",
       "Heading rewards pointing at the goal, dist rewards clearance from the nearest obstacle, and vel rewards moving fast.",
       "The best-scoring pair is sent to the motors, and the process repeats every cycle."], sfx=[('motor', 8, 28), ('blip', 12), ('chime', 25)])
def c2_dwa2(c, t, X):
    S = X.S; st = X.st
    if 'log' not in st: st['log'] = wd.dwa_run()
    log = st['log']; sc, ox, oy = 100, 70, 170
    c.rect(ox, oy, 1200, 700, (22, 34, 60), 1, 8)
    PX = lambda p: (ox + p[0] * sc, oy + p[1] * sc)
    for (x, y, r) in wd.DWA_OBS: c.circle(*PX((x, y)), r * sc, (110, 130, 180)); c.circle(*PX((x, y)), (r + 0.3) * sc, RED, .4, 2)
    goal = (11.0, 3.5); c.circle(*PX(goal), 16, AMB); c.text('GOAL', *(PX(goal)[0], PX(goal)[1] - 30), 20, AMB, 'b', 'c')
    k = int(Lr(t, S[0] + 6.0, X.T - 2.0) * (len(log) - 2)); L = log[k]; x, y, th, v, w = L['pose']
    c.polyline([PX((l['pose'][0], l['pose'][1])) for l in log[:k + 1]], GRN, 3)
    for i, (vv, ww, sco, adm, tr) in enumerate(L['cands']):
        pts = [PX((x, y))] + [PX(p) for p in tr]
        if not adm: c.polyline(pts, RED, 1, .25)
        elif i != L['best']: c.polyline(pts, mix((60, 110, 200), (255, 230, 90), clamp(sco / 1.4)), 2, .75)
    if L['best'] >= 0: c.polyline([PX((x, y))] + [PX(p) for p in L['cands'][L['best']][4]], GRN, 6)
    robot_td(c, *PX((x, y)), th, .55, ORG, True, t * 6)
    c.panel(1300, 170, 550, 700, 'SCORING', .9)
    c.eq('G(v, ω) = α·heading + β·dist + γ·vel', 1575, 250, 30, WHT, 'c', a_in(t, S[0] + 2, .7))
    for i, (nm, d, col) in enumerate((('heading', 'points at the goal', GRN), ('dist', 'clearance from the nearest obstacle', CYAN), ('vel', 'moving fast', AMB))):
        a = a_in(t, S[1] + 0.5 + i * 3.3, .6); c.text(nm, 1330, 350 + i * 90, 34, col, 'x', 'l', a); c.text(d, 1330, 388 + i * 90, 22, WHT, 'r', 'l', a)
    b = a_in(t, S[2] + 0.5, .7)
    c.text('red = not admissible', 1330, 650, 22, RED, 'b', 'l', b); c.text('blue→yellow = low→high score', 1330, 690, 22, AMB, 'b', 'l', b); c.text('green = best pair (v, ω) → motors', 1330, 730, 22, GRN, 'b', 'l', b)
    c.text(f'v = {v:.2f} m/s   ω = {w:.2f} rad/s', 1575, 800, 26, WHT, 's', 'c', b)


def cm_color(v):
    col = np.zeros(v.shape + (3,), np.uint8); col[:] = (24, 36, 62)
    k = np.clip(v / 252.0, 0, 1)[..., None]; infl = (v > 0) & (v < 253)
    gr = (np.array((70, 50, 150)) * (1 - k) + np.array((255, 215, 70)) * k)
    col = np.where(infl[..., None], gr, col); col[v >= 253] = (255, 90, 130); return col.astype(np.uint8)


@scene('c2_costmap', 2, 'Costmaps', ["Planners do not use the raw map directly. They use a costmap, where each cell holds a cost from zero, free, to two hundred and fifty-four, lethal obstacle.",
       "The costmap is built in layers. The static layer comes from the saved map. The obstacle layer comes from live lie-dar or depth data. The inflation layer spreads cost around every obstacle by the robot's radius plus a safety margin.",
       "Together they form the master costmap. A planner can then treat the robot as a point, and paths naturally stay away from walls."], sfx=[('blip', 12), ('blip', 18), ('blip', 25), ('chime', 33)])
def c2_costmap(c, t, X):
    S = X.S; st = X.st
    if 'tex' not in st:
        stat = np.zeros((28, 40), np.uint8); stat[0, :] = stat[-1, :] = stat[:, 0] = stat[:, -1] = 254; stat[6:20, 14:16] = 254; stat[4:7, 28:34] = 254
        obs = np.zeros((28, 40), np.uint8); obs[17:20, 25:28] = 254; obs[10:12, 33:35] = 254
        occ = ((stat >= 254) | (obs >= 254)).astype(np.uint8); d = cv2.distanceTransform(1 - occ, cv2.DIST_L2, 3)
        infl = np.where(d <= 2, 253, np.where(d < 7, 252 * np.exp(-0.7 * (d - 2)), 0)).astype(np.uint8); infl[occ > 0] = 0
        master = np.maximum(np.maximum(stat, obs), infl)
        st['tex'] = [cv2.resize(cm_color(m), (400, 280), interpolation=cv2.INTER_NEAREST) for m in (stat, obs, infl, master)]
    names = ['Static layer', 'Obstacle layer', 'Inflation layer', 'Master costmap']; cols = [BLU, ORG, AMB, GRN]
    iso = Iso(780, 330, 44); spread = P(t, S[1] + 0.5, S[1] + 3.0) * (1 - P(t, S[2] + 1.5, S[2] + 4.5))
    for i in range(3):
        z = i * 3.2 * spread
        vis = a_in(t, S[1] + 3.0 + i * 6.0, .8) if t >= S[1] else 0
        if t < S[1]: vis = 0
        if vis > .02: iso.floor(c, st['tex'][i], 0, 0, 10, 7, .92 * vis, z); c.text(names[i], iso.p(10, 0, z)[0] + 90, iso.p(10, 0, z)[1] + 10, 24, cols[i], 'b', 'l', vis * spread)
    mm = a_in(t, S[2] + 3.0, .8)
    if mm > .02: iso.floor(c, st['tex'][3], 0, 0, 10, 7, mm, 0.0); c.text('Master costmap  (planners use this)', 780, 770, 28, GRN, 'x', 'c', mm)
    a0 = a_in(t, S[0] + 3.0, .8)
    c.panel(1330, 150, 520, 360, 'COST SCALE', .9)
    for i in range(30):
        v = i / 29.0 * 254; col = cm_color(np.array([v]))[0]; c.rect(1360, 450 - i * 8, 60, 8, tuple(int(x) for x in col), a0)
    c.text('254  lethal obstacle', 1440, 214 + 0, 26, (255, 90, 130), 'b', 'l', a0); c.text('0  free', 1440, 450, 26, DIM, 'b', 'l', a0); c.text('inflated: cost decays with distance', 1440, 330, 22, AMB, 'r', 'l', a0)
    b = a_in(t, S[2] + 8.0, .8)
    c.text('robot = a point', 1590, 580, 40, WHT, 'x', 'c', b); c.text('paths naturally stay away from walls', 1590, 630, 26, GRN, 'b', 'c', b)
    c.para('inflation = robot radius + safety margin', 1360, 700, 460, 24, DIM, 'r', 1.2, a_in(t, S[1] + 15, .8))


@scene('c2_nav2', 2, 'ROS 2 navigation stack (Nav2)', ["In ROS 2 Nav2, a BT Navigator runs a behaviour tree that coordinates the whole system.",
       "The Planner Server computes the global path, for example NavFn using Dijkstra or A*. The Controller Server is the local planner, for example DWB, a DWA variant.",
       "Recovery behaviours, such as spin, back up and clear costmap, handle trouble. AMCL localises the robot on the map. Global and local costmaps feed the planners."], sfx=[('blip', 3), ('blip', 8), ('blip', 17), ('chime', 24)])
def c2_nav2(c, t, X):
    S = X.S
    B = {'bt': (700, 160, 520, 120, 'BT Navigator', 'behaviour tree coordinates everything', AMB), 'pl': (130, 380, 480, 130, 'Planner Server', 'global path · NavFn (Dijkstra / A*)', BLU),
         'co': (1310, 380, 480, 130, 'Controller Server', 'local planner · DWB (a DWA variant)', GRN), 'rc': (700, 380, 520, 130, 'Recovery behaviours', 'spin · back up · clear costmap', RED),
         'gm': (130, 620, 480, 110, 'Global costmap', '', VIO), 'lm': (1310, 620, 480, 110, 'Local costmap', '', VIO), 'am': (700, 620, 520, 110, 'AMCL', 'localisation on the map', CYAN)}
    tm = {'bt': S[0] + 0.5, 'pl': S[1] + 0.5, 'co': S[1] + 5.0, 'rc': S[2] + 0.5, 'am': S[2] + 3.5, 'gm': S[2] + 6.5, 'lm': S[2] + 6.5}
    al = {k: a_in(t, v, .7) for k, v in tm.items()}
    for k, (x, y, w, h, tt, sb, col) in B.items(): block(c, x, y, w, h, tt, sb, col, al[k], 28)
    def link(a, b, p0, p1, col=WHT):
        aa = min(al[a], al[b])
        if aa > .3: c.arrow(*p0, *p1, col, 3, aa); flow_dots(c, [p0, p1], t, col, 2, .5, 5)
    link('bt', 'pl', (860, 280), (400, 380)); link('bt', 'rc', (960, 280), (960, 380)); link('bt', 'co', (1060, 280), (1520, 380))
    link('gm', 'pl', (370, 620), (370, 510), VIO); link('lm', 'co', (1550, 620), (1550, 510), VIO); link('am', 'gm', (700, 675), (610, 675), CYAN); link('am', 'lm', (1220, 675), (1310, 675), CYAN)
    c.text('path', 640, 440, 20, DIM, 'b', 'c', al['pl']); c.text('cmd_vel', 1250, 440, 20, DIM, 'b', 'c', al['co']); c.text('feeds planner', 370, 560, 18, DIM, 'r', 'c', al['gm']); c.text('feeds controller', 1550, 560, 18, DIM, 'r', 'c', al['lm'])


@scene('c2_choose', 2, 'Choosing a planner', ["How do you choose a planner? Dijkstra is global and optimal, best for small graphs, but expands many nodes.",
       "A star is global and optimal with an admissible heuristic, best for grid maps of warehouses and buildings, but needs memory on very large grids.",
       "RRT and RRT star are sampling-based, suited to high-dimensional or car-like motion, but give jagged, random results.",
       "Potential field is local and reactive, giving fast smooth avoidance, but suffers local minima and oscillation. DWA is local, works in velocity space, handles dynamic obstacles and respects dynamics, but has a short horizon and can get trapped."], sfx=[('blip', 4), ('blip', 11), ('blip', 18), ('blip', 25)])
def c2_choose(c, t, X):
    S = X.S
    rows = [('Dijkstra', 'Global, graph search', 'Yes', 'Small graphs, all-pairs costs', 'Expands many nodes'), ('A*', 'Global, graph search', 'Yes (admissible h)', 'Grid maps of warehouses and buildings', 'Memory on very large grids'),
            ('RRT / RRT*', 'Global, sampling', 'No / asymptotically', 'High-dimensional or car-like motion', 'Jagged paths; random results'), ('Potential field', 'Local, reactive', 'No', 'Fast smooth avoidance', 'Local minima, oscillation'),
            ('DWA', 'Local, velocity space', 'No (best in window)', 'Dynamic obstacles; respects dynamics', 'Short horizon; can get trapped')]
    al = [a_in(t, S[0] + 3.0, .7), a_in(t, S[1] + 0.3, .7), a_in(t, S[2] + 0.3, .7), a_in(t, S[3] + 0.3, .7), a_in(t, S[3] + 8.0, .7)]
    table(c, 140, 130, [210, 290, 250, 450, 480], 118, ['Method', 'Type', 'Optimal?', 'Best for', 'Main limitation'], rows, al, sz=24)


@scene('c2_rev', 2, 'Chapter 2 · revision summary', ["Chapter two revision. Global planning is slow and uses the whole map; local planning is fast and avoids surprises.",
       "Dijkstra expands the cheapest node. A star adds a heuristic, f equals g plus h, and expands fewer nodes. R R T grows a random tree, and R R T star rewires it.",
       "Potential fields attract to the goal and repel from obstacles, but beware local minima. D W A chooses the best reachable and safe velocity every cycle.",
       "Planners use a layered costmap, and Nav2 ties planner, controller, recovery and localisation together."], sfx=[('chime', 1.0), ('blip', 9), ('blip', 19), ('blip', 29)])
def c2_rev(c, t, X):
    S = X.S
    items = ['Global: whole map, slow (~1 Hz)  ·  Local: nearby, fast (10–20 Hz)', 'Dijkstra: expand cheapest node  ·  A*: f(n) = g(n) + h(n)  ·  RRT / RRT*: random tree, rewiring',
             'Potential field: F = −∇U, beware local minima  ·  DWA: best (v, ω) in Vs ∩ Va ∩ Vd', 'Costmap layers: static + obstacle + inflation  ·  Nav2: BT Navigator, planner, controller, recovery, AMCL']
    for i, it in enumerate(items):
        a = a_in(t, S[i] + 0.4, .8); y = 220 + i * 150
        c.rect(120, y, 1680, 120, C['panel'], .95 * a, 20); c.rect(120, y, 1680, 120, AMB, a, 20, th=3)
        c.text(str(i + 1), 190, y + 60, 54, AMB, 'x', 'c', a); c.para(it, 260, y + 24, 1480, 28, WHT, 'b', 1.25, a)
    c.text('REVISION · CHAPTER 2', 960, 160, 38, AMB, 'x', 'c', a_in(t, 0.3, .6))
