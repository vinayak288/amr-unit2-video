from common import *
import world as wd

CYAN, AMB, GRN, RED, MAG, WHT, DIM, ORG, BLU, VIO = (C[k] for k in ('cyan', 'amber', 'green', 'red', 'mag', 'white', 'dim', 'orange', 'blue', 'violet'))


def eqfrac(c, pre, num, den, post, cx, y, sz, col=WHT, a=1.0):
    k = 's'; wp = twidth(pre, sz, k); wq = twidth(post, sz, k); wn = twidth(num, int(sz * .8), k); wdn = twidth(den, int(sz * .8), k); wf = max(wn, wdn) + 12
    tot = wp + wf + wq; x = cx - tot / 2
    c.text(pre, x, y, sz, col, k, 'l', a); xf = x + wp
    c.text(num, xf + wf / 2, y - sz * 0.55, int(sz * .8), col, k, 'c', a, mth=True); c.text(den, xf + wf / 2, y + sz * 0.55, int(sz * .8), col, k, 'c', a, mth=True)
    c.line(xf + 2, y, xf + wf - 2, y, col, 2, a); c.text(post, xf + wf, y, sz, col, k, 'l', a)


def grid_cells(c, x0, y0, nx, ny, cs, colfn, alpha=1.0, lines=True):
    for j in range(ny):
        for i in range(nx):
            col = colfn(i, j)
            if col is not None: c.rect(x0 + i * cs, y0 + j * cs, cs, cs, col, alpha)
    if lines:
        for i in range(nx + 1): c.line(x0 + i * cs, y0, x0 + i * cs, y0 + ny * cs, (14, 22, 42), 1, 0.9 * alpha)
        for j in range(ny + 1): c.line(x0, y0 + j * cs, x0 + nx * cs, y0 + j * cs, (14, 22, 42), 1, 0.9 * alpha)


UNK = (34, 44, 70); FREEC = (205, 236, 250); OCCC = (255, 84, 84)


# ===================== INTRO =====================
@scene('intro_title', 0, '', ["Welcome to Autonomous Mobile Robots: complete Unit Two, explained.",
                              "These animations follow the Unit-II study notes compiled by Dr. Rakesh P. Tapaskar at KLE Technological University."],
       sfx=[('scan', 1.0, 14.0), ('ping', 2.5), ('ping', 5.0), ('motor', 1.0, 15.0)])
def intro_title(c, t, X):
    st = X.st; st['notitle'] = True
    iso = Iso(1150, 300, 30); path = explore_path(); fr = Lr(t, 0.5, X.T - 1.5)
    pose, scan = explore_state(st, fr)
    beams = []
    if scan:
        p, (angs, rr, hit) = scan
        beams = [(p[0], p[1], p[0] + rr[i] * math.cos(angs[i]), p[1] + rr[i] * math.sin(angs[i]), hit[i]) for i in range(0, len(angs), 2)]
    draw_iso_world(c, iso, wd.grid_tex(st['grid'].L), [(pose[0], pose[1], pose[2], ORG)], beams)
    c.rect(0, 90, 760, 560, C['bg'], 0.55)
    a = P(t, 0.3, 1.2)
    c.text('26EARE301  ·  UNIT II', 70, 150, 26, CYAN, 'b', 'l', a)
    for i, w in enumerate(('AUTONOMOUS', 'MOBILE', 'ROBOTS')):
        c.text(w, 70 - 40 * (1 - P(t, 0.5 + i * .25, 1.4 + i * .25)), 250 + i * 100, 92, WHT, 'x', 'l', P(t, 0.5 + i * .25, 1.4 + i * .25))
    c.rect(70, 545, 620 * P(t, 1.6, 2.6), 5, AMB)
    c.text('COMPLETE UNIT II EXPLAINED', 70, 590, 38, AMB, 'b', 'l', P(t, 1.8, 2.6))
    c.text('Mapping  ·  Path Planning  ·  Autonomous Navigation', 70, 635, 24, DIM, 'r', 'l', P(t, 2.2, 3.0))


@scene('intro_story', 0, 'The story of Unit II', ["Unit Two is one story.",
       "A robot first builds a map. Then it plans a route on that map, and avoids obstacles while driving it.",
       "Finally, a navigation architecture organises planning, reacting, missions, fleets and safety into a working system."], sfx=[('blip', 1.0), ('blip', 3.0), ('chime', 9.0)])
def intro_story(c, t, X):
    S = X.S; xs = [150, 720, 1290]; cols = [CYAN, AMB, GRN]; titles = ['1  MAP', '2  PLAN', '3  NAVIGATE']; subs = ['build the map', 'route + obstacle avoidance', 'architecture · missions · fleets · safety']
    for i in range(3):
        a = a_in(t, S[1] + i * 3.2 if i < 2 else S[2], 0.8)
        if i == 0: a = a_in(t, S[1], 0.8)
        y = 260 + 20 * (1 - a)
        c.rect(xs[i], y, 480, 470, C['panel'], 0.92 * a, 22); c.rect(xs[i], y, 480, 470, cols[i], a, 22, th=3)
        c.text(titles[i], xs[i] + 240, y + 50, 42, cols[i], 'x', 'c', a); c.text(subs[i], xs[i] + 240, y + 420, 24, DIM, 'r', 'c', a)
        ix, iy = xs[i] + 90, y + 100
        if i == 0:
            rs = np.random.RandomState(4)
            grid_cells(c, ix, iy, 10, 8, 30, lambda a_, b_: FREEC if (a_ + b_) % 5 else OCCC if (a_ * b_) % 7 == 0 else UNK, a)
        elif i == 1:
            grid_cells(c, ix, iy, 10, 8, 30, lambda a_, b_: (60, 80, 120) if (a_ == 4 and b_ < 5) or (a_ == 7 and b_ > 2) else (30, 44, 74), a)
            pts = [(ix + 15, iy + 225), (ix + 105, iy + 225), (ix + 105, iy + 195), (ix + 195, iy + 195), (ix + 195, iy + 60), (ix + 285, iy + 60)]
            c.polyline(pts, AMB, 5, a); c.circle(*pts[0], 9, GRN, a); c.circle(*pts[-1], 9, RED, a)
        else:
            for k, (nm, col) in enumerate((('deliberative', BLU), ('executive', VIO), ('reactive', GRN))):
                c.rect(ix, iy + k * 70, 300, 56, col, 0.85 * a, 10); c.text(nm, ix + 150, iy + k * 70 + 28, 24, WHT, 'b', 'c', a)
    for i in range(2):
        a = a_in(t, S[1] + 3.0 + i * 3.0 if i == 0 else S[2] - 0.2, 0.6)
        c.arrow(xs[i] + 490, 495, xs[i + 1] - 10, 495, WHT, 5, a)
        if a > .5: flow_dots(c, [(xs[i] + 490, 495), (xs[i + 1] - 10, 495)], t, WHT, 2, 0.6, 5)


# ===================== CHAPTER 1 =====================
@scene('ch1_title', 1, '', ["Chapter one. Mapping and occupancy grid methods."], sfx=[('ping', 1.0)])
def ch1_title(c, t, X): title_card(c, t, X, '01', 'MAPPING AND', 'OCCUPANCY GRID METHODS', CYAN)


@scene('c1_why', 1, 'Why a robot needs a map', ["A map is the robot's memory of its environment.",
       "Localisation compares sensor readings with the map to find the robot's pose. Path planning searches the map for a route. Mission execution names places in the map, like go to dock three.",
       "Without a map, the robot can only react to what it sees at this instant.",
       "Mapping means estimating the map m from sensor data. If the robot's poses are known, this is mapping with known poses. If the poses are also unknown, the problem becomes SLAM."],
       sfx=[('motor', 1, 20), ('blip', 5.0), ('blip', 8.0), ('blip', 11.0), ('blip', 22.0)])
def c1_why(c, t, X):
    S = X.S; iso = Iso(600, 190, 25); path = explore_path()
    pose = robot_pos(path, Lr(t, S[0], S[3] + 1) * 0.55)
    draw_iso_world(c, iso, wd.gt_tex(), [(pose[0], pose[1], pose[2], ORG)])
    c.text('A MAP  =  THE ROBOT\u2019S MEMORY', 630, 700, 40, CYAN, 'x', 'c', a_in(t, S[0], 0.8))
    names = [('Localisation', 'sensor readings vs map  →  pose', CYAN), ('Path planning', 'search the map for a route', AMB), ('Mission execution', 'names places: \u201cgo to dock 3\u201d', GRN)]
    for k, (n, s, col) in enumerate(names):
        a = a_in(t, S[1] + k * (X.E[1] - S[1]) / 3.3, 0.7); y = 170 + k * 150 + 14 * (1 - a)
        c.rect(1010, y, 780, 120, C['panel'], 0.92 * a, 16); c.rect(1010, y, 780, 120, col, a, 16, th=3)
        c.text(n, 1050, y + 38, 32, WHT, 'x', 'l', a); c.text(s, 1050, y + 82, 24, DIM, 'r', 'l', a)
        if k == 0: c.circle(1740, y + 60, 28, col, a, 3); c.circle(1740, y + 60, 8, col, a)
        if k == 1: c.polyline([(1710, y + 85), (1730, y + 40), (1760, y + 70), (1780, y + 30)], col, 4, a)
        if k == 2: pin(c, 1745, y + 85, col, a)
    f = P(t, S[2], S[2] + 1.0) * (1 - P(t, S[3] - 0.3, S[3] + 0.4))
    if f > 0.01:
        px, py = iso.p(pose[0], pose[1], 0.3); x0, y0, x1, y1 = 280, 190, 990, 620
        roi = c.img[y0:y1, x0:x1]; orig = roi.copy(); roi[:] = (orig * (1 - 0.9 * f)).astype(np.uint8)
        m = np.zeros(roi.shape[:2], np.uint8); cv2.circle(m, (int(px - x0), int(py - y0)), 120, 255, -1, cv2.LINE_AA); m = cv2.GaussianBlur(m, (41, 41), 0)[..., None] / 255.0 * f
        roi[:] = (roi * (1 - m) + orig * m).astype(np.uint8)
        c.text('no map  →  only what is seen right now', 635, 650, 30, AMB, 'b', 'c', f)
    g = P(t, S[3] - 0.3, S[3] + 0.5)
    if g > 0.01:
        c.rect(0, 90, W, 810, C['bg'], g)
        blocks = [(160, 300, 360, 110, 'Sensor data  z', None, CYAN), (770, 300, 400, 110, 'MAPPING', 'estimate the map  m', AMB), (1400, 300, 340, 110, 'Map  m', None, GRN)]
        for k, (x, y, w, h, tt, sb, col) in enumerate(blocks): block(c, x, y, w, h, tt, sb, col, a_in(t, S[3] + 0.3 + k * 1.2, .6))
        for x0, x1, k in ((520, 770, 0), (1170, 1400, 1)):
            a = a_in(t, S[3] + 1.0 + k * 1.2, .5); c.arrow(x0, 355, x1, 355, WHT, 5, a)
        a = a_in(t, S[3] + 5.0, .8)
        c.arrow(970, 410, 560, 540, WHT, 4, a); c.arrow(970, 410, 1360, 540, WHT, 4, a)
        block(c, 300, 540, 520, 140, 'Poses known', 'mapping with known poses (occupancy grids)', GRN, a)
        a = a_in(t, S[3] + 9.0, .8)
        block(c, 1100, 540, 520, 140, 'Poses unknown too', 'the problem becomes  SLAM', MAG, a)


@scene('c1_metric', 1, 'Metric, topological and hybrid maps',
       ["A metric map stores the geometry of the world in one global coordinate frame: where walls are, how far apart things are, and the size of free space. Occupancy grids, landmark maps and point clouds are metric maps.",
        "A topological map stores only places, called nodes, and the connections between them, called edges, like a metro route map. It says the dock connects to the junction, but not exactly where the dock is.",
        "Metric maps give high geometric accuracy for fine paths and precise docking, but they are large and sensitive to drift. Topological maps are small and allow fast route-level planning, but hold no geometry.",
        "Real systems combine both. A hybrid map keeps a topological graph of rooms and corridors, with a small metric grid inside each node for precise motion."],
       sfx=[('blip', 1.5), ('blip', 12.0), ('chime', 33.0)])
def c1_metric(c, t, X):
    S = X.S; E = X.E
    nodes = {'Aisle 1': (1180, 250), 'Aisle 2': (1600, 250), 'Junction': (1390, 440), 'Dock': (1180, 640), 'Packing': (1600, 640)}
    edges = [('Aisle 1', 'Junction'), ('Aisle 2', 'Junction'), ('Junction', 'Dock'), ('Junction', 'Packing'), ('Aisle 2', 'Packing')]
    hy = P(t, S[3], S[3] + 1.5)
    # metric panel
    a1 = a_in(t, S[0], 0.8) * (1 - 0.0 * hy)
    c.panel(90, 130, 800, 640, '(a) METRIC MAP · occupancy grid', 0.9 * a1)
    walls = set()
    for i in range(24): walls |= {(i, 0), (i, 15)}
    for j in range(16): walls |= {(0, j), (23, j)}
    for j in range(1, 9): walls.add((7, j))
    for j in range(5, 15): walls.add((14, j))
    for i in range(15, 20): walls |= {(i, 3), (i, 4)}
    for i in range(3, 6): walls.add((i, 10))
    cs = 30
    rv = P(t, S[0] + 0.5, S[0] + 4.5)
    grid_cells(c, 130, 190, 24, 16, cs, lambda i, j: (150, 170, 210) if (i, j) in walls and i / 24 <= rv else (214, 226, 244) if i / 24 <= rv else None, a1 * 0.95, lines=False)
    if a1 > .5:
        c.circle(130 + 5.5 * cs, 190 + 12.5 * cs, 11, RED); c.text('robot (x, y)', 130 + 5.5 * cs + 16, 190 + 12.5 * cs - 22, 20, RED, 'b', 'l')
        c.arrow(130 + 5.5 * cs + 12, 190 + 12.5 * cs + 4, 130 + 15 * cs, 190 + 12.5 * cs + 4, BLU, 3); c.text('3.5 m', 130 + 10 * cs, 190 + 13.5 * cs + 8, 22, BLU, 'b', 'c')
    # topological
    a2 = a_in(t, S[1], 0.8) * (1 - 0.0 * hy)
    shift = (-330 * hy, 20 * hy)
    if hy > 0.01:
        c.rect(70, 110, 1780, 760, C['bg'], hy * 0.9)
    c.panel(950 + shift[0] * 0.0, 130, 880, 640, '(b) TOPOLOGICAL MAP · places + connections', 0.9 * a2 * (1 - hy), tcol=AMB)
    for k, (u, v) in enumerate(edges):
        ea = a_in(t, S[1] + 4 + k * 0.5, .5)
        pu = nodes[u]; pv = nodes[v]
        ox = -420 * hy; oy = 0
        c.line(pu[0] + ox * 0, pu[1], pv[0], pv[1], (110, 130, 160), 5, ea * a2)
    for k, (n, (x, y)) in enumerate(nodes.items()):
        na = a_in(t, S[1] + 2 + k * 0.5, .5)
        if hy > 0.01:
            mini = [(i, j) for i in range(5) for j in range(4)]
            c.rect(x - 70, y - 38, 140, 76, C['panel2'], hy * .9, 10)
            grid_cells(c, x - 60, y - 28, 6, 4, 10, lambda i, j: FREEC if (i + j * 2) % 5 else OCCC if (i == 3 and j == 1) else UNK, hy, False)
            c.text(n, x + 28, y - 4 + 0, 18, WHT, 'b', 'c', hy)
        c.rect(x - 62, y - 26, 124, 52, (220, 236, 255), na * (1 - hy), 10); c.rect(x - 62, y - 26, 124, 52, C['blue'], na * (1 - hy), 10, th=3)
        c.text(n, x, y, 21, C['dark'], 'b', 'c', na * (1 - hy))
        if hy > 0.5: c.rect(x - 70, y - 38, 140, 76, (255, 176, 40), (hy - 0.5) * 1.6, 10, th=3)
    c.text('edge = \u201ccan travel between\u201d', 1390, 740, 20, DIM, 'r', 'c', a2 * (1 - hy))
    # comparison chips
    ca = a_in(t, S[2], 0.8) * (1 - hy)
    if ca > 0.02:
        for (x, ttl, col, items) in ((110, 'METRIC', CYAN, ['where exactly?', 'high accuracy · fine paths · docking', 'large · sensitive to drift']), (970, 'TOPOLOGICAL', AMB, ['how are places connected?', 'small · fast route-level planning', 'no geometry · places must be recognisable'])):
            c.rect(x, 790, 840, 100, C['dark'], 0.8 * ca, 14); c.text(ttl, x + 20, 815, 22, col, 'b', 'l', ca)
            c.text(items[0], x + 20, 848, 28, WHT, 'x', 'l', ca); c.text(items[1] + '   |   ' + items[2], x + 20, 878, 19, DIM, 'r', 'l', ca)
    if hy > 0.5:
        c.text('HYBRID MAP', 470, 200, 56, AMB, 'x', 'c', (hy - .5) * 2)
        c.para('topological graph of rooms and corridors', 120, 280, 620, 30, WHT, 'r', 1.3, (hy - .5) * 2); c.para('+ a small metric grid inside each node for precise motion', 120, 380, 620, 30, CYAN, 'b', 1.3, (hy - .5) * 2)


@scene('c1_cells', 1, 'Occupancy grid maps', ["An occupancy grid divides the floor into small square cells, typically five centimetres.",
       "Each cell stores one number: the probability that it is occupied. One means certainly an obstacle, zero means certainly free, and point five means unknown.",
       "The grid assumes the world is static, and that every cell is independent of its neighbours, so each cell can be updated on its own.",
       "The link between a reading and the cells is the inverse sensor model. For one lie-dar beam, cells the beam passed through are probably free, so their probability is lowered. The cell where the beam ended is probably occupied, so it is raised. Cells beyond are not observed, so they keep their old value."],
       sfx=[('blip', 1.2), ('blip', 5.0), ('blip', 12.0), ('ping', 19.0), ('blip', 27.0), ('chime', 32.0)])
def c1_cells(c, t, X):
    S = X.S; nx, ny, cs, x0, y0 = 18, 9, 60, 420, 130
    ph3 = P(t, S[3] - 0.4, S[3] + 0.4)
    if ph3 < 0.99:
        a = 1 - ph3
        rv = P(t, S[0], S[0] + 3.5) * nx
        grid_cells(c, x0, y0, nx, ny, cs, lambda i, j: UNK if i < rv else None, a)
        c.arrow(x0, y0 - 24, x0 + cs, y0 - 24, AMB, 3, a, 10); c.arrow(x0 + cs, y0 - 24, x0, y0 - 24, AMB, 3, a, 10)
        c.text('\u2248 5 cm', x0 + cs / 2 + 70, y0 - 28, 24, AMB, 'b', 'c', a_in(t, S[0] + 2, .6) * a)
        s1 = a_in(t, S[1] + 1.5, .6) * a
        for (ci, cj, col, lab, ttl) in ((3, 5, FREEC, '0', 'p = 0  certainly free'), (8, 5, OCCC, '1', 'p = 1  certainly obstacle'), (13, 5, UNK, '0.5', 'p = 0.5  unknown')):
            if s1 > 0.02:
                c.rect(x0 + ci * cs, y0 + cj * cs, cs, cs, col, s1); c.rect(x0 + ci * cs - 3, y0 + cj * cs - 3, cs + 6, cs + 6, AMB, s1, 4, th=3)
                c.text(lab, x0 + ci * cs + cs / 2, y0 + cj * cs + cs / 2, 26, C['dark'] if col != UNK else WHT, 'x', 'c', s1)
                c.text(ttl, x0 + ci * cs + cs / 2, y0 + (cj + 1) * cs + 44, 22, WHT, 'b', 'c', s1)
        for k, (ttl, col) in enumerate((('STATIC WORLD', CYAN), ('INDEPENDENT CELLS', GRN))):
            sa = a_in(t, S[2] + 0.8 + k * 4.0, .7) * a
            c.rect(560 + k * 420, 740, 380, 70, C['panel'], 0.92 * sa, 35); c.rect(560 + k * 420, 740, 380, 70, col, sa, 35, th=3); c.text(ttl, 750 + k * 420, 775, 26, WHT, 'b', 'c', sa)
    if ph3 > 0.01:
        c.rect(0, 90, W, 810, C['bg'], ph3 * (1 - 0.0))
    if t >= S[3] - 0.4:
        a = ph3
        ox, oy = 360, 250; n2x, n2y, cs2 = 20, 8, 60
        def cf(i, j): return UNK
        grid_cells(c, ox, oy, n2x, n2y, cs2, cf, a)
        for j in range(2, 6): c.rect(ox + 15 * cs2, oy + j * cs2, cs2, cs2, (110, 130, 175), a); c.rect(ox + 15 * cs2, oy + j * cs2, cs2, cs2, WHT, a * .5, th=1)
        L0 = (ox + 0.5 * cs2, oy + 4.2 * cs2); H0 = (ox + 15.5 * cs2, oy + 3.5 * cs2)
        prog = P(t, S[3] + 4.0, S[3] + 12.0)
        n = 60
        cells = []
        for k in range(n + 1):
            f = k / n; px = L0[0] + (H0[0] - L0[0]) * f; py = L0[1] + (H0[1] - L0[1]) * f
            ci, cj = int((px - ox) // cs2), int((py - oy) // cs2)
            if (ci, cj) not in cells and ci <= 15: cells.append((ci, cj))
        free = cells[:-1]; hit = cells[-1]
        nfree = int(prog * len(free))
        for k in range(nfree):
            ci, cj = free[k]; c.rect(ox + ci * cs2, oy + cj * cs2, cs2, cs2, FREEC, a * .95)
        end = L0[0] + (H0[0] - L0[0]) * prog, L0[1] + (H0[1] - L0[1]) * prog
        c.line(L0[0], L0[1], end[0], end[1], RED, 4, a)
        if prog > 0.97: c.rect(ox + hit[0] * cs2, oy + hit[1] * cs2, cs2, cs2, OCCC, a)
        c.circle(L0[0], L0[1], 20, ORG, a); c.text('LiDAR', L0[0], L0[1] + 40, 22, WHT, 'b', 'c', a)
        for ci in range(hit[0] + 1, n2x):
            pass
        la = a_in(t, S[3] + 8.5, .7); c.text('beam passes through  →  FREE  (lower p)', ox + 6 * cs2, oy - 20, 28, FREEC, 'b', 'c', la * a)
        ha = a_in(t, S[3] + 12.5, .7); c.arrow(ox + 12.2 * cs2, oy + 7 * cs2 + 30, ox + hit[0] * cs2 + 30, oy + (hit[1] + 1) * cs2 + 4, OCCC, 3, ha * a)
        c.text('beam ends here  →  OCCUPIED  (raise p)', ox + 10.5 * cs2, oy + 7 * cs2 + 56, 28, OCCC, 'b', 'c', ha * a)
        ba = a_in(t, S[3] + 17.5, .7)
        c.text('beyond  →  not observed  (unchanged)', ox + 17.5 * cs2, oy + 2.7 * cs2 - 80 + 36, 24, DIM, 'b', 'c', ba * a)
        c.arrow(ox + 17.5 * cs2, oy + 1.8 * cs2 - 40 + 36, ox + 17.5 * cs2, oy + 3.1 * cs2, DIM, 3, ba * a)
        c.text('Inverse sensor model   p( m_{i} | z_{t}, x_{t} )', 960, 150, 34, CYAN, 's', 'c', a, mth=True)


@scene('c1_scan', 1, 'LiDAR scanning builds the occupancy grid', ["Now watch a robot explore an unknown warehouse.",
       "Its lie-dar fires laser beams in all directions, and measures how far each beam travels.",
       "Cells the beam passes through become free. The cell where it ends becomes occupied. Everything beyond is not observed, so it stays unknown.",
       "Step by step, the real warehouse is transformed into an occupancy grid map of free, occupied and unknown cells."],
       sfx=[('scan', 3, 36), ('motor', 1, 36), ('ping', 7.0), ('ping', 12.0), ('chime', 34.0)])
def c1_scan(c, t, X):
    S = X.S; st = X.st; iso = Iso(900, 170, 32)
    fr = Lr(t, S[1] - 1.0, X.T - 2.0); pose, scan = explore_state(st, fr)
    beams = []
    if scan:
        p, (angs, rr, hit) = scan
        beams = [(p[0], p[1], p[0] + rr[i] * math.cos(angs[i]), p[1] + rr[i] * math.sin(angs[i]), hit[i]) for i in range(0, len(angs), 2)]
    draw_iso_world(c, iso, wd.grid_tex(st['grid'].L), [(pose[0], pose[1], pose[2], ORG)], beams)
    c.panel(60, 120, 330, 230, 'LEGEND', 0.88)
    for k, (col, nm) in enumerate(((FREEC, 'free  (p low)'), (OCCC, 'occupied  (p high)'), (UNK, 'unknown  (p = 0.5)'))):
        c.rect(84, 165 + k * 55, 38, 38, col, 1, 6); c.text(nm, 140, 184 + k * 55, 24, WHT, 'r', 'l')
    a = a_in(t, S[1], 0.8); c.text('LiDAR beams', 1580, 300, 28, CYAN, 'b', 'c', a)
    if a > 0.1 and scan:
        px, py = iso.p(pose[0], pose[1], 0.5); c.arrow(1500, 312, px + 14, py - 6, CYAN, 3, a)
    g = a_in(t, S[3], 1.0)
    if g > 0.01:
        L = st['grid'].L; tx = wd.grid_tex(L, 4, False); c.rect(1396, 126, 440, 292, C['panel'], 0.9 * g, 10)
        c.img[130:130 + tx.shape[0], 1400:1400 + tx.shape[1]] = (c.img[130:130 + tx.shape[0], 1400:1400 + tx.shape[1]] * (1 - g) + tx * g).astype(np.uint8)
        c.text('Occupancy grid map', 1616, 440, 24, CYAN, 'b', 'c', g)


@scene('c1_logodds', 1, 'Bayesian update in log-odds form',
       ["Every new reading should raise or lower a cell's probability using Bayes' rule. But multiplying probabilities again and again is clumsy, and unstable near zero and one.",
        "So grids store the log-odds of each cell: l equals the natural log of p over one minus p.",
        "With log-odds, the Bayes update becomes a simple addition: l t equals l t minus one, plus l inverse, minus l zero.||With log-odds, the Bayes update becomes a simple addition. l(t\u22121) is the old value, l(inv) is the inverse sensor model's log-odds, positive for a hit and negative for a miss, and l(0) is the prior. With prior 0.5, l(0) = 0 and the last term disappears.||With log-odds, the Bayes update becomes a simple addition: l t equals l t minus one, plus l inverse, minus l zero. Here l t minus one is the old value, l inverse is the log-odds of the inverse sensor model, positive for a hit and negative for a miss, and l zero is the prior. With prior point five, l zero is zero, and the last term disappears.",
        "To read the map, convert back: p equals one minus one over one plus e to the l.",
        "Why log-odds? Updates are additions, so they are fast. Values never get stuck at exactly zero or one. An unknown cell is simply zero. And evidence from many readings accumulates fairly."],
       sfx=[('blip', 8.0), ('blip', 14.5), ('blip', 31.0), ('chime', 40.0)])
def c1_logodds(c, t, X):
    S = X.S
    # fix caption/speech split for sentence 3 handled by '||' in lines
    x0, y0, w, h = 130, 190, 640, 470
    c.panel(x0 - 30, y0 - 50, w + 80, h + 120, 'p  ↔  l', 0.85)
    c.rect(x0, y0, w, h / 2, OCCC, 0.10); c.rect(x0, y0 + h / 2, w, h / 2, BLU, 0.12)
    c.line(x0, y0 + h / 2, x0 + w, y0 + h / 2, DIM, 2); c.line(x0 + w / 2, y0, x0 + w / 2, y0 + h, DIM, 1, 0.6)
    c.text('probability p', x0 + w / 2, y0 + h + 36, 22, DIM, 'r', 'c'); c.text('log-odds l', x0 - 6, y0 - 12, 22, DIM, 'r', 'l')
    for v in (0, 0.5, 1): c.text(str(v), x0 + v * w, y0 + h + 12, 18, DIM, 'r', 'c')
    c.text('occupied  l > 0', x0 + 20, y0 + 24, 22, OCCC, 'b', 'l'); c.text('free  l < 0', x0 + 20, y0 + h - 24, 22, C['cyan'], 'b', 'l')
    prog = P(t, S[1], S[1] + 4.0)
    pts = []
    for k in range(121):
        p = 0.006 + 0.988 * k / 120
        if k / 120 > prog: break
        l = math.log(p / (1 - p)); pts.append((x0 + p * w, y0 + h / 2 - l / 5.2 * (h / 2)))
    c.polyline(pts, CYAN, 4)
    if prog > 0.5:
        a = a_in(t, S[1] + 2.2, .6); c.circle(x0 + w / 2, y0 + h / 2, 10, AMB, a); c.text('unknown: p = 0.5  →  l = 0', x0 + w / 2 + 20, y0 + h / 2 - 28, 22, AMB, 'b', 'l', a)
    # right side
    cx = 1360
    a0 = (1 - P(t, S[1] - 0.3, S[1] + 0.3)) * a_in(t, S[0] + 3, 0.8)
    c.text('0.8 × 0.8 × 0.3 × …', cx, 300, 46, WHT, 's', 'c', a0); c.text('clumsy · unstable near 0 and 1', cx, 370, 28, RED, 'b', 'c', a0)
    a1 = a_in(t, S[1] + 3.0, .8); eqfrac(c, 'l  =  ln (', 'p', '1 − p', ' )', cx, 205, 44, WHT, a1)
    a2 = a_in(t, S[2] + 0.5, .8)
    c.eq('l_{t}  =  l_{t−1}  +  l_{inv}  −  l_{0}', cx, 345, 46, WHT, 'c', a2)
    a2b = a_in(t, S[2] + 6.0, .7)
    for (xx, tx, col) in ((cx - 190, 'old value', DIM), (cx + 18, 'inverse sensor model:  + hit,  − miss', CYAN), (cx + 255, 'prior', DIM)):
        pass
    c.text('old value', cx - 118, 400, 20, DIM, 'b', 'c', a2b); c.text('sensor model  (+ hit / − miss)', cx + 70, 440, 20, CYAN, 'b', 'c', a2b); c.text('prior (0 if p = 0.5)', cx + 250, 400, 20, DIM, 'b', 'c', a2b)
    a3 = a_in(t, S[3] + 0.5, .8); eqfrac(c, 'p  =  1  −', '1', '1 + e^{l}', '', cx, 530, 44, WHT, a3)
    items = ['Updates are additions, so they are fast', 'Values never get stuck at exactly 0 or 1', 'An unknown cell is simply 0', 'Evidence from many readings accumulates fairly']
    for k, it in enumerate(items):
        a = a_in(t, S[4] + 3.5 + k * 3.0, .6)
        if a > .02:
            c.circle(cx - 330, 640 + k * 52, 12, GRN, a); c.text(it, cx - 305, 640 + k * 52, 26, WHT, 'r', 'l', a)
    if P(t, S[4], S[4] + 1) > 0: c.text('WHY LOG-ODDS?', cx - 330, 590, 24, GRN, 'b', 'l', a_in(t, S[4], .6))


@scene('c1_slam', 1, 'The SLAM problem', ["Now the big question. What if the robot does not know where it is either?",
       "Simultaneous Localization and Mapping, or SLAM, is the chicken and egg problem of a robot in an unknown place. To build a map it needs its pose, and to know its pose it needs a map.",
       "SLAM estimates both together from the controls u and the measurements z.||SLAM estimates both together from the controls u and the measurements z: the probability of the trajectory x one to t, and the map m, given the measurements z one to t and the controls u one to t.",
       "Full SLAM estimates the whole trajectory together with the map. Online SLAM estimates only the current pose and the map."],
       sfx=[('blip', 7.0), ('blip', 10.0), ('chime', 22.0)])
def c1_slam(c, t, X):
    S = X.S
    a = a_in(t, S[1] + 0.5, .8)
    ang = t * 1.2
    for (cx, cy, nm, col) in ((560, 400, 'POSE  x', CYAN), (1360, 400, 'MAP  m', AMB)):
        c.circle(cx, cy, 120, C['panel'], .95 * a); c.circle(cx, cy, 120, col, a, 4); c.text(nm, cx, cy, 40, WHT, 'x', 'c', a)
    for dy, d, txt in ((-70, 1, 'to build the map, it needs its pose'), (70, -1, 'to know its pose, it needs a map')):
        y = 400 + dy
        c.arrow(690, y, 1230, y, WHT, 4, a) if d == 1 else c.arrow(1230, y, 690, y, WHT, 4, a)
        c.text(txt, 960, y + (-26 if d == 1 else 28), 22, DIM, 'b', 'c', a)
        if a > .5: flow_dots(c, [(690, y), (1230, y)] if d == 1 else [(1230, y), (690, y)], t, WHT, 3, 0.4, 5)
    c.text('CHICKEN  &  EGG', 960, 220, 42, MAG, 'x', 'c', a)
    b = a_in(t, S[2] + 0.5, .8)
    c.rect(0, 540, W, 360, C['bg'], b * 0.0)
    if b > 0.01:
        c.rect(380, 590, 1160, 120, C['panel'], .95 * b, 20); c.rect(380, 590, 1160, 120, VIO, b, 20, th=3)
        c.eq('p ( x_{1:t} ,  m  |  z_{1:t} ,  u_{1:t} )', 960, 650, 56, WHT, 'c', b)
        c.text('trajectory + map   given   measurements + controls', 960, 735, 24, DIM, 'r', 'c', b)
    d = a_in(t, S[3] + 0.3, .8)
    if d > 0.01:
        c.rect(0, 120, W, 780, C['bg'], d * 0.97)
        ph = P(t, S[3] + 0.3, S[3] + 0.9)
        for (x0, nm, col, full) in ((180, 'FULL SLAM', CYAN, True), (1000, 'ONLINE SLAM', AMB, False)):
            c.panel(x0, 200, 740, 520, nm, d); k = Lr(t, S[3] + 1.0, S[3] + 8.0)
            c.rect(x0 + 40, 270, 660, 400, (26, 40, 70), d * .9, 12)
            xs = [x0 + 90 + i * 55 for i in range(11)]; ys = [560 - 120 * math.sin(i / 3.0) for i in range(11)]
            nshow = int(k * 10) + 1
            for i in range(nshow):
                if full:
                    c.circle(xs[i], ys[i], 11, col, d)
                    if i: c.line(xs[i - 1], ys[i - 1], xs[i], ys[i], col, 3, d)
                elif i == nshow - 1: c.circle(xs[i], ys[i], 14, col, d)
            for (mx, my) in ((x0 + 200, 350), (x0 + 400, 330), (x0 + 580, 420)): c.rect(mx - 12, my - 12, 24, 24, GRN, d, 4)
            c.text('x_{1:t}  +  m' if full else 'x_{t}  +  m', x0 + 370, 690, 30, WHT, 's', 'c', d, mth=True)
            c.text('whole trajectory + map' if full else 'current pose + map', x0 + 370, 235 + 30, 22, DIM, 'r', 'c', d)


@scene('c1_loop', 1, 'Loop closure corrects accumulated drift', ["Here the robot drives around a rack block using only odometry. Small errors accumulate, so the estimated path in red drifts away from the true path in green, and the map smears into double walls.",
       "Then the robot recognises a place it has visited before. This is loop closure.",
       "The error is corrected all along the loop, the trajectory snaps back, and the double walls merge into one clean map."],
       sfx=[('motor', 1, 20), ('alarm', 21.5), ('scan', 1, 20), ('chime', 29.0)])
def c1_loop(c, t, X):
    S = X.S; E = X.E; st = X.st
    if 'sl' not in st:
        tr, est, scans = wd.slam_run(); N = len(tr); eN = est[-1] - tr[-1]
        idx = np.concatenate([np.full(len(s), i) for i, s in enumerate(scans)]); loc = np.concatenate(scans)
        st['sl'] = (tr, est, scans, N, eN, idx, loc, wd.gt_tex())
    tr, est, scans, N, eN, idx, loc, gtx = st['sl']
    ox, oy, sc = 110, 150, 36
    c.panel(ox - 20, oy - 30, 24 * sc + 40, 16 * sc + 60, None, .85)
    topdown(c, (gtx * 0.35).astype(np.uint8), ox, oy)
    k = int(Lr(t, S[0] + 0.5, E[0] - 1.0) * (N - 1))
    al = P(t, S[2] + 0.8, S[2] + 4.5)
    corr = est - al * (np.arange(N) / (N - 1))[:, None] * eN[None, :]
    m = idx <= k
    pose = corr[idx[m]]; ca, sa = np.cos(pose[:, 2]), np.sin(pose[:, 2])
    w = np.stack([pose[:, 0] + loc[m, 0] * ca - loc[m, 1] * sa, pose[:, 1] + loc[m, 0] * sa + loc[m, 1] * ca], 1)
    plot_pts(c.img, w, ox, oy, sc, CYAN if al < 0.98 else (190, 245, 255), 1)
    pe = lambda arr: [(ox + p[0] * sc, oy + p[1] * sc) for p in arr[:k + 1]]
    c.polyline(pe(tr), GRN, 3); c.polyline(pe(corr), RED, 3)
    c.circle(ox + tr[k, 0] * sc, oy + tr[k, 1] * sc, 9, GRN)
    ex, ey = ox + corr[k, 0] * sc, oy + corr[k, 1] * sc; robot_td(c, ex, ey, corr[k, 2], 0.45, ORG, True, t * 6)
    c.text('start', ox + tr[0, 0] * sc, oy + tr[0, 1] * sc - 26, 20, WHT, 'b', 'c')
    # legend
    c.panel(1090, 130, 740, 250, 'LEGEND', .9)
    for i, (col, tx) in enumerate(((GRN, 'true path'), (RED, 'estimated path (odometry drift)'), (CYAN, 'scan points placed using the estimate'))):
        c.rect(1120, 170 + i * 48, 50, 8, col, 1, 4); c.text(tx, 1190, 174 + i * 48, 24, WHT, 'r', 'l')
    dr = a_in(t, S[0] + 8, .8) * (1 - al)
    if dr > .02:
        c.text('drift grows → double walls', 1460, 330, 26, RED, 'b', 'c', dr)
    b = a_in(t, S[1] + 0.3, .6)
    if b > .02:
        pulse = 1 + 0.25 * math.sin(t * 8)
        c.circle(ox + tr[0, 0] * sc, oy + tr[0, 1] * sc, 40 * pulse, AMB, b, 4); c.circle(ex, ey, 40 * pulse, AMB, b, 4)
        c.dash(ox + tr[0, 0] * sc, oy + tr[0, 1] * sc, ex, ey, AMB, 3, b)
        c.text('place recognised!', 1460, 330, 34, AMB, 'x', 'c', b * (1 - al))
    if al > .3:
        c.text('LOOP CLOSURE  →  drift removed along the whole loop', 1460, 330, 28, GRN, 'x', 'c', P(t, S[2] + 3, S[2] + 4))
    c.text('Pose graph: estimate = odometry − (i/N) × loop error', 1460, 440, 22, DIM, 'r', 'c', a_in(t, S[2] + 1, .8))


@scene('c1_ekf', 1, 'EKF-SLAM', ["EKF-SLAM puts the robot pose and every landmark position into one big state vector, with one covariance matrix.",
       "It runs the extended Kalman filter: predict with the motion model, then correct with each landmark observation.",
       "Because the covariance matrix grows as n squared with the number of landmarks n, large maps become expensive."],
       sfx=[('blip', 3.0), ('blip', 5.0), ('blip', 7.0), ('ping', 14.0), ('ping', 17.0), ('alarm', 24.0)])
def c1_ekf(c, t, X):
    S = X.S; lm = [(300, 330), (560, 250), (820, 360), (440, 560), (700, 600), (200, 560), (880, 560), (600, 420)]
    c.panel(90, 130, 880, 700, 'MAP · robot + landmarks with uncertainty', .85)
    nl = 1 + int(Lr(t, S[0] + 1.0, S[0] + 12.0) * 7) if t < S[2] else 8
    rx = 160 + 700 * Lr(t, S[0], X.T - 2) * 0.9; ry = 450 + 60 * math.sin(t * .9)
    ph = (t - S[1]) % 4.0 / 4.0 if t > S[1] else 0
    for i in range(nl):
        mx, my = lm[i]; a_ = a_in(t, S[0] + 1.0 + i * 1.5, .5) if t < S[2] else 1
        r = 26 + 18 * (math.sin(ph * math.pi) if t > S[1] and t < S[2] else 0.4)
        c.rect(mx - 11, my - 11, 22, 22, GRN, a_); c.circle(mx, my, r, GRN, a_ * 0.6, 2)
        if t > S[1] and t < S[2] and ph > .5 and math.hypot(mx - rx, my - ry) < 420: c.dash(rx, ry, mx, my, AMB, 2, 0.8)
    c.circle(rx, ry, 30 + (20 * math.sin(ph * math.pi) if S[1] < t < S[2] else 12), CYAN, .5, 3); robot_td(c, rx, ry, 0.0, .5, ORG, True, t * 6)
    if S[1] < t < S[2]:
        c.text('PREDICT  (uncertainty grows)' if ph < .5 else 'CORRECT  (uncertainty shrinks)', 530, 800, 26, AMB if ph < .5 else GRN, 'b', 'c')
    n = nl; dim = 3 + 2 * n; cs = min(30, 480 // dim)
    c.panel(1010, 130, 820, 700, 'STATE VECTOR  +  COVARIANCE MATRIX', .85, tcol=VIO)
    labs = ['x', 'y', 'θ'] + sum([[f'm{i+1}x', f'm{i+1}y'] for i in range(n)], [])
    bw = min(48, 740 // dim)
    for i in range(dim): c.rect(1050 + i * bw, 190, bw - 3, 44, CYAN if i < 3 else GRN, .9, 6); c.text(labs[i] if bw > 30 else '', 1050 + i * bw + bw / 2, 212, 16, C['dark'], 'b', 'c')
    rs = np.random.RandomState(2)
    mx0, my0 = 1050, 270
    for i in range(dim):
        for j in range(dim):
            v = 1.0 if i == j else 0.45 * math.exp(-abs(i - j) / 6.0) * (0.6 + 0.4 * ((i * 7 + j * 3) % 5) / 4)
            c.rect(mx0 + j * cs, my0 + i * cs, cs - 1, cs - 1, mix((24, 38, 70), VIO, min(v, 1)), .95)
    c.text(f'{dim} × {dim} = {dim*dim} numbers', 1420, 800, 26, WHT, 'b', 'c', a_in(t, S[2] + 1, .6))
    c.text('grows as  n²', 1420, 760, 32, RED, 'x', 'c', a_in(t, S[2] + 2.5, .6))


@scene('c1_graph', 1, 'GraphSLAM and the comparison', ["GraphSLAM treats SLAM as a graph. Poses and landmarks are nodes, and every odometry step or observation adds an edge, like a spring, between them.",
       "An optimiser then finds the node positions that stretch all the springs the least.",
       "Compare the two. EKF-SLAM is a recursive online filter, its cost grows as n squared, and wrong data association is permanent. GraphSLAM solves the whole graph by batch least squares, is sparse and scales to large maps, and is used in modern lie-dar and visual SLAM, such as slam toolbox and Cartographer."],
       sfx=[('blip', 4.0), ('blip', 7.0), ('chime', 13.5)])
def c1_graph(c, t, X):
    S = X.S
    true_ = {'x0': (350, 600), 'x1': (600, 560), 'x2': (900, 620), 'x3': (1200, 560), 'x4': (1500, 640), 'm1': (480, 300), 'm2': (1000, 280), 'm3': (1400, 330)}
    rs = np.random.RandomState(7); pert = {k: (v[0] + rs.randn() * 45 * (1 if k != 'x0' else 0), v[1] + rs.randn() * 45 * (1 if k != 'x0' else 0)) for k, v in true_.items()}
    k = P(t, S[1] + 0.8, S[1] + 6.0); damp = 1 - k + 0.06 * math.sin(k * 14) * (1 - k)
    pos = {n: (lerp(true_[n][0], pert[n][0], damp), lerp(true_[n][1], pert[n][1], damp)) for n in true_}
    g = 1 - P(t, S[2] - 0.3, S[2] + 0.5)
    odo = [('x0', 'x1', 'u1'), ('x1', 'x2', 'u2'), ('x2', 'x3', 'u3'), ('x3', 'x4', 'u4')]; obs = [('x0', 'm1'), ('x1', 'm1'), ('x2', 'm2'), ('x3', 'm2'), ('x3', 'm3'), ('x4', 'm3')]
    if g > 0.01:
        c.panel(90, 130, 1740, 740, 'GRAPHSLAM  ·  poses and landmarks are nodes, constraints are springs', .85 * g)
        ea = a_in(t, S[0] + 5, .8)
        def spring(p, q, col, a):
            d = math.hypot(q[0] - p[0], q[1] - p[1]); ux, uy = (q[0] - p[0]) / d, (q[1] - p[1]) / d; nx_, ny_ = -uy, ux; n = 8; pts = [p]
            for i in range(1, n * 2): f = i / (n * 2); pts.append((p[0] + (q[0] - p[0]) * f + nx_ * 9 * (1 if i % 2 else -1), p[1] + (q[1] - p[1]) * f + ny_ * 9 * (1 if i % 2 else -1)))
            pts.append(q); c.polyline(pts, col, 2, a)
        stretch = clamp(damp * 3)
        for (u, v, nm) in odo: spring(pos[u], pos[v], mix(GRN, RED, stretch), ea * g); c.text(nm, (pos[u][0] + pos[v][0]) / 2, (pos[u][1] + pos[v][1]) / 2 + 30, 22, DIM, 'b', 'c', ea * g)
        for (u, v) in obs: spring(pos[u], pos[v], mix(AMB, RED, stretch), ea * g * 0.8)
        for n, (x, y) in pos.items():
            na = a_in(t, S[0] + 2.0, .8) * g
            if n.startswith('x'): c.circle(x, y, 22, (210, 230, 255), na); c.circle(x, y, 22, BLU, na, 3); c.text(n, x, y, 20, C['dark'], 'b', 'c', na)
            else: c.rect(x - 22, y - 22, 44, 44, (255, 210, 130), na, 6); c.rect(x - 22, y - 22, 44, 44, AMB, na, 6, th=3); c.text(n, x, y, 20, C['dark'], 'b', 'c', na)
        c.text('○ robot poses     □ landmarks     zig-zag = constraint (odometry u / observation z)', 960, 840, 22, DIM, 'r', 'c', g)
        if t > S[1]: c.text('optimising…  springs relax' if k < 0.98 else 'optimised: minimum total stretch', 960, 190, 30, WHT if k < .98 else GRN, 'b', 'c', a_in(t, S[1], .6) * g)
    h = P(t, S[2] - 0.2, S[2] + 0.8)
    if h > 0.01:
        rows = [('Representation', 'One Gaussian: mean vector + covariance matrix', 'Graph of poses/landmarks with constraint edges'),
                ('Solution', 'Recursive filter, one step at a time (online)', 'Batch least-squares of the whole graph (full SLAM)'),
                ('Cost', 'Grows as n² with the number of landmarks', 'Sparse; scales to large maps'),
                ('Weakness', 'Linearisation errors; wrong data association is permanent', 'Needs an optimiser; heavier per update'),
                ('Used in', 'Small, feature-based maps; teaching', 'Modern LiDAR/visual SLAM (slam_toolbox, Cartographer)')]
        al = [a_in(t, S[2] + 1.0 + i * 4.5, .7) * h for i in range(5)]
        table(c, 150, 170, [260, 700, 700], 100, ['Aspect', 'EKF-SLAM', 'GraphSLAM'], rows, al, sz=24)


@scene('c1_feat_lidar', 1, 'Feature extraction: LiDAR', ["Feature-based maps store a few distinctive features instead of every cell.",
       "From two-D lie-dar, common features are line segments, which are walls found with split-and-merge or RANSAC line fitting, corners where two lines meet, and cylindrical objects such as pillars."],
       sfx=[('scan', 1, 8), ('blip', 9), ('blip', 12), ('blip', 15), ('chime', 18)])
def c1_feat_lidar(c, t, X):
    S = X.S; st = X.st
    if 'pts' not in st:
        rs = np.random.RandomState(3); w1 = np.stack([np.linspace(-4.2, 1.0, 55), -2.0 + rs.randn(55) * 0.05], 1); w2 = np.stack([1.0 + rs.randn(45) * 0.05, np.linspace(-2.0, 3.0, 45)], 1)
        ang = np.linspace(-0.3, math.pi * 1.1, 22); pil = np.stack([-2.2 + 0.4 * np.cos(ang), 1.4 + 0.4 * np.sin(ang)], 1) + rs.randn(22, 2) * 0.02
        wall = np.vstack([w1, w2]); st['pts'] = (wall, pil)
        # split & merge corner index
        a, b = wall[0], wall[-1]; d = np.abs((b[0] - a[0]) * (a[1] - wall[:, 1]) - (a[0] - wall[:, 0]) * (b[1] - a[1])) / np.hypot(*(b - a)); st['corner'] = int(d.argmax())
    wall, pil = st['pts']; ci = st['corner']
    sc, ox, oy = 95, 760, 520
    P_ = lambda p: (ox + p[0] * sc, oy + p[1] * sc)
    c.panel(90, 120, 1100, 740, 'LiDAR scan (2-D points) in the robot frame', .85)
    c.circle(*P_((0, 0)), 16, ORG); c.circle(*P_((0, 0)), 7, CYAN)
    k = P(t, S[0] + 0.5, S[0] + 5.0)
    allp = np.vstack([wall, pil])
    for i, p in enumerate(allp):
        if i / len(allp) <= k:
            x, y = P_(p); c.circle(x, y, 4.5, WHT)
    a1 = a_in(t, S[1] + 2.0, .7)
    if a1 > .02:
        c.line(*P_(wall[0]), *P_(wall[-1]), RED, 3, a1 * (1 - a_in(t, S[1] + 5, .6)))
        c.text('1) one chord through the end points', 940, 200, 24, RED, 'b', 'l', a1 * (1 - a_in(t, S[1] + 5, .6)))
        a2 = a_in(t, S[1] + 5.0, .6)
        c.circle(*P_(wall[ci]), 20, AMB, a2, 4); c.text('2) farthest point → split here', 940, 200, 24, AMB, 'b', 'l', a2 * (1 - a_in(t, S[1] + 7.0, .6)))
        a3 = a_in(t, S[1] + 7.0, .6)
        c.line(*P_(wall[0]), *P_(wall[ci]), GRN, 5, a3); c.line(*P_(wall[ci]), *P_(wall[-1]), GRN, 5, a3)
        c.text('3) fit each part  →  two line segments (walls)', 940, 200, 24, GRN, 'b', 'l', a3)
    a4 = a_in(t, S[1] + 8.5, .6)
    c.rect(*[v - 14 for v in P_(wall[ci])], 28, 28, MAG, a4, 4); c.text('corner', P_(wall[ci])[0] + 30, P_(wall[ci])[1] - 30, 24, MAG, 'b', 'l', a4)
    a5 = a_in(t, S[1] + 10.5, .6); px, py = P_((-2.2, 1.4)); c.circle(px, py, 0.4 * sc + 8, CYAN, a5, 4); c.text('pillar (cylinder)', px - 20, py - 60, 24, CYAN, 'b', 'c', a5)
    # right info
    c.panel(1230, 120, 600, 740, 'FEATURES', .85)
    for i, (nm, col) in enumerate((('Line segments  (walls)', GRN), ('Corners  (two lines meet)', MAG), ('Cylinders  (pillars)', CYAN))):
        a = a_in(t, S[1] + 3.0 + i * 4.0, .6); c.rect(1260, 190 + i * 70, 24, 24, col, a, 5); c.text(nm, 1300, 202 + i * 70, 28, WHT, 'r', 'l', a)
    ar = a_in(t, S[1] + 4.0, .8)
    c.text('Line fitting methods', 1530, 480, 26, AMB, 'b', 'c', ar)
    c.text('split-and-merge  ·  RANSAC', 1530, 525, 28, WHT, 'b', 'c', ar)
    rs = np.random.RandomState(int(t * 3)); 
    if ar > .2:
        c.text('RANSAC: random pairs → best line (most inliers)', 1530, 580, 20, DIM, 'r', 'c', ar)
        for j in range(3):
            i0, i1 = rs.randint(0, 55), rs.randint(55, 100); p, q = P_(allp[i0]), P_(allp[i1]); c.line(p[0], p[1], q[0], q[1], (80, 100, 150), 1, .6 * ar)


@scene('c1_feat_cam', 1, 'Feature extraction: cameras and environments', ["From cameras, keypoints such as ORB or SIFT corners are matched between frames, and artificial markers such as AprilTags give exact, easily recognised landmarks.",
       "Structured environments, like factories and warehouses, have straight walls and racks, so line features work well. Unstructured environments, like outdoors and farms, have irregular shapes, so grid maps, point clouds or visual keypoints are preferred.",
       "A good feature is distinctive, repeatable from different viewpoints, and cheap to detect."],
       sfx=[('blip', 3), ('blip', 5), ('blip', 7), ('chime', 30)])
def c1_feat_cam(c, t, X):
    S = X.S; E = X.E
    a = (1 - P(t, S[1] - 0.2, S[1] + 0.5))
    if a > 0.01:
        shapes = [(60, 120, 120, 150, (70, 100, 170)), (240, 90, 140, 180, (90, 120, 190)), (60, 290, 210, 70, (70, 100, 170))]
        kps = [(60, 120), (180, 120), (60, 270), (180, 270), (240, 90), (380, 90), (240, 270), (380, 270), (60, 290), (270, 290), (60, 360), (270, 360)]
        for f, (x0, ang, shift) in enumerate(((140, 0, (0, 0)), (1000, 0.06, (28, -10)))):
            c.panel(x0 - 20, 140, 700, 520, f'camera frame {f+1}', .9 * a, tcol=CYAN)
            ca_, sa_ = math.cos(ang), math.sin(ang); cx_, cy_ = x0 + 300, 400
            def T_(px, py): return (cx_ + ((px - 200) * ca_ - (py - 200) * sa_) + shift[0] * (f), cy_ + ((px - 200) * sa_ + (py - 200) * ca_) + shift[1] * f)
            for (sx, sy, sw, sh, col) in shapes:
                pts = [T_(sx, sy), T_(sx + sw, sy), T_(sx + sw, sy + sh), T_(sx, sy + sh)]; c.poly(pts, col, .9 * a)
            # apriltag
            tg = [T_(300 + i * 12, 190 + j * 12) for i in range(0, 1) for j in range(0, 1)][0]
            rs = np.random.RandomState(9)
            for i in range(6):
                for j in range(6):
                    col = (255, 255, 255) if rs.rand() > .5 or i in (0, 5) or j in (0, 5) and False else (15, 15, 15)
                    if i in (0, 5) or j in (0, 5): col = (15, 15, 15)
                    pts = [T_(330 + i * 12, 180 + j * 12), T_(342 + i * 12, 180 + j * 12), T_(342 + i * 12, 192 + j * 12), T_(330 + i * 12, 192 + j * 12)]; c.poly(pts, col, a)
            ka = a_in(t, S[0] + 3.0, .8)
            for q in kps: c.circle(*T_(*q), 8, GRN, ka * a, 2)
        mt = a_in(t, S[0] + 6.0, 1.0)
        for q in kps:
            p1 = (140 + 300 + (q[0] - 200), 400 + (q[1] - 200)); ca_, sa_ = math.cos(0.06), math.sin(0.06)
            p2 = (1000 + 300 + ((q[0] - 200) * ca_ - (q[1] - 200) * sa_) + 28, 400 + ((q[0] - 200) * sa_ + (q[1] - 200) * ca_) - 10)
            if mt > .02: c.line(p1[0], p1[1], p2[0], p2[1], AMB, 1, .65 * mt * a)
        c.text('ORB / SIFT keypoints matched between frames', 960, 710, 28, GRN, 'b', 'c', a_in(t, S[0] + 4.0, .8) * a)
        c.text('AprilTag marker → exact, easily recognised landmark', 960, 760, 26, AMB, 'b', 'c', a_in(t, S[0] + 9.0, .8) * a)
    b = P(t, S[1], S[1] + 0.8) * (1 - P(t, S[2] - 0.2, S[2] + 0.5))
    if b > .01:
        c.panel(110, 150, 830, 640, 'STRUCTURED · factory / warehouse', b, tcol=CYAN); c.panel(980, 150, 830, 640, 'UNSTRUCTURED · outdoors / farm', b, tcol=AMB)
        for i in range(4): c.rect(180 + i * 190, 260, 110, 360, (70, 100, 170), .9 * b, 6)
        lf = a_in(t, S[1] + 2, .8)
        for i in range(4): c.line(180 + i * 190, 260, 180 + i * 190, 620, GRN, 3, lf * b); c.line(290 + i * 190, 260, 290 + i * 190, 620, GRN, 3, lf * b)
        c.text('straight walls & racks → line features', 525, 700, 26, GRN, 'b', 'c', lf * b)
        rs = np.random.RandomState(5)
        for i in range(9):
            x, y = 1060 + rs.rand() * 660, 240 + rs.rand() * 400; c.circle(x, y, 20 + rs.rand() * 50, (60, 110, 80), .6 * b)
        ka = a_in(t, S[1] + 5.5, .8)
        for i in range(70): c.circle(1060 + rs.rand() * 660, 240 + rs.rand() * 400, 3.5, AMB, ka * b)
        c.text('irregular shapes → grid maps · point clouds · keypoints', 1395, 700, 26, AMB, 'b', 'c', ka * b)
    d = P(t, S[2], S[2] + 0.8)
    if d > .01:
        c.rect(0, 100, W, 800, C['bg'], d * 0.0)
        for i, (nm, col) in enumerate((('DISTINCTIVE', CYAN), ('REPEATABLE from different viewpoints', GRN), ('CHEAP to detect', AMB))):
            aa = a_in(t, S[2] + 1.0 + i * 2.4, .7); c.rect(460, 270 + i * 150, 1000, 110, C['panel'], .95 * aa, 20); c.rect(460, 270 + i * 150, 1000, 110, col, aa, 20, th=3)
            c.circle(530, 325 + i * 150, 24, col, aa); c.polyline([(518, 325 + i * 150), (528, 337 + i * 150), (545, 312 + i * 150)], C['dark'], 5, aa); c.text(nm, 590, 325 + i * 150, 36, WHT, 'x', 'l', aa)
        c.text('WHAT MAKES A GOOD FEATURE?', 960, 210, 40, WHT, 'x', 'c', d)


@scene('c1_rev', 1, 'Chapter 1 · revision summary', ["Chapter one revision. Metric maps answer where exactly. Topological maps answer how are places connected. Hybrid maps combine both.",
       "An occupancy grid keeps one probability per cell, updated by adding log-odds, where zero means unknown.",
       "SLAM estimates the map and the poses together, and loop closure removes drift. EKF-SLAM is a recursive filter; GraphSLAM optimises a graph.",
       "Features such as lines, corners, keypoints and tags give compact maps."], sfx=[('chime', 1.0), ('blip', 9), ('blip', 14), ('blip', 24)])
def c1_rev(c, t, X):
    S = X.S
    items = ['Metric: where exactly?  ·  Topological: how are places connected?  ·  Hybrid: both', 'Occupancy grid: one probability per cell;  l_{t} = l_{t−1} + l_{inv} − l_{0};  0 means unknown',
             'SLAM: estimate map + poses together;  loop closure removes drift;  EKF-SLAM vs GraphSLAM', 'Features: lines, corners, keypoints, tags → compact maps']
    for i, it in enumerate(items):
        a = a_in(t, S[i] + 0.4 if i < 4 else 0, .8); y = 220 + i * 150
        c.rect(180, y, 1560, 120, C['panel'], .95 * a, 20); c.rect(180, y, 1560, 120, CYAN, a, 20, th=3)
        c.text(str(i + 1), 250, y + 60, 54, CYAN, 'x', 'c', a); c.eq(it, 330, y + 60, 28, WHT, 'l', a, 'r')
    c.text('REVISION · CHAPTER 1', 960, 160, 38, CYAN, 'x', 'c', a_in(t, 0.3, .6))
