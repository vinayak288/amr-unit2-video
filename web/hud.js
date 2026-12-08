// Crisp KaTeX Math & Animated SVG Engineering Diagrams matching 26EARE301 PDF Figures

export function tex(formula, displayMode = false) {
  if (typeof window.katex === 'undefined') return formula;
  return window.katex.renderToString(formula, {
    throwOnError: false,
    displayMode,
  });
}

export function clamp(v, lo = 0, hi = 1) {
  return Math.max(lo, Math.min(hi, v));
}

export function fadeStyle(p, dy = 14) {
  const c = clamp(p, 0, 1);
  const e = 1 - Math.pow(1 - c, 3);
  return `opacity:${e.toFixed(3)};transform:translateY(${((1 - e) * dy).toFixed(1)}px);`;
}

export function topBarHTML(scene, sceneLocalT) {
  const chLabel =
    scene.chapter === 1
      ? 'CHAPTER 1'
      : scene.chapter === 2
      ? 'CHAPTER 2'
      : scene.chapter === 3
      ? 'CHAPTER 3'
      : 'EXAM REVISION';
  const pct = clamp(sceneLocalT / Math.max(0.01, scene.duration), 0, 1) * 100;
  return `
    <div class="top-bar">
      <div class="top-left">
        <span class="ch-badge">${chLabel}</span>
        <span class="sec-tag">${scene.section}</span>
        <span class="scene-title">${scene.title}</span>
      </div>
      <div class="top-right">
        <div style="width:140px;height:6px;background:rgba(148,163,184,0.2);border-radius:4px;overflow:hidden;">
          <div style="width:${pct.toFixed(1)}%;height:100%;background:linear-gradient(90deg,#0ea5e9,#38bdf8);"></div>
        </div>
        <span class="course-pill">26EARE301 · AMR UNIT II</span>
      </div>
    </div>
  `;
}

// PDF Figure 2: Inverse Sensor Model for one LiDAR beam
export function svgInverseSensorModel(beamFrac) {
  const cols = 11, rows = 6, cw = 52, ch = 36, ox = 34, oy = 32;
  const rx = ox + 1.2 * cw, ry = oy + 4.3 * ch;
  const tx = ox + 7.5 * cw, ty = oy + 2.2 * ch;
  const bx = rx + (tx - rx) * clamp(beamFrac, 0, 1);
  const by = ry + (ty - ry) * clamp(beamFrac, 0, 1);

  let cells = '';
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const cx = ox + c * cw, cy = oy + r * ch;
      let fill = '#475569'; // grey unknown p=0.5
      // Cells along ray path
      const px = cx + cw * 0.5, py = cy + ch * 0.5;
      const dx = tx - rx, dy = ty - ry;
      const len2 = dx * dx + dy * dy;
      const u = ((px - rx) * dx + (py - ry) * dy) / len2;
      const dist = Math.abs((px - rx) * dy - (py - ry) * dx) / Math.sqrt(len2);
      if (c === 7 && r === 2) {
        fill = beamFrac > 0.85 ? '#ef4444' : '#334155'; // hit cell
      } else if (u > 0.02 && u < 0.96 && dist < 24 && u <= beamFrac) {
        fill = '#e2e8f0'; // free cell
      }
      cells += `<rect x="${cx}" y="${cy}" width="${cw - 2}" height="${ch - 2}" rx="4" fill="${fill}" opacity="0.88" stroke="#1e293b" stroke-width="1"/>`;
    }
  }
  return `
  <svg viewBox="0 0 640 280" width="100%" style="background:#0b1322;border-radius:14px;border:1px solid rgba(56,189,248,0.3);">
    ${cells}
    <!-- Obstacle wall segment -->
    <rect x="${ox + 7 * cw + 14}" y="${oy + 1.4 * ch}" width="22" height="84" rx="4" fill="#0f172a" stroke="#f87171" stroke-width="2.5"/>
    <!-- LiDAR Beam -->
    <line x1="${rx}" y1="${ry}" x2="${bx}" y2="${by}" stroke="#00f0ff" stroke-width="4" stroke-linecap="round"/>
    <circle cx="${rx}" cy="${ry}" r="14" fill="#f59e0b" stroke="#fff" stroke-width="2.5"/>
    <text x="${rx}" y="${ry + 30}" fill="#fcd34d" font-size="13" font-weight="700" text-anchor="middle">LiDAR</text>
    ${beamFrac > 0.85 ? `<circle cx="${tx}" cy="${ty}" r="7" fill="#ef4444" stroke="#fff" stroke-width="2"/>` : ''}
    <text x="235" y="180" fill="#0284c7" font-size="14" font-weight="800" transform="rotate(-18 235 180)">beam passes → FREE (lower p)</text>
    <text x="622" y="24" fill="#fca5a5" font-size="14" font-weight="800" text-anchor="end">beam ends → OCCUPIED (raise p)</text>
    <text x="622" y="262" fill="#94a3b8" font-size="13" font-weight="700" text-anchor="end">grey = unknown (p = 0.5)</text>
  </svg>`;
}

// PDF Figure 3: Log-odds curve + 3-reading bar chart
export function svgLogOdds(stepIdx) {
  // Curve points p in [0.02..0.98] -> l = ln(p/(1-p))
  let pts = '';
  for (let i = 0; i <= 48; i++) {
    const p = 0.02 + (i / 48) * 0.96;
    const l = Math.log(p / (1 - p));
    const x = 45 + p * 230;
    const y = 135 - (l / 4.2) * 98;
    pts += `${i === 0 ? 'M' : 'L'}${x.toFixed(1)},${y.toFixed(1)} `;
  }
  const bars = [
    { label: 'start', p: 0.50, l: '0.00', col: '#64748b' },
    { label: 'hit', p: 0.80, l: '1.39', col: '#ef4444' },
    { label: 'miss', p: 0.63, l: '0.54', col: '#38bdf8' },
    { label: 'hit', p: 0.87, l: '1.93', col: '#dc2626' },
  ];
  const curBar = bars[clamp(Math.floor(stepIdx), 0, 3)];
  const lCur = Math.log(curBar.p / (1 - curBar.p));
  const dotX = 45 + curBar.p * 230;
  const dotY = 135 - (lCur / 4.2) * 98;

  let barSvg = '';
  bars.forEach((b, i) => {
    const show = i <= stepIdx;
    const bx = 365 + i * 74;
    const bh = show ? b.p * 165 : 0;
    const by = 225 - bh;
    barSvg += `
      <rect x="${bx}" y="${by}" width="50" height="${bh}" rx="6" fill="${b.col}" opacity="${show ? 0.92 : 0.15}"/>
      <text x="${bx + 25}" y="246" fill="#cbd5e1" font-size="14" font-weight="700" text-anchor="middle">${b.label}</text>
      ${show ? `<text x="${bx + 25}" y="${by - 22}" fill="#ffffff" font-size="13" font-weight="800" text-anchor="middle">p=${b.p.toFixed(2)}</text>
      <text x="${bx + 25}" y="${by - 7}" fill="#93c5fd" font-size="12" font-weight="700" text-anchor="middle">l=${b.l}</text>` : ''}
    `;
  });

  return `
  <svg viewBox="0 0 680 265" width="100%" style="background:#0b1322;border-radius:14px;border:1px solid rgba(56,189,248,0.3);">
    <!-- Left plot: p vs l -->
    <text x="160" y="24" fill="#38bdf8" font-size="14" font-weight="800" text-anchor="middle">(a) p ↔ l : 0.5 maps to 0</text>
    <line x1="45" y1="135" x2="285" y2="135" stroke="#475569" stroke-dasharray="4 4"/>
    <line x1="160" y1="36" x2="160" y2="234" stroke="#475569" stroke-dasharray="4 4"/>
    <path d="${pts}" fill="none" stroke="#38bdf8" stroke-width="3.5"/>
    <circle cx="${dotX}" cy="${dotY}" r="7" fill="#fbbf24" stroke="#fff" stroke-width="2"/>
    <text x="160" y="252" fill="#94a3b8" font-size="12" text-anchor="middle">probability p</text>
    <!-- Right plot: bar chart -->
    <text x="505" y="24" fill="#38bdf8" font-size="14" font-weight="800" text-anchor="middle">(b) One cell, three readings</text>
    <line x1="345" y1="142.5" x2="655" y2="142.5" stroke="#64748b" stroke-dasharray="5 4"/>
    <line x1="345" y1="225" x2="655" y2="225" stroke="#94a3b8" stroke-width="1.5"/>
    ${barSvg}
  </svg>`;
}

// PDF Figure 4: GraphSLAM Spring View
export function svgGraphSlam(t) {
  const wobble = Math.sin(t * 2.5) * 3;
  const poses = [
    { id: 'x0', x: 75, y: 175 },
    { id: 'x1', x: 195, y: 162 + wobble * 0.4 },
    { id: 'x2', x: 325, y: 180 - wobble * 0.5 },
    { id: 'x3', x: 455, y: 155 + wobble * 0.4 },
    { id: 'x4', x: 585, y: 175 },
  ];
  const lms = [
    { id: 'm1', x: 145, y: 62 },
    { id: 'm2', x: 385, y: 58 },
    { id: 'm3', x: 530, y: 66 },
  ];
  const obs = [[0,0],[1,0],[2,1],[3,1],[3,2],[4,2]];
  let edges = '';
  for (let i = 0; i < poses.length - 1; i++) {
    const a = poses[i], b = poses[i + 1];
    edges += `<line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" stroke="#38bdf8" stroke-width="4"/>`;
    edges += `<text x="${(a.x+b.x)/2}" y="${(a.y+b.y)/2 + 22}" fill="#7dd3fc" font-size="14" font-weight="700" text-anchor="middle">u${i+1}</text>`;
  }
  obs.forEach(([pi, li]) => {
    const a = poses[pi], b = lms[li];
    edges += `<line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" stroke="#22c55e" stroke-width="2.5" stroke-dasharray="6 5"/>`;
  });
  let nodes = '';
  poses.forEach((p) => {
    nodes += `<circle cx="${p.x}" cy="${p.y}" r="22" fill="#0f172a" stroke="#38bdf8" stroke-width="3"/>
              <text x="${p.x}" y="${p.y + 5}" fill="#fff" font-size="16" font-weight="800" text-anchor="middle">${p.id}</text>`;
  });
  lms.forEach((m) => {
    nodes += `<rect x="${m.x - 22}" y="${m.y - 18}" width="44" height="36" rx="6" fill="#451a03" stroke="#f59e0b" stroke-width="3"/>
              <text x="${m.x}" y="${m.y + 5}" fill="#fef3c7" font-size="16" font-weight="800" text-anchor="middle">${m.id}</text>`;
  });
  return `
  <svg viewBox="0 0 660 225" width="100%" style="background:#0b1322;border-radius:14px;border:1px solid rgba(56,189,248,0.3);">
    <text x="330" y="24" fill="#94a3b8" font-size="13" font-weight="700" text-anchor="middle">○ robot poses   □ landmarks   ── odometry (u)   -- observation (z)</text>
    ${edges}${nodes}
  </svg>`;
}

// PDF Figure 5: Planning Hierarchy
export function svgPlanningHierarchy(t) {
  const pulse = (t * 0.7) % 1;
  const px = 40 + pulse * 620;
  return `
  <svg viewBox="0 0 720 170" width="100%" style="background:#0b1322;border-radius:14px;border:1px solid rgba(56,189,248,0.35);">
    <defs><marker id="arr" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="#38bdf8"/></marker></defs>
    <!-- Arrows -->
    <line x1="126" y1="70" x2="176" y2="70" stroke="#38bdf8" stroke-width="3" marker-end="url(#arr)"/>
    <line x1="330" y1="70" x2="386" y2="70" stroke="#38bdf8" stroke-width="3" marker-end="url(#arr)"/>
    <line x1="538" y1="70" x2="588" y2="70" stroke="#38bdf8" stroke-width="3" marker-end="url(#arr)"/>
    <text x="358" y="60" fill="#7dd3fc" font-size="13" font-weight="700" text-anchor="middle">path</text>
    <text x="563" y="60" fill="#7dd3fc" font-size="13" font-weight="700" text-anchor="middle">cmd</text>
    <!-- Boxes -->
    <rect x="20" y="34" width="106" height="72" rx="10" fill="#1e293b" stroke="#64748b" stroke-width="2"/>
    <text x="73" y="65" fill="#fff" font-size="16" font-weight="800" text-anchor="middle">Map +</text>
    <text x="73" y="88" fill="#38bdf8" font-size="16" font-weight="800" text-anchor="middle">Goal</text>

    <rect x="178" y="28" width="152" height="84" rx="10" fill="#0c2542" stroke="#38bdf8" stroke-width="2.5"/>
    <text x="254" y="56" fill="#fff" font-size="15" font-weight="800" text-anchor="middle">Global planner</text>
    <text x="254" y="77" fill="#bae6fd" font-size="13" text-anchor="middle">(Dijkstra / A*)</text>
    <text x="254" y="98" fill="#fbbf24" font-size="14" font-weight="800" text-anchor="middle">~1 Hz</text>

    <rect x="388" y="28" width="150" height="84" rx="10" fill="#06332f" stroke="#10b981" stroke-width="2.5"/>
    <text x="463" y="56" fill="#fff" font-size="15" font-weight="800" text-anchor="middle">Local planner</text>
    <text x="463" y="77" fill="#a7f3d0" font-size="13" text-anchor="middle">(DWA / Pot. field)</text>
    <text x="463" y="98" fill="#34d399" font-size="14" font-weight="800" text-anchor="middle">~10–20 Hz</text>

    <rect x="590" y="34" width="112" height="72" rx="10" fill="#2e1b08" stroke="#f59e0b" stroke-width="2.5"/>
    <text x="646" y="58" fill="#fff" font-size="15" font-weight="800" text-anchor="middle">Controller</text>
    <text x="646" y="78" fill="#fde68a" font-size="13" text-anchor="middle">(v, ω) → Motors</text>
    <text x="646" y="96" fill="#fbbf24" font-size="13" font-weight="800" text-anchor="middle">~50 Hz</text>

    <circle cx="${px}" cy="70" r="5" fill="#00f0ff"/>
    <text x="360" y="148" fill="#94a3b8" font-size="13" font-weight="700" text-anchor="middle">LiDAR / costmap feed both planners — local layer reacts to unmapped obstacles</text>
  </svg>`;
}

// PDF Figure 6: Dijkstra Worked Example Graph & Step Table
export function svgDijkstraGraph(step) {
  // step 0: Init, 1: S(0), 2: Q(1), 3: P(3), 4: R(4), 5: G(7)
  const nodes = {
    S: { x: 70, y: 120 },
    P: { x: 220, y: 46 },
    Q: { x: 220, y: 194 },
    R: { x: 390, y: 46 },
    G: { x: 550, y: 120 },
  };
  const edges = [
    ['S', 'P', 4, false],
    ['S', 'Q', 1, true],
    ['Q', 'P', 2, true],
    ['Q', 'R', 5, false],
    ['Q', 'G', 8, false],
    ['P', 'R', 1, true],
    ['R', 'G', 3, true],
  ];
  const expandedOrder = ['', 'S', 'Q', 'P', 'R', 'G'];
  const expandedSet = new Set(expandedOrder.slice(1, step + 1));
  const curNode = expandedOrder[step] || '';
  const costs = [
    { S: '0', P: '∞', Q: '∞', R: '∞', G: '∞' },
    { S: '0', P: '4', Q: '1', R: '∞', G: '∞' },
    { S: '0', P: '3', Q: '1', R: '6', G: '9' },
    { S: '0', P: '3', Q: '1', R: '4', G: '9' },
    { S: '0', P: '3', Q: '1', R: '4', G: '7' },
    { S: '0', P: '3', Q: '1', R: '4', G: '7' },
  ][clamp(Math.floor(step), 0, 5)];

  let esvg = '';
  edges.forEach(([u, v, w, inPath]) => {
    const a = nodes[u], b = nodes[v];
    const lit = step >= 5 && inPath;
    const col = lit ? '#10b981' : '#475569';
    esvg += `<line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" stroke="${col}" stroke-width="${lit ? 6 : 3}"/>`;
    const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
    esvg += `<circle cx="${mx}" cy="${my}" r="13" fill="#0f172a" stroke="${col}" stroke-width="1.5"/>
             <text x="${mx}" y="${my + 5}" fill="${lit ? '#34d399' : '#cbd5e1'}" font-size="14" font-weight="800" text-anchor="middle">${w}</text>`;
  });

  let nsvg = '';
  Object.entries(nodes).forEach(([k, p]) => {
    const exp = expandedSet.has(k);
    const cur = curNode === k;
    const stroke = cur ? '#fbbf24' : exp ? '#10b981' : '#38bdf8';
    const fill = cur ? '#451a03' : exp ? '#064e3b' : '#0f172a';
    nsvg += `<circle cx="${p.x}" cy="${p.y}" r="25" fill="${fill}" stroke="${stroke}" stroke-width="${cur ? 4 : 3}"/>
             <text x="${p.x}" y="${p.y + 5}" fill="#ffffff" font-size="18" font-weight="900" text-anchor="middle">${k}</text>
             <rect x="${p.x - 19}" y="${p.y + 27}" width="38" height="22" rx="6" fill="#1e293b" stroke="${stroke}" stroke-width="1"/>
             <text x="${p.x}" y="${p.y + 43}" fill="#fbbf24" font-size="14" font-weight="800" text-anchor="middle">${costs[k]}</text>`;
  });

  return `<svg viewBox="0 0 620 250" width="100%" style="background:#0b1322;border-radius:14px;border:1px solid rgba(56,189,248,0.3);">
    ${esvg}${nsvg}
  </svg>`;
}

// PDF Figure 7: Dijkstra 277 cells vs A* 119 cells
export function svgAstarCompare(p) {
  const cols = 20, rows = 14, cw = 15, ch = 15;
  function renderGrid(ox, oy, isAstar) {
    let s = '';
    const goalX = 16, goalY = 7, startX = 3, startY = 7;
    // Collect cells sorted by search distance
    const list = [];
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        if (c === 9 && r >= 2 && r <= 11) continue; // obstacle bar
        const g = Math.hypot(c - startX, r - startY) + (c > 9 ? 5 : 0);
        const h = isAstar ? Math.hypot(c - goalX, r - goalY) * 1.15 : 0;
        list.push({ c, r, score: g + h });
      }
    }
    list.sort((a, b) => a.score - b.score);
    const maxShow = isAstar ? Math.floor(p * 119) : Math.floor(p * 240);
    const expanded = new Set(list.slice(0, maxShow).map((x) => `${x.c},${x.r}`));

    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const isWall = c === 9 && r >= 2 && r <= 11;
        const exp = expanded.has(`${c},${r}`);
        const fill = isWall ? '#020617' : exp ? (isAstar ? '#0ea5e9' : '#3b82f6') : '#1e293b';
        s += `<rect x="${ox + c * cw}" y="${oy + r * ch}" width="${cw - 1}" height="${ch - 1}" fill="${fill}" opacity="${isWall ? 1 : exp ? 0.8 : 0.45}"/>`;
      }
    }
    // Optimal path around top of wall
    if (p > 0.85) {
      const pathPts = `${ox + 3.5*cw},${oy + 7.5*ch} ${ox + 7.5*cw},${oy + 1.5*ch} ${ox + 10.5*cw},${oy + 1.5*ch} ${ox + 16.5*cw},${oy + 7.5*ch}`;
      s += `<polyline points="${pathPts}" fill="none" stroke="#10b981" stroke-width="4" stroke-linejoin="round"/>`;
    }
    s += `<circle cx="${ox + 3.5*cw}" cy="${oy + 7.5*ch}" r="6" fill="#22c55e" stroke="#fff" stroke-width="1.5"/>`;
    s += `<circle cx="${ox + 16.5*cw}" cy="${oy + 7.5*ch}" r="7" fill="#f59e0b" stroke="#fff" stroke-width="1.5"/>`;
    return s;
  }
  return `
  <svg viewBox="0 0 680 265" width="100%" style="background:#0b1322;border-radius:14px;border:1px solid rgba(56,189,248,0.3);">
    <text x="170" y="24" fill="#93c5fd" font-size="16" font-weight="800" text-anchor="middle">Dijkstra: 277 cells expanded</text>
    <text x="510" y="24" fill="#38bdf8" font-size="16" font-weight="800" text-anchor="middle">A* (Euclidean h): 119 cells expanded</text>
    ${renderGrid(20, 38, false)}
    ${renderGrid(360, 38, true)}
  </svg>`;
}

// PDF Figure 11: DWA Velocity Space
export function svgDWA(p) {
  return `
  <svg viewBox="0 0 560 280" width="100%" style="background:#0b1322;border-radius:14px;border:1px solid rgba(56,189,248,0.3);">
    <text x="295" y="22" fill="#38bdf8" font-size="14" font-weight="800" text-anchor="middle">Search space = Vs ∩ Va ∩ Vd</text>
    <!-- Vs outer box -->
    <rect x="90" y="36" width="420" height="205" rx="8" fill="rgba(56,189,248,0.08)" stroke="#64748b" stroke-width="2"/>
    <text x="300" y="56" fill="#94a3b8" font-size="13" font-weight="700" text-anchor="middle">Vs: robot velocity limits</text>
    <!-- Va violated zone -->
    <rect x="375" y="170" width="128" height="64" rx="6" fill="rgba(239,68,68,0.32)" stroke="#ef4444" stroke-width="1.5"/>
    <text x="439" y="206" fill="#fca5a5" font-size="13" font-weight="800" text-anchor="middle">Va violated</text>
    <!-- Vd dynamic window -->
    <rect x="200" y="96" width="110" height="90" rx="6" fill="rgba(16,185,129,0.22)" stroke="#10b981" stroke-width="2.5"/>
    <text x="255" y="88" fill="#34d399" font-size="14" font-weight="800" text-anchor="middle">Vd (reachable)</text>
    <!-- Candidate samples -->
    ${[0,1,2,3].map(i => [0,1,2].map(j => {
      const cx = 216 + i * 26, cy = 114 + j * 27;
      const best = i === 2 && j === 0 && p > 0.45;
      return `<circle cx="${cx}" cy="${cy}" r="${best ? 6 : 3.5}" fill="${best ? '#fbbf24' : '#cbd5e1'}"/>`;
    }).join('')).join('')}
    <circle cx="255" cy="141" r="7" fill="#22c55e" stroke="#fff" stroke-width="2"/>
    <text x="318" y="146" fill="#34d399" font-size="12" font-weight="700">current (v, ω)</text>
    <text x="300" y="264" fill="#cbd5e1" font-size="13" font-weight="700" text-anchor="middle">linear velocity v (m/s)</text>
    <text x="28" y="142" fill="#cbd5e1" font-size="13" font-weight="700" text-anchor="middle" transform="rotate(-90 28 142)">angular velocity ω (rad/s)</text>
  </svg>`;
}

// PDF Figure 12: Costmap 4 Layers
export function svgCostmaps(p) {
  const titles = ['Static layer', 'Obstacle layer', 'Inflation layer', 'Master costmap'];
  let out = '';
  for (let i = 0; i < 4; i++) {
    const show = p >= i * 0.22;
    const ox = 16 + i * 168, oy = 46;
    out += `<g opacity="${show ? 1 : 0.18}">
      <text x="${ox + 70}" y="28" fill="#38bdf8" font-size="14" font-weight="800" text-anchor="middle">${titles[i]}</text>
      <rect x="${ox}" y="${oy}" width="140" height="140" rx="8" fill="#0f172a" stroke="#475569" stroke-width="2"/>`;
    if (i === 0 || i >= 2) {
      // Wall bar
      if (i >= 2) out += `<rect x="${ox + 18}" y="${oy + 12}" width="44" height="116" rx="14" fill="rgba(245,158,11,0.35)"/>`;
      out += `<rect x="${ox + 32}" y="${oy + 24}" width="16" height="92" fill="#ef4444"/>`;
    }
    if (i === 1 || i >= 2) {
      if (i >= 2) out += `<circle cx="${ox + 102}" cy="${oy + 98}" r="28" fill="rgba(245,158,11,0.45)"/>`;
      out += `<rect x="${ox + 92}" y="${oy + 88}" width="20" height="20" fill="${i === 1 ? '#f87171' : '#ef4444'}"/>`;
    }
    out += `</g>`;
  }
  return `<svg viewBox="0 0 688 205" width="100%" style="background:#0b1322;border-radius:14px;border:1px solid rgba(56,189,248,0.3);">${out}</svg>`;
}

// PDF Figure 13: 3 Navigation Architectures
export function svgArchitectures(t, mode = 'all') {
  const pulse = (t * 0.8) % 1;
  return `
  <svg viewBox="0 0 680 310" width="100%" style="background:#0b1322;border-radius:14px;border:1px solid rgba(56,189,248,0.3);">
    <defs><marker id="ar2" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 Z" fill="#38bdf8"/></marker></defs>
    <!-- (a) Reactive -->
    <text x="20" y="24" fill="#fbbf24" font-size="14" font-weight="800">(a) Reactive (sense → act)</text>
    <rect x="90" y="34" width="110" height="36" rx="7" fill="#1e293b" stroke="#38bdf8" stroke-width="2"/>
    <text x="145" y="57" fill="#fff" font-size="14" font-weight="700" text-anchor="middle">SENSE</text>
    <line x1="202" y1="52" x2="430" y2="52" stroke="#38bdf8" stroke-width="2.5" marker-end="url(#ar2)"/>
    <text x="316" y="45" fill="#94a3b8" font-size="12" text-anchor="middle">direct rule: "obstacle near → turn"</text>
    <rect x="434" y="34" width="110" height="36" rx="7" fill="#1e293b" stroke="#10b981" stroke-width="2"/>
    <text x="489" y="57" fill="#fff" font-size="14" font-weight="700" text-anchor="middle">ACT</text>

    <!-- (b) Deliberative -->
    <text x="20" y="106" fill="#fbbf24" font-size="14" font-weight="800">(b) Deliberative (sense → model → plan → act)</text>
    ${[['SENSE',40,'#38bdf8'],['MODEL (map)',196,'#a855f7'],['PLAN',352,'#38bdf8'],['ACT',508,'#10b981']].map(([lbl,x,c],i)=>`
      <rect x="${x}" y="118" width="124" height="38" rx="7" fill="#1e293b" stroke="${c}" stroke-width="2"/>
      <text x="${x+62}" y="142" fill="#fff" font-size="13" font-weight="700" text-anchor="middle">${lbl}</text>
      ${i < 3 ? `<line x1="${x+126}" y1="137" x2="${x+152}" y2="137" stroke="#38bdf8" stroke-width="2.5" marker-end="url(#ar2)"/>` : ''}
    `).join('')}

    <!-- (c) Hybrid -->
    <text x="20" y="192" fill="#34d399" font-size="14" font-weight="800">(c) Hybrid (three layers — Industrial AMR standard)</text>
    <rect x="30" y="218" width="106" height="58" rx="9" fill="#2e1b08" stroke="#f59e0b" stroke-width="2.5"/>
    <text x="83" y="252" fill="#fff" font-size="15" font-weight="800" text-anchor="middle">SENSE</text>
    <rect x="544" y="218" width="106" height="58" rx="9" fill="#064e3b" stroke="#10b981" stroke-width="2.5"/>
    <text x="597" y="252" fill="#fff" font-size="15" font-weight="800" text-anchor="middle">ACT</text>

    <rect x="176" y="194" width="328" height="28" rx="6" fill="#0c2542" stroke="#38bdf8" stroke-width="2"/>
    <text x="340" y="213" fill="#e0f2fe" font-size="13" font-weight="700" text-anchor="middle">Deliberative layer: map + global plan (slow)</text>
    <rect x="176" y="232" width="328" height="30" rx="6" fill="#2e1065" stroke="#c084fc" stroke-width="2"/>
    <text x="340" y="252" fill="#f3e8ff" font-size="13" font-weight="800" text-anchor="middle">Executive: sequences tasks, handles recovery</text>
    <rect x="176" y="272" width="328" height="28" rx="6" fill="#06332f" stroke="#10b981" stroke-width="2"/>
    <text x="340" y="291" fill="#d1fae5" font-size="13" font-weight="700" text-anchor="middle">Reactive layer: obstacle avoidance (fast)</text>

    <line x1="138" y1="232" x2="174" y2="208" stroke="#38bdf8" stroke-width="2"/>
    <line x1="138" y1="262" x2="174" y2="286" stroke="#10b981" stroke-width="2.5"/>
    <line x1="506" y1="208" x2="542" y2="232" stroke="#38bdf8" stroke-width="2"/>
    <line x1="506" y1="286" x2="542" y2="262" stroke="#10b981" stroke-width="2.5"/>
    <circle cx="${176 + pulse * 328}" cy="286" r="4.5" fill="#34d399"/>
  </svg>`;
}

// PDF Figure 14: Pick-and-Drop FSM with Recovery
export function svgFSM(activeIdx) {
  const states = [
    { lbl: 'IDLE', x: 64 },
    { lbl: 'GO TO PICK', x: 190 },
    { lbl: 'LOAD', x: 316 },
    { lbl: 'GO TO DROP', x: 442 },
    { lbl: 'UNLOAD', x: 568 },
  ];
  // activeIdx: 0..4 normal states, 5 = RECOVERY
  let out = '';
  for (let i = 0; i < 4; i++) {
    out += `<line x1="${states[i].x + 48}" y1="68" x2="${states[i + 1].x - 48}" y2="68" stroke="#38bdf8" stroke-width="3" marker-end="url(#ar3)"/>`;
  }
  out += `<path d="M568,42 Q316,0 64,42" fill="none" stroke="#64748b" stroke-width="2" stroke-dasharray="5 4" marker-end="url(#ar3)"/>`;
  // Recovery arcs
  const rec = activeIdx === 5;
  out += `<path d="M190,94 Q250,156 316,156" fill="none" stroke="${rec ? '#ef4444' : '#f87171'}" stroke-width="${rec ? 3.5 : 2}"/>`;
  out += `<path d="M442,94 Q382,156 316,156" fill="none" stroke="${rec ? '#ef4444' : '#f87171'}" stroke-width="${rec ? 3.5 : 2}"/>`;

  states.forEach((s, i) => {
    const act = i === activeIdx;
    out += `<rect x="${s.x - 46}" y="44" width="92" height="48" rx="9" fill="${act ? '#0369a1' : '#1e293b'}" stroke="${act ? '#00f0ff' : '#38bdf8'}" stroke-width="${act ? 3.5 : 2}"/>
            <text x="${s.x}" y="73" fill="#fff" font-size="13" font-weight="800" text-anchor="middle">${s.lbl}</text>`;
  });
  out += `<rect x="195" y="136" width="242" height="40" rx="10" fill="${rec ? '#7f1d1d' : '#1f1215'}" stroke="#ef4444" stroke-width="${rec ? 3.5 : 2}"/>
          <text x="316" y="161" fill="#fecaca" font-size="14" font-weight="800" text-anchor="middle">RECOVERY (blocked / low battery)</text>`;

  return `<svg viewBox="0 0 632 195" width="100%" style="background:#0b1322;border-radius:14px;border:1px solid rgba(56,189,248,0.3);">
    <defs><marker id="ar3" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 Z" fill="#38bdf8"/></marker></defs>
    ${out}
  </svg>`;
}

// PDF Figure 15: Fleet Management & VDA 5050
export function svgFleetManager(t) {
  const pulse = (t * 0.9) % 1;
  return `
  <svg viewBox="0 0 680 220" width="100%" style="background:#0b1322;border-radius:14px;border:1px solid rgba(56,189,248,0.3);">
    <defs><marker id="ar4" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 Z" fill="#38bdf8"/></marker></defs>
    <rect x="24" y="28" width="150" height="58" rx="9" fill="#451a03" stroke="#f59e0b" stroke-width="2"/>
    <text x="99" y="53" fill="#fef3c7" font-size="15" font-weight="800" text-anchor="middle">WMS / MES</text>
    <text x="99" y="73" fill="#fcd34d" font-size="13" text-anchor="middle">(orders & missions)</text>

    <rect x="230" y="22" width="220" height="70" rx="10" fill="#0c2542" stroke="#38bdf8" stroke-width="2.5"/>
    <text x="340" y="49" fill="#fff" font-size="16" font-weight="800" text-anchor="middle">Fleet Manager</text>
    <text x="340" y="71" fill="#7dd3fc" font-size="12.5" font-weight="700" text-anchor="middle">task · traffic · charging · VDA 5050</text>

    <rect x="506" y="28" width="150" height="58" rx="9" fill="#064e3b" stroke="#10b981" stroke-width="2"/>
    <text x="581" y="53" fill="#ecfdf5" font-size="15" font-weight="800" text-anchor="middle">Chargers /</text>
    <text x="581" y="73" fill="#6ee7b7" font-size="13" text-anchor="middle">doors / lifts</text>

    <line x1="176" y1="57" x2="226" y2="57" stroke="#f59e0b" stroke-width="2.5" marker-end="url(#ar4)"/>
    <line x1="452" y1="57" x2="502" y2="57" stroke="#10b981" stroke-width="2.5" marker-end="url(#ar4)"/>

    ${[0,1,2].map(i => {
      const rx = 140 + i * 200;
      return `
        <line x1="340" y1="94" x2="${rx}" y2="142" stroke="#38bdf8" stroke-width="2.2"/>
        <circle cx="${lerpNum(340, rx, pulse)}" cy="${lerpNum(94, 142, pulse)}" r="4" fill="#00f0ff"/>
        <rect x="${rx - 74}" y="144" width="148" height="56" rx="9" fill="#1e293b" stroke="#38bdf8" stroke-width="2"/>
        <text x="${rx}" y="168" fill="#fff" font-size="15" font-weight="800" text-anchor="middle">AMR ${i+1}</text>
        <text x="${rx}" y="188" fill="#94a3b8" font-size="12" text-anchor="middle">nav stack (VDA 5050)</text>
      `;
    }).join('')}
  </svg>`;
}
function lerpNum(a, b, t) { return a + (b - a) * t; }

// PDF Figure 16: Safety Warning & Protective Fields
export function svgSafetyFields(speedRatio = 1.0) {
  const pLen = 135 + speedRatio * 95;
  const wLen = 240 + speedRatio * 140;
  return `
  <svg viewBox="0 0 640 185" width="100%" style="background:#0b1322;border-radius:14px;border:1px solid rgba(56,189,248,0.3);">
    <!-- Warning field -->
    <rect x="118" y="28" width="${wLen}" height="124" rx="14" fill="rgba(245,158,11,0.16)" stroke="#f59e0b" stroke-width="2.5" stroke-dasharray="8 5"/>
    <text x="${118 + wLen / 2}" y="20" fill="#fbbf24" font-size="13" font-weight="800" text-anchor="middle">warning field → slow down</text>
    <!-- Protective field -->
    <rect x="118" y="48" width="${pLen}" height="84" rx="10" fill="rgba(239,68,68,0.28)" stroke="#ef4444" stroke-width="2.5"/>
    <text x="${118 + pLen / 2}" y="95" fill="#fecaca" font-size="13" font-weight="800" text-anchor="middle">protective → STOP</text>
    <!-- AMR -->
    <rect x="34" y="54" width="84" height="72" rx="10" fill="#0284c7" stroke="#fff" stroke-width="2"/>
    <text x="76" y="95" fill="#fff" font-size="16" font-weight="900" text-anchor="middle">AMR</text>
    <!-- Person -->
    <circle cx="568" cy="68" r="11" fill="#cbd5e1"/>
    <line x1="568" y1="80" x2="568" y2="118" stroke="#cbd5e1" stroke-width="4"/>
    <line x1="550" y1="94" x2="586" y2="94" stroke="#cbd5e1" stroke-width="4"/>
    <text x="568" y="142" fill="#e2e8f0" font-size="13" font-weight="700" text-anchor="middle">person</text>
    <text x="${118 + pLen / 2}" y="172" fill="#f87171" font-size="13" font-weight="700" text-anchor="middle">length ≥ d_stop</text>
  </svg>`;
}


// PDF Figure 1: Metric Map vs Topological Map + Hybrid Zoom
export function svgMetricVsTopo(p, showHybrid = false) {
  let gridCells = '';
  for (let r = 0; r < 10; r++) {
    for (let c = 0; c < 12; c++) {
      const wall = (r === 0 || r === 9 || c === 0 || c === 11) || (c === 3 && r >= 2 && r <= 6) || (c === 8 && r >= 2 && r <= 6);
      gridCells += `<rect x="${24 + c * 22}" y="${42 + r * 20}" width="20" height="18" fill="${wall ? '#475569' : '#e2e8f0'}" opacity="${wall ? 0.95 : 0.88}"/>`;
    }
  }
  const nodes = [
    { id: 'Aisle 1', x: 430, y: 74 },
    { id: 'Aisle 2', x: 590, y: 74 },
    { id: 'Junction', x: 510, y: 150 },
    { id: 'Dock', x: 410, y: 222 },
    { id: 'Packing', x: 605, y: 222 },
  ];
  const links = [[0,2],[1,2],[2,3],[2,4],[3,4]];
  return `
  <svg viewBox="0 0 680 265" width="100%" style="background:#0b1322;border-radius:14px;border:1px solid rgba(56,189,248,0.3);">
    <text x="155" y="25" fill="#38bdf8" font-size="14" font-weight="800" text-anchor="middle">(a) Metric map: occupancy grid</text>
    ${gridCells}
    <circle cx="80" cy="204" r="9" fill="#ef4444" stroke="#fff" stroke-width="2"/>
    <text x="108" y="175" fill="#dc2626" font-size="12" font-weight="800">robot (x, y)</text>
    <line x1="90" y1="204" x2="205" y2="204" stroke="#0284c7" stroke-width="2.5"/>
    <text x="148" y="198" fill="#0284c7" font-size="12" font-weight="800" text-anchor="middle">3.5 m</text>

    <text x="510" y="25" fill="#fbbf24" font-size="14" font-weight="800" text-anchor="middle">(b) Topological map: places + links</text>
    ${links.map(([a,b]) => `<line x1="${nodes[a].x}" y1="${nodes[a].y}" x2="${nodes[b].x}" y2="${nodes[b].y}" stroke="#64748b" stroke-width="3"/>`).join('')}
    ${nodes.map((n, i) => `
      <rect x="${n.x - 42}" y="${n.y - 18}" width="84" height="36" rx="8" fill="${showHybrid && i === 2 ? '#0c4a6e' : '#1e293b'}" stroke="${showHybrid && i === 2 ? '#00f0ff' : '#38bdf8'}" stroke-width="2.5"/>
      <text x="${n.x}" y="${n.y + 5}" fill="#fff" font-size="13" font-weight="800" text-anchor="middle">${n.id}</text>
    `).join('')}
    ${showHybrid ? `
      <rect x="470" y="128" width="80" height="44" rx="6" fill="none" stroke="#10b981" stroke-width="2" stroke-dasharray="4 3"/>
      <text x="510" y="255" fill="#34d399" font-size="12.5" font-weight="800" text-anchor="middle">Hybrid: local metric grid inside each topological node!</text>
    ` : `<text x="510" y="255" fill="#94a3b8" font-size="12" font-weight="700" text-anchor="middle">edge = "can travel between"</text>`}
  </svg>`;
}

// PDF Figure 8: RRT Tree + RRT* Rewiring
export function svgRRT(growP, rewireP = 0) {
  // Deterministic tree branches around two dark blocks
  const treeEdges = [
    [60,210, 95,180],[95,180, 125,140],[95,180, 75,130],[125,140, 105,90],[105,90, 145,55],
    [125,140, 175,125],[145,55, 210,45],[210,45, 255,68],[210,45, 270,35],
    [95,180, 155,205],[155,205, 230,215],[230,215, 290,195],[290,195, 315,140],
    [315,140, 305,88],[305,88, 355,65],[355,65, 420,46],[315,140, 360,155],
    [360,155, 415,185],[415,185, 480,195],[480,195, 530,150],[530,150, 560,100],
    [560,100, 540,60],[420,46, 480,68],[480,68, 540,60],[540,60, 585,48]
  ];
  const nShow = Math.floor(clamp(growP, 0, 1) * treeEdges.length);
  const jaggedPts = "60,210 95,180 155,205 230,215 290,195 315,140 305,88 355,65 420,46 480,68 540,60 585,48";
  const smoothPts = "60,210 150,198 285,188 320,102 420,52 585,48";

  return `
  <svg viewBox="0 0 640 245" width="100%" style="background:#0b1322;border-radius:14px;border:1px solid rgba(56,189,248,0.3);">
    <!-- Obstacles matching PDF Fig 8 -->
    <rect x="200" y="74" width="66" height="118" rx="4" fill="#1e293b" stroke="#64748b" stroke-width="2"/>
    <rect x="375" y="14" width="66" height="122" rx="4" fill="#1e293b" stroke="#64748b" stroke-width="2"/>
    ${treeEdges.slice(0, nShow).map(([x1,y1,x2,y2]) => `
      <line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#38bdf8" stroke-width="2" opacity="0.72"/>
      <circle cx="${x2}" cy="${y2}" r="3.5" fill="#7dd3fc"/>
    `).join('')}
    ${growP > 0.9 ? `<polyline points="${jaggedPts}" fill="none" stroke="#ef4444" stroke-width="3.5" opacity="${1 - rewireP * 0.65}"/>` : ''}
    ${rewireP > 0.1 ? `<polyline points="${smoothPts}" fill="none" stroke="#10b981" stroke-width="4.5" opacity="${rewireP}"/>` : ''}
    <circle cx="60" cy="210" r="9" fill="#22c55e" stroke="#fff" stroke-width="2"/>
    <circle cx="585" cy="48" r="9" fill="#f59e0b" stroke="#fff" stroke-width="2"/>
    <text x="60" y="234" fill="#86efac" font-size="12" font-weight="800" text-anchor="middle">START</text>
    <text x="585" y="72" fill="#fcd34d" font-size="12" font-weight="800" text-anchor="middle">GOAL</text>
  </svg>`;
}

// PDF Figure 9 & 10: Potential Field Forces & U-Trap
export function svgPotentialField(p, showTrap = false) {
  return `
  <svg viewBox="0 0 660 235" width="100%" style="background:#0b1322;border-radius:14px;border:1px solid rgba(56,189,248,0.3);">
    <defs>
      <marker id="ag" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 Z" fill="#10b981"/></marker>
      <marker id="ar" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 Z" fill="#ef4444"/></marker>
      <marker id="ab" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 Z" fill="#38bdf8"/></marker>
    </defs>
    <!-- Left panel: forces -->
    <text x="175" y="22" fill="#38bdf8" font-size="13.5" font-weight="800" text-anchor="middle">(a) Attraction + Repulsion → Resultant</text>
    <circle cx="192" cy="84" r="68" fill="none" stroke="#64748b" stroke-width="1.5" stroke-dasharray="5 4"/>
    <text x="142" y="40" fill="#94a3b8" font-size="12" font-weight="700">ρ₀</text>
    <circle cx="192" cy="84" r="24" fill="#1e293b" stroke="#f87171" stroke-width="2.5"/>
    <text x="192" y="88" fill="#fecaca" font-size="11" font-weight="800" text-anchor="middle">OBST</text>
    <circle cx="118" cy="148" r="10" fill="#38bdf8" stroke="#fff" stroke-width="2"/>
    <circle cx="322" cy="112" r="10" fill="#f59e0b" stroke="#fff" stroke-width="2"/>
    <text x="322" y="96" fill="#fcd34d" font-size="12" font-weight="800" text-anchor="middle">GOAL</text>
    <!-- Vectors -->
    <line x1="118" y1="148" x2="235" y2="127" stroke="#10b981" stroke-width="3.5" marker-end="url(#ag)"/>
    <text x="235" y="144" fill="#34d399" font-size="12" font-weight="800">F_att</text>
    <line x1="118" y1="148" x2="72" y2="188" stroke="#ef4444" stroke-width="3.5" marker-end="url(#ar)"/>
    <text x="64" y="206" fill="#f87171" font-size="12" font-weight="800">F_rep</text>
    <line x1="118" y1="148" x2="188" y2="167" stroke="#38bdf8" stroke-width="4" marker-end="url(#ab)"/>
    <text x="175" y="186" fill="#7dd3fc" font-size="12.5" font-weight="800">F = F_att + F_rep</text>

    <!-- Right panel: U-trap local minimum -->
    <g opacity="${showTrap ? 1 : 0.28}">
      <text x="505" y="22" fill="#f87171" font-size="13.5" font-weight="800" text-anchor="middle">(b) Local-Minimum U-Trap</text>
      <path d="M475,55 H545 V180 H475" fill="none" stroke="#64748b" stroke-width="16" stroke-linejoin="miter"/>
      <circle cx="505" cy="118" r="11" fill="#f59e0b" stroke="#fff" stroke-width="2"/>
      <line x1="505" y1="118" x2="450" y2="118" stroke="#ef4444" stroke-width="3" marker-end="url(#ar)"/>
      <line x1="505" y1="118" x2="560" y2="118" stroke="#10b981" stroke-width="3" marker-end="url(#ag)"/>
      <circle cx="622" cy="118" r="10" fill="#f59e0b" stroke="#fff" stroke-width="2"/>
      <text x="622" y="142" fill="#fcd34d" font-size="12" font-weight="800" text-anchor="middle">GOAL</text>
      <text x="505" y="214" fill="#fca5a5" font-size="12.5" font-weight="800" text-anchor="middle">F_att + F_rep = 0 (stuck!)</text>
    </g>
  </svg>`;
}

// ROS 2 Nav2 Architecture
export function svgNav2(t) {
  return `
  <svg viewBox="0 0 680 220" width="100%" style="background:#0b1322;border-radius:14px;border:1px solid rgba(56,189,248,0.3);">
    <rect x="215" y="14" width="250" height="44" rx="10" fill="#2e1065" stroke="#c084fc" stroke-width="2.5"/>
    <text x="340" y="42" fill="#f3e8ff" font-size="16" font-weight="800" text-anchor="middle">BT Navigator (Behaviour Tree)</text>
    ${[
      { lbl: 'AMCL', sub: 'Localisation', x: 24, c: '#f59e0b' },
      { lbl: 'Planner Server', sub: 'NavFn (Dijkstra/A*)', x: 184, c: '#38bdf8' },
      { lbl: 'Controller Server', sub: 'DWB (DWA variant)', x: 356, c: '#10b981' },
      { lbl: 'Recovery', sub: 'spin / back up / clear', x: 528, c: '#ef4444' },
    ].map(b => `
      <line x1="340" y1="58" x2="${b.x + 68}" y2="90" stroke="${b.c}" stroke-width="2"/>
      <rect x="${b.x}" y="90" width="136" height="58" rx="9" fill="#1e293b" stroke="${b.c}" stroke-width="2.2"/>
      <text x="${b.x + 68}" y="114" fill="#fff" font-size="13.5" font-weight="800" text-anchor="middle">${b.lbl}</text>
      <text x="${b.x + 68}" y="135" fill="#cbd5e1" font-size="11.5" text-anchor="middle">${b.sub}</text>
    `).join('')}
    <rect x="110" y="168" width="205" height="36" rx="8" fill="#0c2542" stroke="#38bdf8" stroke-width="1.8"/>
    <text x="212" y="191" fill="#bae6fd" font-size="13" font-weight="700" text-anchor="middle">Global Costmap</text>
    <rect x="365" y="168" width="205" height="36" rx="8" fill="#06332f" stroke="#10b981" stroke-width="1.8"/>
    <text x="467" y="191" fill="#a7f3d0" font-size="13" font-weight="700" text-anchor="middle">Local Costmap (LiDAR)</text>
  </svg>`;
}

// Ch 3.4: Behaviour-Based Arbitration vs Command Fusion
export function svgBehaviourModes(p) {
  return `
  <svg viewBox="0 0 680 185" width="100%" style="background:#0b1322;border-radius:14px;border:1px solid rgba(56,189,248,0.3);">
    <text x="165" y="22" fill="#38bdf8" font-size="14" font-weight="800" text-anchor="middle">Arbitration (Brooks' Subsumption)</text>
    <rect x="40" y="38" width="250" height="34" rx="7" fill="#7f1d1d" stroke="#ef4444" stroke-width="2.2"/>
    <text x="165" y="60" fill="#fecaca" font-size="13.5" font-weight="800" text-anchor="middle">Avoid-Obstacle (High Priority)</text>
    <rect x="40" y="84" width="250" height="34" rx="7" fill="#1e293b" stroke="#64748b" stroke-width="1.5"/>
    <text x="165" y="106" fill="#94a3b8" font-size="13" font-weight="700" text-anchor="middle">Follow-Wall (Suppressed)</text>
    <rect x="40" y="130" width="250" height="34" rx="7" fill="#1e293b" stroke="#64748b" stroke-width="1.5"/>
    <text x="165" y="152" fill="#94a3b8" font-size="13" font-weight="700" text-anchor="middle">Go-To-Goal (Lowest Priority)</text>

    <line x1="340" y1="14" x2="340" y2="172" stroke="#334155" stroke-width="2"/>

    <text x="510" y="22" fill="#34d399" font-size="14" font-weight="800" text-anchor="middle">Command Fusion (Motor Schemas)</text>
    <circle cx="445" cy="112" r="9" fill="#38bdf8" stroke="#fff" stroke-width="2"/>
    <line x1="445" y1="112" x2="540" y2="75" stroke="#10b981" stroke-width="3"/>
    <text x="546" y="75" fill="#6ee7b7" font-size="12" font-weight="700">v_goal</text>
    <line x1="445" y1="112" x2="480" y2="155" stroke="#ef4444" stroke-width="3"/>
    <text x="488" y="160" fill="#fca5a5" font-size="12" font-weight="700">v_avoid</text>
    <line x1="445" y1="112" x2="575" y2="118" stroke="#fbbf24" stroke-width="4.5"/>
    <text x="580" y="122" fill="#fde68a" font-size="13" font-weight="800">Σ wᵢ vᵢ</text>
  </svg>`;
}
