from common import *
import world as wd
from scenes1 import eqfrac, grid_cells, UNK, FREEC, OCCC

CYAN, AMB, GRN, RED, MAG, WHT, DIM, ORG, BLU, VIO = (C[k] for k in ('cyan', 'amber', 'green', 'red', 'mag', 'white', 'dim', 'orange', 'blue', 'violet'))


def kf(t, keys):
    if t <= keys[0][0]: return keys[0][1]
    for (t0, p0), (t1, p1) in zip(keys[:-1], keys[1:]):
        if t <= t1:
            f = (t - t0) / max(t1 - t0, 1e-6); return (p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f)
    return keys[-1][1]


def poly_at(pts, u):
    d = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts[:-1], pts[1:])]; s = clamp(u) * sum(d); acc = 0
    for i, di in enumerate(d):
        if acc + di >= s - 1e-9:
            f = (s - acc) / max(di, 1e-6); return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f, math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0]))
    return (*pts[-1], 0.0)


@scene('ch3_title', 3, '', ["Chapter three. Autonomous navigation and mission execution."], sfx=[('ping', 1.0)])
def ch3_title(c, t, X): title_card(c, t, X, '03', 'AUTONOMOUS NAVIGATION', 'AND MISSION EXECUTION', GRN)


def blk(c, x, y, w, h, s, col, a=1.0, sz=24, fill=None):
    c.rect(x, y, w, h, fill or C['panel'], .95 * a, 12); c.rect(x, y, w, h, col, a, 12, th=3); c.text(s, x + w / 2, y + h / 2, sz, WHT, 'b', 'c', a)


@scene('c3_arch', 3, 'Navigation architectures', ["A navigation architecture decides how sensing, planning and acting are connected. There are three classic designs.",
       "Reactive: sense, then act. Sensor readings map directly to motor commands through simple rules, with no map and no plan. It is very fast and robust to surprises, but it cannot plan ahead, can get trapped in dead ends, and gives no guarantee of reaching the goal. Think of a bumper and infrared cleaning robot.",
       "Deliberative: sense, model, plan, act. The robot builds a world model, plans a complete route on it, then executes the plan. Motion is efficient and goal-directed, but planning takes time, so it reacts slowly to sudden changes, and it fails if the model is wrong. The classic example is the Shakey robot.",
       "Hybrid, with three layers. A slow deliberative layer builds the map and the global plan. A fast reactive layer avoids obstacles moment to moment. A middle executive, or sequencer, layer breaks the plan into steps, starts and stops behaviours, and handles failures.",
       "Industrial AMRs in warehouses use the hybrid design, because they need an efficient route through long aisles, and an instant reaction to people, forklifts and dropped cartons. Nav2, with a global planner and a local controller, is a typical example."],
       sfx=[('motor', 6, 70), ('blip', 5), ('blip', 24), ('blip', 44), ('chime', 70)])
def c3_arch(c, t, X):
    S = X.S; E = X.E
    ph = 0 if t < S[1] - 0.2 else 1 if t < S[2] - 0.2 else 2 if t < S[3] - 0.2 else 3
    c.panel(70, 130, 1000, 560, None, .85); c.panel(1100, 130, 760, 560, 'ARENA', .85)
    names = ['', 'REACTIVE   sense → act', 'DELIBERATIVE   sense → model → plan → act', 'HYBRID   three layers']; cols = [WHT, GRN, BLU, AMB]
    c.text(names[ph] if ph else 'THREE CLASSIC DESIGNS', 570, 170, 28, cols[ph] if ph else WHT, 'x', 'c')
    if ph == 0:
        for i, (n, col) in enumerate((('Reactive', GRN), ('Deliberative', BLU), ('Hybrid', AMB))): blk(c, 130 + i * 300, 300, 270, 130, n, col, a_in(t, S[0] + 3.0 + i * 1.8, .6), 30)
    if ph == 1:
        a = a_in(t, S[1] + 0.5, .6); blk(c, 150, 320, 220, 110, 'SENSE', CYAN, a); blk(c, 740, 320, 220, 110, 'ACT', GRN, a); c.arrow(375, 375, 735, 375, WHT, 5, a)
        c.text('direct rule:  obstacle near → turn', 555, 340, 24, AMB, 'b', 'c', a); flow_dots(c, [(375, 375), (735, 375)], t, WHT, 4, .8, 7)
        for i, s in enumerate(('very fast · robust to surprises', 'no map, no plan · can get trapped in dead ends', 'no guarantee of reaching the goal')): c.text(('✓ ' if i == 0 else '✗ ') + s, 150, 500 + i * 48, 26, GRN if i == 0 else RED, 'b', 'l', a_in(t, S[1] + 8 + i * 5, .6))
        c.text('e.g. bumper + IR cleaning robot', 570, 660, 22, DIM, 'r', 'c', a_in(t, S[1] + 19, .6))
    if ph == 2:
        a = a_in(t, S[2] + 0.5, .6)
        for i, n in enumerate(('SENSE', 'MODEL (map)', 'PLAN', 'ACT')):
            blk(c, 100 + i * 245, 320, 200, 110, n, (CYAN, BLU, VIO, GRN)[i], a_in(t, S[2] + 0.5 + i * 1.0, .5), 22)
            if i < 3: c.arrow(300 + i * 245, 375, 340 + i * 245, 375, WHT, 4, a_in(t, S[2] + 1.0 + i, .5))
        for i, s in enumerate(('efficient, goal-directed motion', 'planning takes time → slow reaction to change', 'fails if the model is wrong')): c.text(('✓ ' if i == 0 else '✗ ') + s, 120, 500 + i * 48, 26, GRN if i == 0 else RED, 'b', 'l', a_in(t, S[2] + 9 + i * 5, .6))
        c.text('classic example: the Shakey robot', 570, 660, 22, DIM, 'r', 'c', a_in(t, S[2] + 22, .6))
    if ph == 3:
        a = a_in(t, S[3] + 0.5, .6); blk(c, 100, 360, 160, 100, 'SENSE', CYAN, a); blk(c, 880, 360, 160, 100, 'ACT', GRN, a)
        for i, (n, col, tt) in enumerate((('Deliberative layer: map + global plan (slow)', BLU, S[3] + 3), ('Executive: sequences tasks, switches behaviours', VIO, S[3] + 9), ('Reactive layer: obstacle avoidance (fast)', GRN, S[3] + 6))):
            y = 250 + i * 130 if i < 2 else 510
            blk(c, 320, y if i != 1 else 380, 500, 100, n, col, a_in(t, tt, .6), 22)
        for y in (300, 430): pass
        c.arrow(265, 400, 315, 300, WHT, 3, a); c.arrow(265, 420, 315, 560, WHT, 3, a); c.arrow(825, 300, 875, 395, WHT, 3, a); c.arrow(825, 560, 875, 440, WHT, 3, a)
        c.line(570, 350, 570, 380, WHT, 3, a); c.line(570, 480, 570, 510, WHT, 3, a)
        e = a_in(t, S[4] + 2, .7); c.text('Industrial AMR  =  hybrid   (e.g. Nav2: global planner + local controller)', 570, 660, 24, AMB, 'x', 'c', e)
    # arena sim
    ax0, ay0 = 1100, 130
    for (x, y, w, h) in ((1500, 470, 130, 12), (1500, 640, 130, 12), (1620, 470, 12, 182)):
        if ph == 1: c.rect(x, y, w, h, (110, 130, 180), 1, 3)
    c.circle(1210, 560, 12, GRN); c.circle(1780, 560, 12, AMB); c.text('goal', 1780, 600, 18, AMB, 'b', 'c')
    if ph >= 1:
        t0 = [0, S[1] + 2, S[2] + 2, S[3] + 4][ph]; u = Lr(t, t0, t0 + 14)
        if ph == 1:
            pos = poly_at([(1210, 560), (1590, 560)], u); robot_td(c, pos[0], pos[1], 0, .55, ORG, True, t * 6)
            if u > .95: c.text('TRAPPED — no plan', 1560, 440, 26, RED, 'x', 'c')
        else:
            bx = 1450; boxa = P(t, t0 + 4.0, t0 + 5.0)
            if ph == 2: path = [(1210, 560), (1360, 560), (1360, 560), (1380, 470), (1560, 470), (1600, 560), (1780, 560)]; keys = [(t0, 0), (t0 + 4, .22), (t0 + 9, .22), (t0 + 13, 1.0)]
            else: path = [(1210, 560), (1350, 560), (1400, 500), (1520, 500), (1570, 560), (1780, 560)]; keys = [(t0, 0), (t0 + 3.5, .3), (t0 + 13, 1.0)]
            uu = kf(t, [(a_, (b_, 0)) for a_, b_ in keys])[0] if False else None
            tt = clamp((t - t0)); 
            def uf(tm, keys=keys):
                if tm <= keys[0][0]: return 0
                for (a_, u0), (b_, u1) in zip(keys[:-1], keys[1:]):
                    if tm <= b_: return u0 + (u1 - u0) * (tm - a_) / (b_ - a_)
                return 1.0
            pos = poly_at(path, uf(t)); c.rect(bx - 35, 525, 70, 70, (176, 130, 80), boxa, 6)
            robot_td(c, pos[0], pos[1], pos[2], .55, ORG, True, t * 6)
            if ph == 2 and t0 + 5 < t < t0 + 9: c.text('replanning… (seconds)', 1440, 420, 26, AMB, 'x', 'c')
            if ph == 3 and t0 + 4 < t < t0 + 7: c.text('instant swerve', 1440, 440, 26, GRN, 'x', 'c')
    if ph == 0 or t < S[1]: c.text('', 0, 0)


@scene('c3_archtable', 3, 'Comparing the three architectures', ["Compare them side by side. Reactive has no world model and responds in milliseconds, but its paths are poor and myopic. Deliberative has a full map and responds in seconds, with optimal paths on the model, but handles surprises poorly. Hybrid uses a map plus local sensing, responds fast through its reactive layer, has near-optimal paths, and handles surprises well."], sfx=[('blip', 3), ('blip', 9), ('blip', 15)])
def c3_archtable(c, t, X):
    S = X.S
    rows = [('World model', 'None', 'Full map', 'Map + local sensing'), ('Response time', 'Milliseconds', 'Seconds', 'Fast (reactive layer)'), ('Path quality', 'Poor, myopic', 'Optimal on the model', 'Near-optimal'),
            ('Handles surprises', 'Very well', 'Poorly', 'Well'), ('Typical robot', 'Toy / cleaning robot', 'Early research robots', 'Industrial AMR (e.g. Nav2)')]
    al = [a_in(t, S[0] + 1.0 + i * 3.2, .7) for i in range(5)]
    table(c, 140, 170, [330, 400, 400, 450], 112, ['Property', 'Reactive', 'Deliberative', 'Hybrid'], rows, al, sz=25)


def beh_paths():
    obs = np.array((4.0, 2.8)); goal = np.array((7.3, 2.8)); r = 0.5; out = {}
    for mode in ('arb', 'fus'):
        q = np.array((0.7, 2.9)); path = [q.copy()]
        for _ in range(900):
            g = goal - q; gn = g / max(np.hypot(*g), 1e-6); o = q - obs; d = max(np.hypot(*o) - r, 0.05); on = o / max(np.hypot(*o), 1e-6); tang = np.array((-on[1], on[0]))
            if tang[1] > 0: tang = -tang
            if mode == 'arb': v = (0.5 * on + 0.9 * tang) if d < 1.0 else gn
            else: wa = clamp(1.2 / d - 0.5, 0, 3); v = gn + wa * (on * 0.6 + tang * 0.6)
            v = v / max(np.hypot(*v), 1e-6); q = q + v * 0.03; path.append(q.copy())
            if np.hypot(*(goal - q)) < 0.1: break
        out[mode] = np.array(path)
    return out


@scene('c3_behav', 3, 'Behaviour-based navigation', ["In behaviour-based navigation, the controller is a set of simple behaviours running in parallel, each with its own goal: go to goal, avoid obstacle, follow wall, dock. The robot's overall motion emerges from how they are combined.",
       "In arbitration, Brooks' subsumption architecture, behaviours have priorities, and a higher one suppresses lower ones. Avoid obstacle overrides go to goal whenever something is close.",
       "In command fusion, called motor schemas, every behaviour outputs a velocity vector, and the vectors are blended as a weighted sum, much like the potential field.",
       "Behaviour-based systems are modular and robust, but complex interactions between behaviours can be hard to predict and tune."], sfx=[('motor', 14, 40), ('blip', 20)])
def c3_behav(c, t, X):
    S = X.S; st = X.st
    if 'bp' not in st: st['bp'] = beh_paths()
    bp = st['bp']; sc = 100
    for i, (x0, nm, col, key, t0) in enumerate(((80, 'ARBITRATION · subsumption (priorities)', AMB, 'arb', S[1]), (990, 'COMMAND FUSION · motor schemas (weighted sum)', CYAN, 'fus', S[2]))):
        c.panel(x0, 330, 850, 560, nm, a_in(t, S[0] + 3, .8), tcol=col); a = a_in(t, S[0] + 3, .8)
        PX = lambda q, x0=x0: (x0 + 25 + q[0] * sc, 370 + q[1] * sc)
        c.circle(*PX((4.0, 2.8)), 50, (110, 130, 180), a); c.circle(*PX((7.3, 2.8)), 12, AMB, a)
        pth = bp[key]; k = int(Lr(t, t0 + 1, t0 + 12) * (len(pth) - 1)) if t > t0 else 0
        if t > S[0] + 3: c.polyline([PX(q) for q in pth[:k + 1]], GRN, 4); q = pth[k]; nq = pth[min(k + 3, len(pth) - 1)]; robot_td(c, *PX(q), math.atan2(nq[1] - q[1], nq[0] - q[0]), .45, ORG, True, t * 6)
        if i == 1 and t > t0:
            qq = pth[k]; goal = np.array((7.3, 2.8)); gn = (goal - qq) / np.hypot(*(goal - qq)); o = qq - np.array((4.0, 2.8)); d = max(np.hypot(*o) - 0.5, .05); on = o / np.hypot(*o)
            tang = np.array((-on[1], on[0])); tang = -tang if tang[1] > 0 else tang; wa = clamp(1.2 / d - 0.5, 0, 3); av = (on * 0.6 + tang * 0.6) * wa
            p = PX(qq)
            c.arrow(p[0], p[1], p[0] + gn[0] * 70, p[1] + gn[1] * 70, GRN, 4); c.arrow(p[0], p[1], p[0] + av[0] * 70, p[1] + av[1] * 70, RED, 4); s_ = gn + av; c.arrow(p[0], p[1], p[0] + s_[0] * 70, p[1] + s_[1] * 70, WHT, 5)
        if i == 0 and t > t0:
            qq = pth[k]; near = np.hypot(*(qq - np.array((4.0, 2.8)))) - 0.5 < 1.0
            for j, (b, col) in enumerate((('avoid obstacle', RED), ('go to goal', GRN))): 
                active = (j == 0 and near) or (j == 1 and not near)
                c.rect(x0 + 560, 380 + j * 80, 260, 60, col if active else C['panel2'], 1 if active else .6, 10); c.text(b + ('' if active else '  (suppressed)'), x0 + 690, 410 + j * 80, 20, WHT if active else DIM, 'b', 'c')
    top = [('go to goal', GRN), ('avoid obstacle', RED), ('follow wall', BLU), ('dock', VIO)]
    for i, (n, col) in enumerate(top): blk(c, 200 + i * 360, 150, 320, 100, n, col, a_in(t, S[0] + 2 + i * 1.5, .6), 26)
    c.text('behaviours run in parallel; motion emerges from how they are combined', 960, 290, 24, DIM, 'r', 'c', a_in(t, S[0] + 8, .8) * (1 - P(t, S[1], S[1] + 1)))
    c.text('modular · robust  —  but interactions are hard to predict and tune', 960, 290, 26, AMB, 'b', 'c', a_in(t, S[3] + 1, .8))


@scene('c3_mission', 3, 'Task planning and mission execution', ["A mission, for example move pallet seventeen from inbound dock to rack B four, is split into tasks: go to pick, load, go to drop, unload. Each task is split into actions for the navigation stack.",
       "Execution is usually modelled as a finite-state machine or a behaviour tree. Each state has entry conditions, an action, and transitions for success and failure.",
       "A recovery branch handles blocked paths, failed docking or low battery, for example by replanning, waiting, reporting to the fleet manager, or going to charge."], sfx=[('motor', 14, 34), ('alarm', 24), ('blip', 12), ('chime', 36)])
def c3_mission(c, t, X):
    S = X.S
    c.rect(200, 120, 1520, 70, C['panel'], .95, 16); c.text('MISSION:  \u201cmove pallet 17 from inbound dock to rack B-4\u201d', 960, 155, 32, AMB, 'x', 'c', a_in(t, S[0] + 0.3, .8))
    st_x = {'IDLE': 130, 'GO TO PICK': 420, 'LOAD': 710, 'GO TO DROP': 1000, 'UNLOAD': 1290}
    names = list(st_x)
    seq = [('IDLE', 2), ('GO TO PICK', 4), ('LOAD', 2.5), ('GO TO DROP', 3), ('RECOVERY', 3.5), ('GO TO DROP', 3.5), ('UNLOAD', 2.5), ('IDLE', 3)]
    tot = sum(d for _, d in seq); T0 = S[0] + 4.0; Tn = X.T - 2.0; sc_ = (Tn - T0) / tot; cur = 'IDLE'; acc = T0; tl = 0
    for nm, d in seq:
        if t >= acc: cur = nm; tl = (t - acc) / (d * sc_)
        acc += d * sc_
    for i, nm in enumerate(names):
        a = a_in(t, S[0] + 3.0 + i * 0.5, .6); x = st_x[nm]; act = cur == nm
        c.rect(x, 250, 250, 100, GRN if act else C['panel'], (1 if act else .95) * a, 16); c.rect(x, 250, 250, 100, GRN if act else C['line'], a, 16, th=3); c.text(nm, x + 125, 300, 28, C['dark'] if act else WHT, 'x', 'c', a)
        if i < 4: c.arrow(x + 255, 300, st_x[names[i + 1]] - 5, 300, WHT, 4, a)
    ra = a_in(t, S[2] + 0.3, .7); act = cur == 'RECOVERY'
    c.rect(700, 430, 400, 90, RED if act else C['panel'], (1 if act else .95) * ra, 16); c.rect(700, 430, 400, 90, RED, ra, 16, th=3); c.text('RECOVERY', 900, 465, 28, WHT, 'x', 'c', ra); c.text('replan · wait · report · go to charge', 900, 498, 20, WHT if act else DIM, 'r', 'c', ra)
    c.arrow(1125, 350, 1000, 430, RED, 3, ra); c.arrow(800, 430, 1100, 350, GRN, 3, ra)
    c.text('failure', 1110, 400, 18, RED, 'b', 'l', ra); c.text('recovered', 900, 400, 18, GRN, 'b', 'r', ra)
    c.text('each state: entry conditions · action · transitions (success / failure)', 960, 575, 22, DIM, 'r', 'c', a_in(t, S[1] + 2, .8))
    # map strip
    c.panel(130, 610, 1660, 290, None, .85)
    dock = (260, 780); rack = (1560, 780); c.rect(dock[0] - 60, dock[1] - 50, 120, 100, (70, 100, 160), 1, 8); c.text('inbound dock', dock[0], dock[1] + 78, 20, DIM, 'b', 'c')
    c.rect(rack[0] - 80, rack[1] - 50, 160, 100, (70, 100, 160), 1, 8); c.text('rack B-4', rack[0], rack[1] + 78, 20, DIM, 'b', 'c')
    ox = 960 if True else 0
    robot_home = (700, 700)
    pos = (700, 680)
    if cur == 'IDLE': pos = (700, 680) if t < T0 + 3 * sc_ else (700, 680)
    elif cur == 'GO TO PICK': pos = (700 + (dock[0] + 80 - 700) * tl, 680 + 100 * tl)
    elif cur == 'LOAD': pos = (dock[0] + 80, 780)
    elif cur == 'GO TO DROP':
        first = (t < T0 + sum(d for n, d in seq[:5]) * sc_); u0 = 0 if first else 0.55; u1 = 0.55 if first else 1.0; u = u0 + (u1 - u0) * tl
        pos = (dock[0] + 80 + (rack[0] - 100 - dock[0] - 80) * u, 780)
    elif cur == 'RECOVERY': pos = (dock[0] + 80 + (rack[0] - 100 - dock[0] - 80) * 0.55, 780)
    elif cur == 'UNLOAD': pos = (rack[0] - 100, 780)
    else: pos = (rack[0] - 100 - (rack[0] - 100 - 700) * tl, 780 - 100 * tl)
    carrying = cur in ('GO TO DROP', 'RECOVERY') or (cur == 'LOAD' and tl > .5)
    if cur == 'RECOVERY':
        bx = dock[0] + 80 + (rack[0] - 100 - dock[0] - 80) * 0.55 + 140; c.rect(bx - 30, 750, 60, 60, MAG, .9, 6); c.text('blocked path', bx, 720, 22, RED, 'x', 'c')
    robot_td(c, pos[0], pos[1], 0, .6, ORG, True, t * 6)
    if carrying: c.rect(pos[0] - 18, pos[1] - 18, 36, 36, (176, 130, 80), 1, 4); c.text('17', pos[0], pos[1], 18, C['dark'], 'x', 'c')
    if cur == 'UNLOAD' and tl > .5: c.rect(rack[0] - 18, rack[1] - 18, 36, 36, (176, 130, 80), 1, 4)
    c.text(f'state: {cur}', 960, 880, 24, GRN if cur != 'RECOVERY' else RED, 'x', 'c')


@scene('c3_fleet', 3, 'Fleet management for multiple AMRs', ["With many robots, a central fleet manager sits between the warehouse management system and the robots.",
       "Task allocation decides which robot takes which order, by distance, battery level and load.",
       "Traffic management reserves path segments and intersections, so robots do not collide or deadlock in narrow aisles.",
       "Charging management sends robots to chargers before their battery runs low, ideally during idle time.",
       "The fleet manager also integrates with doors, lifts and conveyors.",
       "Standard interfaces such as VDA 5050 let robots from different vendors share one fleet manager. Robots report pose, status and battery up, and receive tasks and routes down."],
       sfx=[('motor', 2, 45), ('blip', 7), ('alarm', 17), ('blip', 27), ('chime', 41), ('ping', 36)])
def c3_fleet(c, t, X):
    S = X.S
    c.panel(70, 120, 1190, 780, None, .85)
    ys = (260, 480, 700); xs = (140, 640, 1100)
    for y in ys: c.line(xs[0] - 30, y, xs[2] + 30, y, (50, 66, 100), 36, 1); c.line(xs[0] - 30, y, xs[2] + 30, y, (70, 86, 120), 2, .8)
    for x in xs: c.line(x, ys[0], x, ys[2], (50, 66, 100), 36, 1)
    for (x, y, w, h) in ((230, 310, 330, 130), (740, 310, 300, 130), (230, 520, 330, 130), (740, 520, 300, 130)): c.rect(x, y, w, h, (60, 88, 148), .95, 8)
    c.rect(1130, 650, 90, 100, (60, 200, 150), .8, 8); c.text('CHARGER', 1175, 770, 16, GRN, 'b', 'c')
    t_e = S[2] + 1.5
    R = {}
    R['AMR 1'] = (kf(t, [(0, (140, 480)), (t_e - 5, (140, 480)), (t_e, (640, 480)), (t_e + 4.6, (1100, 480)), (t_e + 5, (1100, 480))]), CYAN)
    wait0, wait1 = t_e - 1.0, t_e + 1.5
    R['AMR 2'] = (kf(t, [(0, (640, 260)), (t_e - 5, (640, 260)), (wait0, (640, 420)), (wait1, (640, 420)), (wait1 + 4.5, (640, 700))]), AMB)
    tc = S[3] + 0.5; R['AMR 3'] = (kf(t, [(0, (320, 700)), (tc, (320, 700)), (tc + 5, (1160, 700))]), MAG)
    k = (t * 110 + 100) % 1400; px = 300 + (k if k < 700 else 1400 - k); R['AMR 4'] = ((px, 260), GRN)
    ordr = a_in(t, S[1] + 0.5, .7)
    for i, (nm, (x, y), col) in enumerate((('T1', (420, 480), CYAN), ('T2', (640, 330), AMB), ('T3', (880, 260), GRN))):
        if ordr > .02 and t < S[2] + 2: pin(c, x, y, col, ordr * (1 - P(t, S[1] + 6, S[1] + 8))); c.text(nm, x + 22, y - 36, 20, WHT, 'b', 'l', ordr)
    if t > S[1] + 2 and t < S[1] + 7:
        for (nm, (x, y), col) in (('AMR 1', (420, 480), CYAN), ('AMR 2', (640, 330), AMB), ('AMR 4', (880, 260), GRN)): 
            r = R[nm][0]; c.dash(r[0], r[1], x, y, col, 2, .8)
        c.text('closest · enough battery · free to carry', 660, 160, 26, WHT, 'b', 'c', a_in(t, S[1] + 2, .6))
    if wait0 < t < wait1 + 0.5:
        pa = 1 if wait0 < t < wait1 else 0
        c.rect(595, 435, 90, 90, AMB, .35, 8); c.rect(595, 435, 90, 90, AMB, 1, 8, th=3); c.text('RESERVED → AMR 1', 640, 560, 20, AMB, 'x', 'c'); c.text('AMR 2 waits', 700, 380, 20, AMB, 'b', 'l')
    # charging
    bat3 = 0.16 if t < tc + 5 else min(1.0, 0.16 + (t - tc - 5) / 8.0)
    for nm, ((x, y), col) in R.items():
        robot_td(c, x, y, 0, .5, col, True, t * 6)
        bat = bat3 if nm == 'AMR 3' else 0.7
        c.rect(x - 22, y - 42, 44, 9, C['line'], 1, 4); c.rect(x - 22, y - 42, 44 * bat, 9, RED if bat < .25 else GRN, 1, 4); c.text(nm, x, y + 40, 16, WHT, 'b', 'c')
    if S[3] < t < S[3] + 5.5: c.text('battery low → go to charger', 560, 780, 26, RED, 'x', 'c')
    d1 = R['AMR 1'][0][0]; opened = 950 < d1 < 1250 or t > S[4]; c.rect(1085, 440 + (0 if not opened else -48), 30, 80, WHT, 1, 4); c.rect(1080, 430, 40, 8, GRN, 1); c.text('door ' + ('open' if opened else 'closed'), 1100, 410, 18, GRN if opened else AMB, 'b', 'c', a_in(t, S[4], .7))
    # diagram
    a = a_in(t, S[0] + 2, .7); vend = a_in(t, S[5] + 0.5, .7)
    c.panel(1290, 120, 570, 780, 'FLEET MANAGEMENT', .9, tcol=GRN)
    blk(c, 1320, 175, 240, 70, 'WMS / MES (orders)', AMB, a, 20); blk(c, 1590, 175, 240, 70, 'Chargers / doors / lifts', VIO, a, 19)
    hl = [0, 1, 2, 3, 4, 4][sweep_cur(X, t) if sweep_cur(X, t) >= 0 else 0]
    c.rect(1320, 300, 510, 150, C['panel'], .95 * a, 14); c.rect(1320, 300, 510, 150, GRN, a, 14, th=3); c.text('FLEET MANAGER', 1575, 330, 26, WHT, 'x', 'c', a)
    for i, nm in enumerate(('task allocation', 'traffic', 'charging', 'integration')):
        on = (hl - 1 == i); c.rect(1335 + i * 123, 365, 118, 60, GRN if on else C['panel2'], .9 * a, 8); c.text(nm, 1394 + i * 123, 395, 15, C['dark'] if on else WHT, 'b', 'c', a)
    c.arrow(1440, 245, 1440, 298, WHT, 3, a); c.text('missions', 1480, 272, 16, DIM, 'b', 'l', a); c.arrow(1700, 450, 1700, 245 + 55, WHT, 0, 0)
    c.line(1710, 245, 1710, 300, VIO, 3, a)
    for i, nm in enumerate(('AMR 1', 'AMR 2', 'AMR 3')):
        x = 1320 + i * 175; c.arrow(1575, 450, x + 75, 560, WHT, 3, a); blk(c, x, 560, 150, 90, ('Vendor ' + 'ABC'[i]) if vend > .5 else nm, (CYAN, AMB, MAG)[i], a, 20); c.text('nav stack', x + 75, 625, 15, DIM, 'r', 'c', a)
    c.text('up: pose, status, battery', 1575, 700, 22, GRN, 'b', 'c', a); c.text('down: tasks, routes', 1575, 740, 22, AMB, 'b', 'c', a)
    if vend > .02: c.rect(1320, 470, 510, 44, VIO, .9 * vend, 10); c.text('VDA 5050 — standard interface', 1575, 492, 24, WHT, 'x', 'c', vend)


@scene('c3_safety1', 3, 'Safety: warning and protective fields', ["AMRs share floors with people, so safety is designed in layers. If one layer fails, another still protects.",
       "The most important element is the safety-rated laser scanner with configurable fields. When anything enters the warning field, the robot slows down. When anything enters the protective field, it stops.",
       "The protective field must be at least as long as the robot's stopping distance at its current speed, so the fields grow with speed."], sfx=[('motor', 4, 22), ('alarm', 12.5), ('alarm', 16), ('ping', 5)])
def c3_safety1(c, t, X):
    S = X.S; st = X.st
    if 'sim' not in st:
        x, v = 220.0, 1.0; tab = []
        for i in range(int(X.T * 30) + 2):
            tm = i / 30
            if tm < S[1] + 0.5: tab.append((x, 1.0, 0)); continue
            Lw = 150 + 280 * v; Lp = 60 + 170 * v; front_w = x + 100 + Lw; front_p = x + 100 + Lp; px = 1500
            zone = 2 if front_p >= px else 1 if front_w >= px else 0
            tgt = 1.0 if zone == 0 else 0.35 if zone == 1 else 0.0
            v += (tgt - v) * 0.08; x += v * 150 / 30; tab.append((x, v, zone))
        st['sim'] = tab
    x, v, zone = st['sim'][min(int(t * 30), len(st['sim']) - 1)]
    c.panel(70, 130, 1780, 520, None, .85); c.rect(100, 360, 1720, 200, (40, 54, 88), .8)
    fa = a_in(t, S[1] + 0.3, .7); Lw = 150 + 280 * v; Lp = 60 + 170 * v
    c.rect(x + 100, 380, Lw, 160, AMB, .18 * fa, 10); c.rect(x + 100, 380, Lw, 160, AMB, fa, 10, th=3)
    c.rect(x + 100, 410, Lp, 100, RED, .3 * fa, 8); c.rect(x + 100, 410, Lp, 100, RED, fa, 8, th=3)
    robot_td(c, x, 460, 0, 1.3, ORG, True, t * 8)
    c.text('warning field → slow down', x + 100 + Lw / 2, 355, 20, AMB, 'b', 'c', fa); c.text('protective field → STOP', x + 100 + Lp / 2, 530, 18, RED, 'b', 'c', fa)
    pa = a_in(t, S[1] + 0.5, .7); c.circle(1500, 440, 24, MAG, pa); c.circle(1500, 392, 14, MAG, pa); c.text('person', 1500, 500, 22, MAG, 'b', 'c', pa)
    c.rect(100, 580, 420, 50, C['panel'], .95, 10); c.text(f'speed: {v * 1.5:.2f} m/s', 130, 605, 26, WHT, 'b', 'l'); c.bar(330, 595, 170, 20, v, GRN if zone == 0 else AMB if zone == 1 else RED)
    c.text(['clear', 'WARNING — slowing', 'PROTECTIVE — STOP'][zone], 960, 600, 34, [GRN, AMB, RED][zone], 'x', 'c', pa)
    b = a_in(t, S[2] + 0.5, .8)
    if b > .02:
        c.rect(70, 670, 1780, 230, C['dark'], .85 * b, 14)
        for i, (nm, w1, col) in enumerate((('slow  →  short stopping distance  →  short field', 220, GRN), ('fast  →  long stopping distance  →  long field', 520, RED))):
            c.rect(150, 710 + i * 80, w1, 40, col, .5 * b, 8); c.rect(150, 710 + i * 80, w1, 40, col, b, 8, th=3); c.text(nm, 150 + w1 + 30, 730 + i * 80, 26, WHT, 'b', 'l', b)
    c.text('field length ≥ stopping distance', 1400, 160, 30, WHT, 'x', 'c', b)


@scene('c3_safety2', 3, 'Safety: layered protection', ["Around the scanner, more layers add protection. Bumpers, contact edges and three-D cameras detect obstacles outside the scan plane. Emergency stops, safe torque off and brakes give an immediate, reliable stop.",
       "Speed zones slow the robot near crossings, people, docks and ramps. Costmap inflation and the DWA clearance term keep a safety margin. Fleet traffic control and marked lanes prevent robot to robot conflicts.",
       "Warning lights, sounds and projected path lights make the robot's intention visible. And a risk assessment, with standards ISO 3691-4, ISO 13849 performance level d, and IEC 61496, proves that the whole system is safe before deployment."], sfx=[('blip', 3), ('blip', 10), ('blip', 21), ('chime', 29)])
def c3_safety2(c, t, X):
    S = X.S
    layers = [('Sensing', 'Safety-rated LiDAR (protective / warning fields) · bumpers, contact edges, 3-D cameras', CYAN, S[0] + 0.5), ('Hardware', 'Emergency-stop buttons · safe torque off · brakes', RED, S[0] + 7.0),
              ('Software', 'Speed zones and limits · costmap inflation, DWA clearance term', GRN, S[1] + 0.5), ('System', 'Fleet traffic control · marked AMR lanes', AMB, S[1] + 8.0),
              ('Human interface', 'Warning lights, sounds, projected path lights', VIO, S[2] + 0.5), ('Process', 'Risk assessment · ISO 3691-4 · ISO 13849 (PL d) · IEC 61496', BLU, S[2] + 7.0)]
    cx, cy = 480, 500
    for i in range(5, -1, -1):
        nm, d, col, tt = layers[i]; a = a_in(t, tt, .8); r = 70 + i * 62
        c.circle(cx, cy, r, col, .16 * a); c.circle(cx, cy, r, col, a, 3)
    robot_td(c, cx, cy, 0, .7, ORG, True, t * 6)
    for i, (nm, d, col, tt) in enumerate(layers):
        a = a_in(t, tt, .8); y = 175 + i * 118
        c.rect(960, y, 880, 100, C['panel'], .95 * a, 14); c.rect(960, y, 880, 100, col, a, 14, th=3); c.text(f'{i+1}  {nm}', 990, y + 30, 28, col, 'x', 'l', a); c.para(d, 990, y + 56, 820, 20, WHT, 'r', 1.2, a)
        if a > .1: c.line(cx + 70 + i * 62, cy - 4, 955, y + 50, col, 1, .35 * a)


def draw_icon_cards(c, t, X, cards, a0):
    for i, (x, ttl, sub, col) in enumerate(cards): pass


@scene('c3_apps', 3, 'Applications of AMRs', ["Where are AMRs used? In warehousing: goods-to-person picking, pallet and tote transport, and inventory scanning.",
       "In logistics: tugging carts between zones, cross-docking and parcel sorting.",
       "In manufacturing: line-side supply of parts, moving work-in-progress between machines, and mobile manipulators tending machines.",
       "And in services: hospital delivery of medicines and linen, airport and retail assistance."], sfx=[('motor', 1, 22), ('blip', 3), ('blip', 11), ('blip', 16), ('blip', 24)])
def c3_apps(c, t, X):
    S = X.S
    cards = [('WAREHOUSING', 'goods-to-person picking · pallet and tote transport · inventory scanning', CYAN, S[0]), ('LOGISTICS', 'tugging carts · cross-docking · parcel sorting', AMB, S[1]),
             ('MANUFACTURING', 'line-side supply of parts · work-in-progress · machine tending', GRN, S[2]), ('SERVICES', 'hospital medicines and linen · airport and retail assistance', MAG, S[3])]
    for i, (ttl, sub, col, tt) in enumerate(cards):
        a = a_in(t, tt + 0.2, .8); x = 80 + i * 450; y = 170 + 20 * (1 - a)
        c.rect(x, y, 420, 640, C['panel'], .95 * a, 20); c.rect(x, y, 420, 640, col, a, 20, th=3); c.text(ttl, x + 210, y + 40, 30, col, 'x', 'c', a); c.para(sub, x + 25, y + 500, 370, 22, WHT, 'r', 1.25, a)
        cy = y + 280; ph = (t * 0.25 + i * .2) % 1.0; sw = math.sin(ph * 2 * math.pi)
        c.rect(x + 20, cy + 60, 380, 8, (70, 90, 130), a, 4)
        if i == 0:
            for k in range(3): c.rect(x + 40 + k * 120, cy - 120, 100, 150, (64, 96, 160), a, 6); c.rect(x + 55 + k * 120, cy - 100, 70, 40, CART[k], a, 4); c.rect(x + 55 + k * 120, cy - 40, 70, 40, CART[k + 1], a, 4)
            rx = x + 210 + 150 * sw; robot_td(c, rx, cy + 20, 0, .55, ORG, True, t * 6, a); c.rect(rx - 20, cy - 12, 40, 22, CART[0], a, 4)
        if i == 1:
            rx = x + 120 + 120 * (sw + 1) / 2 * 1.2; robot_td(c, rx + 120, cy + 20, 0, .5, ORG, True, t * 6, a)
            for k in range(2): c.rect(rx + 10 - k * 90, cy - 8, 70, 50, (110, 130, 180), a, 6); c.circle(rx + 25 - k * 90, cy + 50, 8, DIM, a); c.circle(rx + 55 - k * 90, cy + 50, 8, DIM, a)
        if i == 2:
            c.rect(x + 280, cy - 60, 110, 110, (90, 100, 130), a, 8); c.text('station', x + 335, cy - 70, 18, DIM, 'b', 'c', a); rx = x + 90 + 150 * (sw + 1) / 2
            robot_td(c, rx, cy + 20, 0, .55, ORG, True, t * 6, a); c.rect(rx - 18, cy - 12, 36, 24, (176, 130, 80), a, 4)
        if i == 3:
            c.rect(x + 160, cy - 110, 100, 100, C['dark'], a, 10); c.rect(x + 200, cy - 95, 20, 70, WHT, a, 4); c.rect(x + 175, cy - 70, 70, 20, WHT, a, 4)
            rx = x + 80 + 220 * (sw + 1) / 2; robot_td(c, rx, cy + 20, 0, .55, ORG, True, t * 6, a); c.rect(rx - 14, cy - 10, 28, 20, GRN, a, 4)


def floor_tex(w=800, h=560):
    img = np.zeros((h, w, 3), np.uint8); img[:] = (40, 52, 80)
    for i in range(0, w, 32): img[:, i] = (56, 70, 104)
    for j in range(0, h, 32): img[j, :] = (56, 70, 104)
    return img


@scene('c3_assembly', 3, 'An AMR on an automobile assembly line', ["Here is a practical example from manufacturing. An AMR carries components through an automobile assembly line, delivering parts line-side to each station, then returning for the next load.",
       "It works with the same hybrid navigation, safety fields and fleet manager we have just studied, so it shares the floor safely with workers and other robots."], sfx=[('motor', 1, 24), ('blip', 12), ('chime', 22)])
def c3_assembly(c, t, X):
    S = X.S; iso = Iso(960 - 3.46 * 33 * 0.0 - 200, 210, 33)
    iso.floor(c, floor_tex(), 0, 0, 24, 16)
    iso.box(c, 0, 6.5, 24, 3.2, 0.35, (70, 76, 96))
    for i in range(0, 24, 2): iso.box(c, i + 0.2, 7.0, 0.9, 2.2, 0.38, (96, 104, 128), z0=0.0, a=0.6)
    objs = []
    carx = (t * 1.1) % 6.0
    for k in range(5): objs.append((carx + k * 6.0 - 6.0, 'car', k))
    for gx in (7.0, 13.0, 19.0): objs.append((gx, 'gantry', gx))
    for rx in (7.0, 13.0, 19.0): objs.append((rx + 0.2, 'rack', rx))
    # AMR route: storage (1.5,2.5) -> rack line-side (13,4.2)
    path = [(2.0, 3.0), (13.5, 3.0), (13.5, 4.6), (13.5, 3.0), (2.0, 3.0)]
    u = ((t - S[0] - 2.0) / 14.0) % 1.0 if t > S[0] + 2.0 else 0.0
    pos = poly_at(path, u); carrying = u < 0.45
    robots_depth = pos[0] + pos[1]
    objs.append((robots_depth, 'amr', 0)); objs.append((3.0 + 2.5, 'store', 0))
    objs.sort(key=lambda o: (o[0] + (6.5 if o[1] in ('car', 'gantry') else 0)) if o[1] != 'amr' else o[0] + 3.0)
    cols = [(230, 90, 90), (90, 170, 255), (240, 200, 70), (120, 220, 150), (200, 120, 240)]
    for d, k, i in objs:
        if k == 'car':
            x = d
            if -4 < x < 25:
                iso.box(c, x, 7.1, 3.6, 1.8, 0.7, cols[i % 5], z0=0.4); iso.box(c, x + 0.9, 7.3, 1.8, 1.4, 0.55, shade(cols[i % 5], .85), z0=1.1)
        elif k == 'gantry':
            iso.box(c, i, 6.2, 0.3, 0.3, 2.6, (150, 160, 190)); iso.box(c, i, 9.5, 0.3, 0.3, 2.6, (150, 160, 190)); iso.box(c, i, 6.2, 0.3, 3.6, 0.3, (130, 140, 170), z0=2.6)
            iso.box(c, i + 0.05, 7.6, 0.2, 0.2, 0.9, ORG, z0=1.7) if int(t * 2) % 2 == 0 else iso.box(c, i + 0.05, 7.6, 0.2, 0.2, 0.6, ORG, z0=2.0)
        elif k == 'rack':
            iso.box(c, i, 4.4, 1.6, 0.7, 1.2, (64, 96, 160)); iso.box(c, i + 0.15, 4.5, 0.6, 0.5, 0.4, CART[1], z0=1.2)
        elif k == 'store':
            iso.box(c, 0.8, 1.8, 2.4, 1.2, 1.2, (64, 96, 160)); iso.box(c, 1.0, 1.9, 0.8, 0.9, 0.5, CART[0], z0=1.2); iso.box(c, 2.0, 1.9, 0.8, 0.9, 0.5, CART[2], z0=1.2)
        else:
            robot_iso(iso, c, pos[0], pos[1], pos[2], ORG)
            if carrying: iso.rbox(c, pos[0], pos[1], 0.6, 0.5, pos[2], 0.52, 1.0, CART[3])
    c.text('storage', *iso.p(1.5, 1.2, 1.9), 20, DIM, 'b', 'c'); c.text('line-side rack', *iso.p(13.5, 3.8, 1.9), 20, DIM, 'b', 'c'); c.text('assembly line', *iso.p(12, 10.0, 0.4), 24, AMB, 'x', 'c')
    c.text('AMR delivers parts line-side', 960, 140, 34, GRN, 'x', 'c', a_in(t, S[0] + 3, .8))


@scene('c3_trends', 3, 'Emerging trends', ["Emerging trends. Learning-based navigation uses deep reinforcement learning and imitation learning for crowded spaces. Semantic maps know objects and zones, like pallet and walkway, not just occupancy.",
       "Mobile manipulation puts an arm on an AMR so it picks as well as moves. And cloud and five G fleets, digital twins and interoperability through VDA 5050 let mixed-vendor fleets be planned and tested in simulation first."], sfx=[('blip', 3), ('blip', 9), ('blip', 17), ('blip', 24)])
def c3_trends(c, t, X):
    S = X.S
    cards = [('LEARNING-BASED NAVIGATION', 'deep RL · imitation learning · crowded spaces', CYAN, S[0] + 0.5), ('SEMANTIC MAPS', 'objects and zones: pallet, walkway', AMB, S[0] + 7.5), ('MOBILE MANIPULATION', 'an arm on an AMR: picks as well as moves', GRN, S[1] + 0.5), ('CLOUD · 5G · DIGITAL TWINS', 'mixed-vendor fleets (VDA 5050), tested in simulation first', VIO, S[1] + 7.5)]
    for i, (ttl, sub, col, tt) in enumerate(cards):
        a = a_in(t, tt, .8); x = 80 + i * 450; y = 170
        c.rect(x, y, 420, 640, C['panel'], .95 * a, 20); c.rect(x, y, 420, 640, col, a, 20, th=3); c.para(ttl, x + 25, y + 30, 370, 26, col, 'x', 1.2, a); c.para(sub, x + 25, y + 520, 370, 22, WHT, 'r', 1.25, a)
        cx, cy = x + 210, y + 320
        if i == 0:
            layers = [(cx - 110, 3), (cx - 40, 4), (cx + 40, 4), (cx + 110, 2)]
            for (lx, n) in layers:
                for j in range(n): c.circle(lx, cy - (n - 1) * 30 + j * 60, 14, col, a)
            for (l0, n0), (l1, n1) in zip(layers[:-1], layers[1:]):
                for j in range(n0):
                    for k in range(n1): c.line(l0, cy - (n0 - 1) * 30 + j * 60, l1, cy - (n1 - 1) * 30 + k * 60, col, 1, .25 * a)
            c.circle(cx - 110 + 220 * ((t * .4) % 1), cy, 7, WHT, a)
        if i == 1:
            for k, (nm, ccol, (rx, ry, rw, rh)) in enumerate((('pallet', CART[0], (cx - 150, cy - 120, 130, 90)), ('walkway', GRN, (cx - 150, cy + 10, 300, 70)), ('rack', BLU, (cx + 10, cy - 120, 140, 90)))):
                c.rect(rx, ry, rw, rh, ccol, .45 * a, 8); c.rect(rx, ry, rw, rh, ccol, a, 8, th=2); c.text(nm, rx + rw / 2, ry + rh / 2, 20, WHT, 'b', 'c', a)
        if i == 2:
            robot_td(c, cx, cy + 90, 0, 1.0, ORG, True, t * 6, a); ang = 0.6 * math.sin(t * 1.5)
            p1 = (cx - 10, cy + 60); p2 = (p1[0] + 90 * math.cos(-1.2 + ang), p1[1] + 90 * math.sin(-1.2 + ang)); p3 = (p2[0] + 80 * math.cos(-0.2 - ang), p2[1] + 80 * math.sin(-0.2 - ang))
            c.line(*p1, *p2, WHT, 10, a); c.line(*p2, *p3, WHT, 8, a); c.circle(*p3, 10, GRN, a); c.rect(p3[0] + 10, p3[1] + 20, 44, 40, CART[0], a, 4)
        if i == 3:
            c.circle(cx - 40, cy - 80, 60, DIM, a); c.circle(cx + 40, cy - 90, 70, DIM, a); c.circle(cx + 100, cy - 60, 45, DIM, a); c.rect(cx - 90, cy - 80, 220, 50, DIM, a)
            for k in range(3):
                rx = cx - 120 + k * 120; robot_td(c, rx, cy + 110, 0, .45, ORG, True, t * 6, a); c.dash(rx, cy + 85, cx, cy - 30, VIO, 2, a); flow_dots(c, [(rx, cy + 85), (cx, cy - 30)], t + k, WHT, 2, .5, 4)
            c.text('5G', cx + 130, cy + 10, 24, VIO, 'x', 'c', a)


@scene('c3_rev', 3, 'Chapter 3 · revision summary', ["Chapter three revision. Reactive, deliberative and hybrid architectures: hybrid plans slowly, reacts quickly, and sequences in between, and it is the standard for industrial AMRs.",
       "Behaviour-based navigation uses arbitration or command fusion. Missions are modelled as state machines with recovery.",
       "The fleet manager allocates tasks, manages traffic and charging, and talks to robots through VDA 5050.",
       "Safety is layered: scanner fields, emergency stops, speed zones, inflation, fleet control and standards."], sfx=[('chime', 1.0), ('blip', 9), ('blip', 17), ('blip', 25)])
def c3_rev(c, t, X):
    S = X.S
    items = ['Architectures: reactive (sense → act) · deliberative (model, plan) · hybrid (plan slowly, react quickly, sequence in between)', 'Behaviours: arbitration vs command fusion  ·  Missions: finite-state machine with a recovery branch',
             'Fleet manager: task allocation, traffic, charging, integration  ·  VDA 5050 for mixed vendors', 'Safety in layers: scanner fields, e-stops, speed zones, inflation, fleet control, ISO / IEC standards']
    for i, it in enumerate(items):
        a = a_in(t, S[i] + 0.4, .8); y = 220 + i * 150
        c.rect(120, y, 1680, 120, C['panel'], .95 * a, 20); c.rect(120, y, 1680, 120, GRN, a, 20, th=3)
        c.text(str(i + 1), 190, y + 60, 54, GRN, 'x', 'c', a); c.para(it, 260, y + 24, 1480, 28, WHT, 'b', 1.25, a)
    c.text('REVISION · CHAPTER 3', 960, 160, 38, GRN, 'x', 'c', a_in(t, 0.3, .6))
