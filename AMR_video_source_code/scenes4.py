from common import *
import world as wd
from scenes1 import eqfrac, grid_cells, UNK, FREEC, OCCC
from scenes3 import poly_at, blk

CYAN, AMB, GRN, RED, MAG, WHT, DIM, ORG, BLU, VIO = (C[k] for k in ('cyan', 'amber', 'green', 'red', 'mag', 'white', 'dim', 'orange', 'blue', 'violet'))


@scene('n_title', 4, '', ["Numerical problem demonstrations. For each problem we list the given values, write the formula, substitute, compute, and sanity-check the answer."], sfx=[('ping', 1.0)])
def n_title(c, t, X): title_card(c, t, X, '04', 'NUMERICAL PROBLEM', 'DEMONSTRATIONS', MAG)


def stepline(c, t, tt, y, label, s, col=WHT, x=100, sz=30, lc=None):
    a = a_in(t, tt, .7)
    c.text(label, x, y, 22, lc or MAG, 'b', 'l', a); c.eq(s, x + 160, y, sz, col, 'l', a)


@scene('n1_logodds', 4, 'Problem 1 · Log-odds occupancy update', [
    "Problem one: log-odds update. A cell starts unknown, so p is point five and l zero is zero. The sensor model gives p equals point eight for a hit and point three for a miss. The cell sees hit, miss, hit.",
    "First, the log-odds of each reading. l hit equals natural log of point eight over point two, which is one point three eight six. l miss equals natural log of point three over point seven, which is minus point eight four seven.",
    "After the first hit: l equals zero plus one point three eight six, so p is point eight zero. After the miss: l equals one point three eight six minus point eight four seven, which is point five three nine, and p is point six three. After the second hit: l equals point five three nine plus one point three eight six, which is one point nine two five.",
    "Convert back: p equals one minus one over one plus e to the one point nine two five, which is point eight seven three. Since p is greater than point five, the cell is marked occupied.",
    "Sanity check: two hits outweigh one miss, so the cell should be more likely occupied than after a single hit, and point eight seven three is greater than point eight. Common mistake: adding probabilities instead of log-odds."],
       sfx=[('blip', 12), ('blip', 24), ('blip', 33), ('chime', 52)])
def n1(c, t, X):
    S = X.S
    lh = math.log(0.8 / 0.2); lm = math.log(0.3 / 0.7); ls = [0.0, lh, lh + lm, 2 * lh + lm]; ps = [1 - 1 / (1 + math.exp(l)) for l in ls]
    c.panel(70, 120, 900, 780, 'WORKING', .88, tcol=MAG)
    L = [(S[0] + 3, 'GIVEN', 'p_{0} = 0.5  →  l_{0} = 0', 190), (S[0] + 7, '', 'p_{hit} = 0.8      p_{miss} = 0.3', 245), (S[0] + 11, '', 'sequence:  hit, miss, hit', 300),
         (S[1] + 2, 'l_{hit}', 'ln(0.8 / 0.2)  =  1.386', 390), (S[1] + 8, 'l_{miss}', 'ln(0.3 / 0.7)  =  −0.847', 445),
         (S[2] + 1, 'hit', 'l = 0 + 1.386 = 1.386   (p = 0.80)', 535), (S[2] + 9, 'miss', 'l = 1.386 − 0.847 = 0.539   (p = 0.63)', 590), (S[2] + 19, 'hit', 'l = 0.539 + 1.386 = 1.925', 645),
         (S[3] + 0.5, 'convert', 'p = 1 − 1/(1 + e^{1.925}) = 0.873', 735), (S[3] + 7, '', 'p > 0.5  →  cell is OCCUPIED', 790)]
    for tt, lab, s, y in L: stepline(c, t, tt, y, lab, s, GRN if 'OCC' in s else WHT, x=100, sz=28)
    c.text('FORMULA:  l_{t} = l_{t−1} + l_{inv} − l_{0}', 520, 160, 26, CYAN, 's', 'c', a_in(t, S[0] + 1, .7), mth=True)
    x0, y0, w, h = 1050, 220, 760, 480
    c.panel(1020, 120, 820, 780, 'CELL PROBABILITY AFTER EACH READING', .88, tcol=CYAN)
    c.line(x0, y0 + h, x0 + w, y0 + h, DIM, 2); c.line(x0, y0 + h * 0.5, x0 + w, y0 + h * 0.5, AMB, 1, .6); c.text('p = 0.5', x0 + w - 6, y0 + h * 0.5 - 14, 18, AMB, 'b', 'r')
    labs = ['start', 'hit', 'miss', 'hit']; times = [S[0] + 3, S[2] + 1, S[2] + 9, S[2] + 19]; cols = [DIM, RED, BLU, RED]
    for i in range(4):
        a = a_in(t, times[i] if i else S[0] + 3, .7); bx = x0 + 40 + i * 180; bh = h * ps[i] * a
        c.rect(bx, y0 + h - bh, 130, bh, cols[i], .9 * a, 8); c.text(f'p = {ps[i]:.2f}', bx + 65, y0 + h - bh - 38, 22, WHT, 'b', 'c', a); c.text(f'l = {ls[i]:.2f}', bx + 65, y0 + h - bh - 12, 20, DIM, 'b', 'c', a); c.text(labs[i], bx + 65, y0 + h + 28, 24, WHT, 'b', 'c', a)
    fa = a_in(t, S[4] + 0.5, .7)
    c.rect(1060, 800, 740, 70, C['dark'], .85 * fa, 14); c.text('0.873 > 0.80  ✓   ·   never add probabilities — add log-odds', 1430, 835, 24, GRN, 'b', 'c', fa)


@scene('n2_dijkstra', 4, 'Problem 2 · Dijkstra on a small graph', [
    "Problem two: Dijkstra on the example graph. Find the shortest path from S to G.",
    "Initialise: S is zero, all others infinity. Expand S: P becomes four, Q becomes one.",
    "Expand Q at cost one: P drops from four to three, R becomes six, G becomes nine.",
    "Expand P at cost three: R drops from six to four. Expand R at cost four: G drops from nine to seven. Finally expand G at cost seven.",
    "The path is S, Q, P, R, G, with total cost one plus two plus one plus three equals seven. Common mistake: stopping when the goal is first reached, instead of when it is expanded. G was reached with cost nine, but a cheaper route of seven arrived later."],
       sfx=[('blip', 6), ('blip', 12), ('blip', 18), ('chime', 36)])
def n2(c, t, X):
    S = X.S
    pos = {'S': (200, 500), 'P': (430, 280), 'R': (680, 300), 'G': (860, 520), 'Q': (440, 700)}
    edges = [('S', 'P', 4), ('S', 'Q', 1), ('P', 'Q', 2), ('P', 'R', 1), ('Q', 'R', 5), ('R', 'G', 3), ('Q', 'G', 8)]
    path = ['S', 'Q', 'P', 'R', 'G']; pa = a_in(t, S[4] + 0.5, 1.0)
    c.panel(70, 120, 880, 780, 'GRAPH', .88, tcol=MAG)
    for (u, v, w) in edges:
        on = pa > 0 and any(path[i] == u and path[i + 1] == v or path[i] == v and path[i + 1] == u for i in range(4))
        c.line(*pos[u], *pos[v], GRN if on else (110, 130, 160), 8 if on else 4, 1); c.text(str(w), (pos[u][0] + pos[v][0]) / 2 + 14, (pos[u][1] + pos[v][1]) / 2 - 18, 28, AMB, 'x', 'c')
    # dijkstra by code
    adj = {}
    for u, v, w in edges: adj.setdefault(u, []).append((v, w)); adj.setdefault(v, []).append((u, w))
    d = {n: float('inf') for n in pos}; d['S'] = 0; done = []; rows = [('Init', '–', dict(d))]
    while len(done) < 5:
        u = min((n for n in d if n not in done), key=lambda n: d[n]); done.append(u)
        for v, w in adj[u]:
            if v not in done and d[u] + w < d[v]: d[v] = d[u] + w
        rows.append((str(len(done)), f'{u} ({d[u]})', dict(d)))
    times = [S[1] + 0.5, S[1] + 4.5, S[2] + 2.0, S[3] + 1.0, S[3] + 6.0, S[3] + 11.0]
    cur = max([i for i, tm in enumerate(times) if t >= tm] or [-1])
    exp_nodes = [r[1][0] for r in rows[1:cur + 1]] if cur >= 1 else []
    for n, (x, y) in pos.items():
        ex = n in exp_nodes; c.circle(x, y, 40, GRN if ex else (210, 230, 255)); c.circle(x, y, 40, BLU, 1, 4); c.text(n, x, y, 34, C['dark'], 'x', 'c')
        if n in d_at(rows, cur) and d_at(rows, cur)[n] < 1e9: c.text(f'd = {d_at(rows, cur)[n]}', x, y - 62, 24, AMB, 'x', 'c')
    # table
    hdr = ['Step', 'Expanded', 'S', 'P', 'Q', 'R', 'G']; cw = [100, 170, 100, 100, 100, 100, 100]; x0, y0 = 1000, 180
    c.panel(980, 120, 880, 560, 'COSTS  d( · )   after each expansion', .88, tcol=CYAN)
    cx = x0
    for j, h in enumerate(hdr): c.text(h, cx + cw[j] / 2, y0 + 20, 24, CYAN, 'b', 'c'); cx += cw[j]
    for i, (st_, ex, dd) in enumerate(rows):
        a = a_in(t, times[i], .6)
        if a < .02: continue
        y = y0 + 50 + i * 62; cx = x0; changed = rows[i - 1][2] if i else {}
        c.rect(x0 - 10, y, sum(cw) + 10, 54, C['panel2'], .9 * a, 8)
        vals = [st_, ex] + ['∞' if dd[n] == float('inf') else str(dd[n]) for n in 'SPQRG']
        for j, v in enumerate(vals):
            ch = j >= 2 and i > 0 and dd['SPQRG'[j - 2]] != changed.get('SPQRG'[j - 2])
            c.text(v, cx + cw[j] / 2, y + 27, 26, AMB if ch else WHT, 'x' if ch else 'r', 'c', a); cx += cw[j]
    b = a_in(t, S[4] + 0.5, .8)
    c.rect(980, 710, 880, 180, C['dark'], .85 * b, 16); c.rect(980, 710, 880, 180, GRN, b, 16, th=3)
    c.text('Path:  S → Q → P → R → G', 1420, 755, 38, GRN, 'x', 'c', b); c.text('total cost = 1 + 2 + 1 + 3 = 7', 1420, 810, 34, WHT, 'x', 'c', b)
    c.text('G first reached at 9, later improved to 7 — stop when EXPANDED, not when reached', 1420, 862, 20, AMB, 'b', 'c', a_in(t, S[4] + 8, .8))


def d_at(rows, cur): return rows[max(cur, 0)][2] if cur >= 0 else {}


@scene('n3_potential', 4, 'Problem 3 · Potential field forces', [
    "Problem three: potential field forces. A robot at one, one metres, goal at five, four metres, with k att equal to one.",
    "Attractive force: F att equals minus k att times q minus q goal. That is minus one times, open bracket, one minus five, one minus four, which gives four, three. The magnitude is five units, pointing at the goal.",
    "Now an obstacle half a metre away, with rho zero equal to one metre and eta equal to one. The repulsive magnitude is eta times one over rho minus one over rho zero, times one over rho squared. That is one times two minus one, times one times four, which equals four units, pointing away from the obstacle.",
    "At one metre or more, the repulsive force would be zero."], sfx=[('blip', 9), ('blip', 25), ('chime', 42)])
def n3(c, t, X):
    S = X.S; sc = 100; ox, oy = 110, 160
    c.panel(70, 120, 800, 780, 'COORDINATES (metres)', .88, tcol=MAG)
    PX = lambda q: (ox + 20 + q[0] * sc, oy + 700 - q[1] * sc - 60)
    for i in range(7): c.line(*PX((i, 0)), *PX((i, 6)), (40, 56, 90), 1); 
    for j in range(7): c.line(*PX((0, j)), *PX((6, j)), (40, 56, 90), 1)
    for i in range(7): c.text(str(i), *PX((i, -0.3)), 18, DIM, 'r', 'c')
    a0 = a_in(t, S[0] + 3, .8); c.circle(*PX((1, 1)), 14, ORG, a0); c.text('robot (1, 1)', PX((1, 1))[0] + 20, PX((1, 1))[1] + 30, 22, ORG, 'b', 'l', a0)
    c.circle(*PX((5, 4)), 16, AMB, a0); c.text('goal (5, 4)', PX((5, 4))[0], PX((5, 4))[1] - 30, 22, AMB, 'b', 'c', a0)
    a1 = a_in(t, S[1] + 6, .8); p = PX((1, 1)); c.arrow(p[0], p[1], p[0] + 4 * 0.6 * sc * 0.9, p[1] - 3 * 0.6 * sc * 0.9, GRN, 6, a1); c.text('F_att = (4, 3)', p[0] + 230, p[1] - 130, 24, GRN, 'x', 'c', a1)
    a2 = a_in(t, S[2] + 8, .8); ob = (PX((0.5, 1.4))); c.circle(ob[0] - 20, ob[1] - 10, 0.0, RED, 0); 
    c.circle(p[0] - 0.5 * sc, p[1], 24, (110, 130, 180), a2); c.circle(p[0] - 0.5 * sc, p[1], 1.0 * sc, RED, .6 * a2, 2); c.text('obstacle 0.5 m away', p[0] - 0.5 * sc, p[1] + 70, 20, DIM, 'b', 'c', a2)
    c.arrow(p[0], p[1], p[0] + 4 * 0.45 * sc * 0.0 + 0.55 * sc * 0.6, p[1] + 0.9 * sc * 0.6, RED, 5, a2 * 0)  # direction illustrative
    c.arrow(p[0] - 0.5 * sc + 30, p[1] + 20, p[0] - 0.5 * sc + 140, p[1] + 90, RED, 5, a2); c.text('F_rep: |F_rep| = 4  (illustrative direction)', p[0] + 60, p[1] + 150, 22, RED, 'b', 'l', a2)
    c.panel(900, 120, 950, 780, 'CALCULATION', .88, tcol=CYAN)
    L = [(S[1] + 0.5, 'formula', 'F_{att} = −k_{att} (q − q_{goal})', 190, WHT), (S[1] + 3.0, 'substitute', '= −1 · ( (1, 1) − (5, 4) )', 250, WHT), (S[1] + 5.5, 'compute', '= (4, 3)      |F_{att}| = √(4² + 3²) = 5 units', 310, GRN),
         (S[2] + 0.5, 'formula', '|F_{rep}| = η (1/ρ − 1/ρ_{0}) (1/ρ²)    for ρ ≤ ρ_{0}', 430, WHT), (S[2] + 5.0, 'substitute', '= 1 · (1/0.5 − 1/1) · (1/0.5²)', 490, WHT), (S[2] + 9.0, 'compute', '= 1 × 1 × 4 = 4 units, away from obstacle', 550, RED), (S[3] + 0.3, 'check', 'ρ ≥ 1 m  →  |F_{rep}| = 0', 650, AMB)]
    for tt, lab, s, y, col in L: stepline(c, t, tt, y, lab, s, col, x=940, sz=28)
    c.text('given: katt = 1,  ρ₀ = 1 m,  η = 1', 1375, 800, 24, DIM, 'r', 'c', a_in(t, S[0] + 4, .7))


@scene('n4_dwa', 4, 'Problem 4 · Dynamic window limits', [
    "Problem four: the dynamic window. The robot moves at point five metres per second, the acceleration limit is point five metres per second squared, and the control period is point two five seconds.",
    "The velocity can change by acceleration times period: point five times point two five, which is point one two five.",
    "So the window for v is point five plus or minus point one two five, that is point three seven five to point six two five metres per second."], sfx=[('blip', 9), ('chime', 22)])
def n4(c, t, X):
    S = X.S; x0, x1, y0 = 160, 1760, 360; vmap = lambda v: x0 + (v - 0.2) / 0.6 * (x1 - x0)
    c.panel(70, 120, 1780, 500, 'VELOCITY AXIS  v  (m/s)', .88, tcol=MAG)
    c.line(x0, y0, x1, y0, DIM, 4)
    for v in (0.2, 0.3, 0.375, 0.4, 0.5, 0.6, 0.625, 0.7, 0.8): c.line(vmap(v), y0 - 10, vmap(v), y0 + 10, DIM, 2); c.text(f'{v:g}', vmap(v), y0 + 38, 22, DIM, 'r', 'c')
    a0 = a_in(t, S[0] + 3, .8); c.circle(vmap(0.5), y0, 16, GRN, a0); c.text('current v = 0.5', vmap(0.5), y0 - 56, 28, GRN, 'x', 'c', a0)
    a1 = a_in(t, S[1] + 6, .8); w1 = P(t, S[1] + 6, S[1] + 9)
    c.arrow(vmap(0.5), y0 - 110, vmap(0.5) + (vmap(0.625) - vmap(0.5)) * w1, y0 - 110, AMB, 5, a1); c.arrow(vmap(0.5), y0 - 110, vmap(0.5) - (vmap(0.5) - vmap(0.375)) * w1, y0 - 110, AMB, 5, a1); c.text('± 0.125', vmap(0.5), y0 - 150, 26, AMB, 'x', 'c', a1)
    a2 = a_in(t, S[2] + 4, .8); wv = P(t, S[2] + 4, S[2] + 7)
    c.rect(vmap(0.375), y0 - 24, (vmap(0.625) - vmap(0.375)) * wv, 48, VIO, .55 * a2, 8); c.rect(vmap(0.375), y0 - 24, (vmap(0.625) - vmap(0.375)) * wv, 48, VIO, a2, 8, th=3)
    c.text('0.375', vmap(0.375), y0 + 90, 30, VIO, 'x', 'c', a2); c.text('0.625', vmap(0.625), y0 + 90, 30, VIO, 'x', 'c', a2); c.text('V_{d} window', vmap(0.5), y0 + 130, 28, VIO, 's', 'c', a2, mth=True)
    c.panel(70, 650, 1780, 250, 'CALCULATION', .88, tcol=CYAN)
    stepline(c, t, S[0] + 3, 725, 'given', 'v = 0.5 m/s     a = 0.5 m/s²     Δt = 0.25 s', WHT, 100, 28)
    stepline(c, t, S[1] + 0.5, 785, 'Δv', 'a · Δt = 0.5 × 0.25 = 0.125 m/s', WHT, 100, 28)
    stepline(c, t, S[2] + 0.5, 845, 'window', 'v ∈ [ 0.5 − 0.125 , 0.5 + 0.125 ] = [ 0.375 , 0.625 ] m/s', GRN, 100, 28)


@scene('n5_stop', 4, 'Problem 5 · Stopping distance and protective field', [
    "Problem five: stopping distance for the protective field. The robot travels at one point five metres per second, with reaction time point two seconds and braking deceleration one metre per second squared.",
    "The formula: d stop equals v times t r, plus v squared over two a.",
    "Reaction distance: one point five times point two equals point three zero metres. Braking distance: one point five squared, which is two point two five, divided by two, equals one point one two five metres.",
    "Total: d stop equals point three plus one point one two five, which is one point four two five metres. So the protective field must reach at least about one point five metres ahead, plus a margin."], sfx=[('blip', 9), ('blip', 17), ('chime', 33)])
def n5(c, t, X):
    S = X.S; sc = 420; x0 = 240; y = 290
    c.panel(70, 120, 1780, 440, 'TOP VIEW', .88, tcol=MAG)
    c.rect(100, y + 40, 1720, 100, (40, 54, 88), .8)
    robot_td(c, x0 - 60, y + 90, 0, 1.3, ORG, True, t * 6)
    a1 = a_in(t, S[2] + 1, .8); a2 = a_in(t, S[2] + 9, .8); a3 = a_in(t, S[3] + 1.0, .8)
    w1 = 0.30 * sc * P(t, S[2] + 1, S[2] + 3); w2 = 1.125 * sc * P(t, S[2] + 9, S[2] + 12)
    c.rect(x0, y + 50, w1, 80, AMB, .6 * a1, 6); c.rect(x0, y + 50, w1, 80, AMB, a1, 6, th=3); c.text('0.30 m', x0 + 0.15 * sc, y + 20, 26, AMB, 'x', 'c', a1)
    c.rect(x0 + 0.30 * sc, y + 50, w2, 80, RED, .5 * a2, 6); c.rect(x0 + 0.30 * sc, y + 50, w2, 80, RED, a2, 6, th=3); c.text('1.125 m', x0 + 0.30 * sc + 0.56 * sc, y + 20, 26, RED, 'x', 'c', a2)
    c.text('reaction distance', x0 + 0.15 * sc + 30, y + 175, 22, AMB, 'b', 'c', a1); c.text('braking distance', x0 + 0.30 * sc + 0.56 * sc, y + 175, 22, RED, 'b', 'c', a2)
    if a3 > .02:
        e = x0 + 1.425 * sc; c.line(x0, y + 215, e, y + 215, GRN, 5, a3); c.text('d_stop = 1.425 m  →  protective field ≥ ~1.5 m + margin', (x0 + e) / 2 + 150, y + 250, 28, GRN, 'x', 'c', a3)
        c.circle(e + 220, y + 70, 22, MAG, a3); c.circle(e + 220, y + 22, 12, MAG, a3)
    c.panel(70, 580, 1780, 320, 'CALCULATION', .88, tcol=CYAN)
    stepline(c, t, S[0] + 4, 640, 'given', 'v = 1.5 m/s     t_{r} = 0.2 s     a = 1.0 m/s²', WHT, 100, 28)
    stepline(c, t, S[1] + 0.5, 695, 'formula', 'd_{stop} = v · t_{r} + v² / (2a)', WHT, 100, 28)
    stepline(c, t, S[2] + 1, 750, 'substitute', 'd_{stop} = 1.5 × 0.2  +  1.5² / (2 × 1.0)', WHT, 100, 28)
    stepline(c, t, S[2] + 9, 805, 'compute', '= 0.30 + 2.25 / 2 = 0.30 + 1.125', WHT, 100, 28)
    stepline(c, t, S[3] + 1, 860, 'answer', 'd_{stop} = 1.425 m  ≈ 1.5 m (plus a margin)', GRN, 100, 30)


# ===================== EXAM REVISION =====================
@scene('f_formula', 5, 'Exam revision · formula sheet', ["Here is the formula sheet for the examination.",
       "Log-odds and the occupancy update. The SLAM posterior. Dijkstra relaxation, and A star: f equals g plus h, admissible when h never overestimates.",
       "The potential field equations, the repulsive force, the DWA objective over Vs intersect Va intersect Vd, and the stopping distance."], sfx=[('chime', 1.0), ('blip', 5), ('blip', 17)])
def f_formula(c, t, X):
    S = X.S
    rows = [('Log-odds', 'l = ln( p / (1 − p) )      p = 1 − 1 / (1 + e^{l})'), ('Occupancy update', 'l_{t} = l_{t−1} + l_{inv} − l_{0}'), ('SLAM posterior', 'p( x_{1:t} , m | z_{1:t} , u_{1:t} )'),
            ('Dijkstra relaxation', 'd(v) = min( d(v), d(u) + w(u,v) )'), ('A*', 'f(n) = g(n) + h(n);  admissible if h(n) ≤ true remaining cost'), ('Potential field', 'U = U_{att} + U_{rep};  F = −∇U;  F_{att} = −k_{att}(q − q_{goal})'),
            ('Repulsive force', '|F_{rep}| = η (1/ρ − 1/ρ_{0}) (1/ρ²)  for ρ ≤ ρ_{0}, else 0'), ('DWA', 'G(v, ω) = α·heading + β·dist + γ·vel  over  V_{s} ∩ V_{a} ∩ V_{d}'), ('Stopping distance', 'd_{stop} = v · t_{r} + v² / (2a)')]
    tt = [S[0] + 1, S[1] + 0.5, S[1] + 3.5, S[1] + 6.5, S[1] + 9.5, S[2] + 0.5, S[2] + 3.5, S[2] + 6.5, S[2] + 10]
    for i, (nm, f) in enumerate(rows):
        a = a_in(t, tt[i], .6); y = 140 + i * 86
        c.rect(110, y, 1700, 74, C['panel'], .95 * a, 14); c.rect(110, y, 1700, 74, VIO, a, 14, th=2); c.text(nm, 140, y + 37, 24, VIO, 'b', 'l', a); c.eq(f, 520, y + 37, 28, WHT, 'l', a)


@scene('f_end', 5, 'Exam answers and conclusion', ["For any written answer, four moves earn most of the marks. One, define the term precisely. Two, draw a neat labelled diagram. Three, write the governing equation or the steps. Four, finish with one sentence on what the idea gives the robot.",
       "For numerical problems, list the given values with units, write the formula, substitute, compute, and sanity-check the answer in one line.",
       "Unit Two is one story. A robot builds a map, plans a route and avoids obstacles, and a navigation architecture organises everything into a working system. When you can redraw each figure from memory and explain every arrow, you understand the topic. Good luck with your examination."],
       sfx=[('scan', 2, 50), ('motor', 2, 50), ('chime', 52)])
def f_end(c, t, X):
    S = X.S; st = X.st; iso = Iso(1280, 260, 26); fr = Lr(t, 0.5, X.T - 2); pose, scan = explore_state(st, fr)
    beams = []
    if scan:
        p, (angs, rr, hit) = scan; beams = [(p[0], p[1], p[0] + rr[i] * math.cos(angs[i]), p[1] + rr[i] * math.sin(angs[i]), hit[i]) for i in range(0, len(angs), 2)]
    draw_iso_world(c, iso, wd.grid_tex(st['grid'].L), [(pose[0], pose[1], pose[2], ORG)], beams)
    c.rect(0, 90, 1010, 800, C['bg'], .6)
    for i, (n, d, col) in enumerate((('DEFINE', 'the term precisely', CYAN), ('DRAW', 'a neat, labelled diagram', AMB), ('WRITE', 'the governing equation or steps', GRN), ('FINISH', 'with one sentence on what it gives the robot', MAG))):
        a = a_in(t, S[0] + 2.0 + i * 4.2, .7); y = 130 + i * 110; c.rect(60, y, 900, 92, C['panel'], .95 * a, 16); c.rect(60, y, 900, 92, col, a, 16, th=3)
        c.text(str(i + 1), 105, y + 46, 46, col, 'x', 'c', a); c.text(n, 165, y + 30, 28, col, 'x', 'l', a); c.text(d, 165, y + 64, 24, WHT, 'r', 'l', a)
    b = a_in(t, S[1] + 0.5, .8)
    c.rect(60, 590, 900, 150, C['panel'], .95 * b, 16); c.rect(60, 590, 900, 150, VIO, b, 16, th=3)
    c.text('NUMERICAL PROBLEMS', 90, 625, 26, VIO, 'x', 'l', b); c.para('given values (units) → formula → substitute → compute → sanity-check', 90, 655, 840, 25, WHT, 'r', 1.25, b)
    d = a_in(t, S[2] + 1.0, 1.0)
    c.text('MAP  →  PLAN  →  NAVIGATE', 480, 810, 44, WHT, 'x', 'c', d); c.text('Good luck with your examination!', 480, 862, 30, AMB, 'b', 'c', a_in(t, S[2] + 22, 1.0))
