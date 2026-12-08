import * as THREE from 'three';
import {
  clamp,
  lerp,
  smoothstep,
  createIndustrialStudio,
  createAMR,
  buildWarehouseEnvironment,
  createPathTube,
  makeTextSprite,
} from './amr_world.js';
import {
  tex,
  fadeStyle,
  topBarHTML,
  svgPlanningHierarchy,
  svgDijkstraGraph,
  svgAstarCompare,
  svgRRT,
  svgPotentialField,
  svgDWA,
  svgCostmaps,
  svgNav2,
} from './hud.js';

function beatProgress(scene, t) {
  let active = scene.beats[0];
  let idx = 0;
  for (let i = 0; i < scene.beats.length; i++) {
    if (t >= scene.beats[i].local_start - 0.05) {
      active = scene.beats[i];
      idx = i;
    }
  }
  const bDur = Math.max(0.1, active.local_end - active.local_start);
  const frac = clamp((t - active.local_start) / bDur, 0, 1);
  return { active, idx, frac };
}

export function buildCh2Scene(sceneId, threeScene, camera) {
  createIndustrialStudio(threeScene);
  const extraObs =
    sceneId === 's08_ch2_hierarchy_graph' || sceneId === 's13_dwa'
      ? [{ x: 0.8, z: -0.6, w: 0.9, d: 0.9, h: 0.85, color: 0xf59e0b }]
      : sceneId === 's12_potential_field'
      ? [{ x: -0.4, z: 1.4, w: 0.9, d: 0.9, h: 1.1, color: 0xef4444 }]
      : [];

  const { obstacles } = buildWarehouseEnvironment(threeScene, {
    includeLabels: true,
    extraObstacles: extraObs,
  });

  const amr = createAMR({ accentColor: 0x00e5ff, payload: 'crate', withLidarRays: true, numRays: 84 });
  threeScene.add(amr.root);
  amr.attachRaysToScene(threeScene);

  const fxGroup = new THREE.Group();
  threeScene.add(fxGroup);

  // Global & Local path curves for s08
  let globalCurve = null;
  let localCurve = null;
  if (sceneId === 's08_ch2_hierarchy_graph') {
    const gPts = [new THREE.Vector3(-7.5, 0.08, -1.5), new THREE.Vector3(-2.5, 0.08, -0.8), new THREE.Vector3(2.5, 0.08, -0.4), new THREE.Vector3(7.5, 0.08, 0.8)];
    globalCurve = new THREE.CatmullRomCurve3(gPts);
    fxGroup.add(createPathTube(gPts, 0x38bdf8, 0.055, 0.65));

    const lPts = [
      new THREE.Vector3(-7.5, 0.11, -1.5),
      new THREE.Vector3(-2.2, 0.11, -0.7),
      new THREE.Vector3(0.8, 0.11, 1.35),
      new THREE.Vector3(3.4, 0.11, 0.1),
      new THREE.Vector3(7.5, 0.11, 0.8),
    ];
    localCurve = new THREE.CatmullRomCurve3(lPts);
    fxGroup.add(createPathTube(lPts, 0x10b981, 0.06, 0.95));
  }

  // Dijkstra concentric ripple rings for s09
  const rippleRings = [];
  if (sceneId === 's09_dijkstra_demo') {
    for (let i = 0; i < 4; i++) {
      const m = new THREE.Mesh(
        new THREE.RingGeometry(0.4, 0.55, 36),
        new THREE.MeshBasicMaterial({ color: 0x38bdf8, side: THREE.DoubleSide, transparent: true, opacity: 0.5 })
      );
      m.rotation.x = -Math.PI / 2;
      m.position.set(-5.5, 0.04, 0);
      fxGroup.add(m);
      rippleRings.push(m);
    }
  }

  // RRT 3D branches for s11
  const rrtMeshes = [];
  if (sceneId === 's11_rrt_rrtstar') {
    const branches = [
      [[-7, 0], [-5, 1.2]], [[-5, 1.2], [-3.2, 2.1]], [[-5, 1.2], [-3.5, -1.4]],
      [[-3.5, -1.4], [-0.5, -2.1]], [[-0.5, -2.1], [2.2, -1.8]], [[2.2, -1.8], [5.2, -0.5]],
      [[-3.2, 2.1], [0.2, 2.4]], [[0.2, 2.4], [3.5, 1.8]], [[3.5, 1.8], [6.8, 0.5]],
    ];
    branches.forEach(([a, b]) => {
      const m = createPathTube([new THREE.Vector3(a[0], 0.1, a[1]), new THREE.Vector3(b[0], 0.1, b[1])], 0x38bdf8, 0.04, 0.8);
      fxGroup.add(m);
      rrtMeshes.push(m);
    });
  }

  // Potential field arrows & influence ring for s12
  let pfRing = null;
  let arrowAtt = null;
  let arrowRep = null;
  let arrowRes = null;
  const pfCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-6.2, 0.12, 1.8),
    new THREE.Vector3(-2.8, 0.12, 1.8),
    new THREE.Vector3(-0.4, 0.12, 3.0),
    new THREE.Vector3(2.0, 0.12, 1.6),
    new THREE.Vector3(4.2, 0.12, 0.0),
  ]);
  if (sceneId === 's12_potential_field') {
    pfRing = new THREE.Mesh(
      new THREE.RingGeometry(1.75, 1.88, 48),
      new THREE.MeshBasicMaterial({ color: 0xef4444, side: THREE.DoubleSide, transparent: true, opacity: 0.65 })
    );
    pfRing.rotation.x = -Math.PI / 2;
    pfRing.position.set(-0.4, 0.04, 1.4);
    fxGroup.add(pfRing);
    fxGroup.add(createPathTube(pfCurve.getPoints(30), 0x38bdf8, 0.045, 0.7));

    arrowAtt = new THREE.ArrowHelper(new THREE.Vector3(1, 0, 0), new THREE.Vector3(), 1.8, 0x10b981, 0.35, 0.22);
    arrowRep = new THREE.ArrowHelper(new THREE.Vector3(0, 0, 1), new THREE.Vector3(), 1.4, 0xef4444, 0.35, 0.22);
    arrowRes = new THREE.ArrowHelper(new THREE.Vector3(1, 0, 0.5), new THREE.Vector3(), 2.0, 0x38bdf8, 0.4, 0.25);
    fxGroup.add(arrowAtt, arrowRep, arrowRes);

    const goalMarker = new THREE.Mesh(
      new THREE.CylinderGeometry(0.4, 0.4, 0.15, 24),
      new THREE.MeshStandardMaterial({ color: 0xf59e0b, emissive: 0xd97706, emissiveIntensity: 1.4 })
    );
    goalMarker.position.set(4.2, 0.08, 0.0);
    fxGroup.add(goalMarker);
  }

  // DWA Trajectory fan arcs for s13
  const dwaArcs = [];
  if (sceneId === 's13_dwa') {
    for (let i = -4; i <= 4; i++) {
      const w = i * 0.25;
      const pts = [];
      for (let s = 0; s <= 10; s++) {
        const dt = s * 0.18;
        pts.push(new THREE.Vector3(Math.cos(w * dt * 0.4) * dt * 1.4, 0.09, Math.sin(w * dt * 0.4) * dt * 1.4));
      }
      const isGood = i === 2;
      const isBad = i === 0 || i === -1;
      const col = isGood ? 0x10b981 : isBad ? 0xef4444 : 0xf59e0b;
      const m = createPathTube(pts, col, isGood ? 0.065 : 0.036, isGood ? 1.0 : 0.65);
      amr.root.add(m);
      dwaArcs.push(m);
    }
  }

  // Costmap Inflation Halos for s14
  if (sceneId === 's14_costmaps_nav2_rev') {
    [[-5.5,-4.5,5.8,2.4],[2.5,-4.5,5.8,2.4],[-5.5,4.5,5.8,2.4],[2.5,4.5,5.8,2.4]].forEach(([x,z,w,d]) => {
      const h = new THREE.Mesh(
        new THREE.PlaneGeometry(w, d),
        new THREE.MeshBasicMaterial({ color: 0xf59e0b, transparent: true, opacity: 0.25, side: THREE.DoubleSide })
      );
      h.rotation.x = -Math.PI / 2;
      h.position.set(x, 0.02, z);
      fxGroup.add(h);
    });
    [[-1.5, 0], [6.8, 0]].forEach(([px, pz]) => {
      const c = new THREE.Mesh(
        new THREE.CircleGeometry(1.15, 28),
        new THREE.MeshBasicMaterial({ color: 0xef4444, transparent: true, opacity: 0.28, side: THREE.DoubleSide })
      );
      c.rotation.x = -Math.PI / 2;
      c.position.set(px, 0.025, pz);
      fxGroup.add(c);
    });
  }

  return {
    render(sceneMeta, t, hudEl) {
      const { active: beat, idx: bIdx, frac: bFrac } = beatProgress(sceneMeta, t);
      const cue = beat.cue;
      let hud = '';

      let rx = -4.0 + Math.sin(t * 0.25) * 3.0;
      let rz = 0.4;
      let ryaw = 0;

      if (sceneId === 's08_ch2_hierarchy_graph') {
        const u = smoothstep(0.5, sceneMeta.duration - 0.5, t);
        if (localCurve) {
          const p = localCurve.getPoint(u);
          const tan = localCurve.getTangent(u);
          rx = p.x; rz = p.z; ryaw = Math.atan2(-tan.z, tan.x);
        }
        camera.position.set(rx - 3.8, 5.2, rz + 7.4);
        camera.lookAt(rx + 1.4, 0.4, rz);

        if (cue === 'ch2_title') {
          hud = `<div class="hero-overlay">
            <div class="hero-kicker" style="${fadeStyle(bFrac * 3)}">PART 2 · STUDY NOTES CHAPTER 5</div>
            <div class="hero-title" style="${fadeStyle(bFrac * 3)}">CHAPTER 2<br><span style="color:#38bdf8;">PATH PLANNING FOR MOBILE ROBOTS</span></div>
            <div class="hero-rule"></div>
            <div class="hero-sub">Dijkstra · A* · RRT* · Potential Fields · DWA · Costmaps · Nav2</div>
          </div>`;
        } else {
          hud = topBarHTML(sceneMeta, t) + `
            <div class="panel panel-right">
              <div class="panel-hdr">5.1 – 5.2 Planning Hierarchy &amp; Graphs</div>
              ${svgPlanningHierarchy(t)}
              <div class="step-row ${cue === 'global_local_hierarchy' ? 'active' : ''}">
                <span class="tag-pill">GLOBAL (~1 Hz)</span> Uses full map for overall route.<br>
                <span class="tag-pill green">LOCAL (10–20 Hz)</span> Avoids unmapped people &amp; trolleys.
              </div>
              <div class="step-row ${cue === 'graph_grids' ? 'active' : ''}">
                <span class="tag-pill amber">GRAPH GRIDS</span> Nodes = places; Edges = weighted moves.
                <div style="margin-top:4px;">4-connected / 8-connected: straight = <b>1</b>, diagonal = ${tex('\\sqrt{2} \\approx 1.414')}</div>
              </div>
            </div>`;
        }
      } else if (sceneId === 's09_dijkstra_demo') {
        rx = -5.5; rz = 0; ryaw = 0;
        camera.position.set(-1.5, 8.8, 9.5);
        camera.lookAt(0, 0.3, 0);
        rippleRings.forEach((m, i) => {
          const s = 1 + ((t * 1.4 + i * 0.6) % 3.2) * 3.0;
          m.scale.set(s, s, 1);
          m.material.opacity = clamp(0.65 - s * 0.06, 0, 0.65);
        });

        let dStep = 0;
        if (cue === 'dijkstra_ex_init') dStep = bFrac < 0.55 ? 0 : 1;
        else if (cue === 'dijkstra_ex_steps23') dStep = bFrac < 0.55 ? 2 : 3;
        else if (cue === 'dijkstra_ex_steps45' || cue === 'dijkstra_mistake') dStep = bFrac < 0.45 && cue === 'dijkstra_ex_steps45' ? 4 : 5;

        const rows = [
          ['Init', '–', '0', '∞', '∞', '∞', '∞'],
          ['1', 'S (0)', '0', '4', '1', '∞', '∞'],
          ['2', 'Q (1)', '0', '3', '1', '6', '9'],
          ['3', 'P (3)', '0', '3', '1', '4', '9'],
          ['4', 'R (4)', '0', '3', '1', '4', '7'],
          ['5', 'G (7)', '0', '3', '1', '4', '7'],
        ];

        hud = topBarHTML(sceneMeta, t) + `
          <div class="panel panel-right">
            <div class="panel-hdr">5.3 Dijkstra's Algorithm &amp; Worked Example</div>
            <div class="eq-box"><div class="eq-label">Edge Relaxation Formula</div><div class="eq-math">${tex('d(v) = \\min\\big(d(v),\\; d(u) + w(u, v)\\big)')}</div></div>
            ${svgDijkstraGraph(cue === 'dijkstra_ripple' ? 0 : dStep)}
            <table class="doc-table" style="font-size:15px;">
              <tr><th>Step</th><th>Expanded</th><th>S</th><th>P</th><th>Q</th><th>R</th><th>G</th></tr>
              ${rows.slice(0, cue === 'dijkstra_ripple' ? 1 : dStep + 1).map((r, i) => `
                <tr class="${i === dStep ? 'hi' : i < dStep ? 'done' : ''}">
                  ${r.map(v => `<td>${v}</td>`).join('')}
                </tr>`).join('')}
            </table>
            ${cue === 'dijkstra_mistake'
              ? `<div class="step-row warn"><span class="tag-pill red">COMMON MISTAKE</span> Never stop when G is first reached (9)! Wait until G is <b>expanded</b> (7): <b>S→Q→P→R→G = 7</b>.</div>`
              : ''}
          </div>`;
      } else if (sceneId === 's10_astar_comparison') {
        const u = smoothstep(0.5, sceneMeta.duration - 0.5, t);
        rx = lerp(-6.5, 6.2, u);
        rz = Math.sin(u * Math.PI) * -2.2;
        ryaw = -Math.atan2(Math.cos(u * Math.PI) * -2.2 * Math.PI, 12.7);
        camera.position.set(rx - 3.5, 6.2, rz + 7.5);
        camera.lookAt(rx + 1, 0.3, rz);

        hud = topBarHTML(sceneMeta, t) + `
          <div class="panel panel-right">
            <div class="panel-hdr">5.4 The A* (A-Star) Algorithm</div>
            <div class="eq-box"><div class="eq-label">A* Evaluation Function</div><div class="eq-math">${tex('f(n) = g(n) + h(n)')}</div></div>
            ${svgAstarCompare(cue === 'astar_formula' ? 0.35 : clamp(bFrac * 1.25, 0.2, 1.0))}
            <div class="step-row active">
              <span class="tag-pill green">ADMISSIBILITY</span> If ${tex('h(n) \\le')} true remaining cost, A* is guaranteed <b>optimal</b>!<br>
              • <b>Euclidean</b> (8-connected) · <b>Manhattan</b> (4-connected) · ${tex('h=0 \\Rightarrow')} Dijkstra
            </div>
          </div>`;
      } else if (sceneId === 's11_rrt_rrtstar') {
        rx = -7.0; rz = 0; ryaw = 0;
        camera.position.set(-2.5, 7.6, 8.8);
        camera.lookAt(0.5, 0.3, 0);
        const growP = bIdx === 0 ? clamp(bFrac * 1.15, 0.1, 1.0) : 1.0;
        const rewireP = bIdx === 1 ? smoothstep(0.15, 0.85, bFrac) : 0;
        rrtMeshes.forEach((m, i) => { m.visible = i / rrtMeshes.length <= growP; });

        hud = topBarHTML(sceneMeta, t) + `
          <div class="panel panel-right">
            <div class="panel-hdr">5.5 Sampling-Based Planning: RRT &amp; RRT*</div>
            ${svgRRT(growP, rewireP)}
            <div class="step-row ${bIdx === 0 ? 'active' : ''}">
              <span class="tag-pill">RRT</span> Random sample → nearest tree node → collision-free step.<br>
              <b>Probabilistically complete</b>, not optimal, jagged red path.
            </div>
            <div class="step-row ${bIdx === 1 ? 'answer' : ''}">
              <span class="tag-pill green">RRT* UPGRADE</span> (1) Choose <b>cheapest nearby parent</b> · (2) <b>Rewire neighbours</b> → converges asymptotically to optimal green path!
            </div>
          </div>`;
      } else if (sceneId === 's12_potential_field') {
        const u = smoothstep(0.5, sceneMeta.duration * 0.85, t);
        const p = pfCurve.getPoint(u);
        const tan = pfCurve.getTangent(u);
        rx = p.x; rz = p.z; ryaw = Math.atan2(-tan.z, tan.x);
        camera.position.set(-4.2, 5.2, 4.6);
        camera.lookAt(0.2, 0.3, 1.6);

        if (arrowAtt && arrowRep && arrowRes) {
          const origin = new THREE.Vector3(rx, 0.55, rz);
          const toGoal = new THREE.Vector3(4.2 - rx, 0, 0.0 - rz).normalize();
          const fromObs = new THREE.Vector3(rx + 0.4, 0, rz - 1.4);
          const distObs = Math.max(0.5, fromObs.length());
          const repWeight = distObs < 2.2 ? (1 / distObs - 1 / 2.2) * 1.4 : 0;
          fromObs.normalize();
          const res = toGoal.clone().add(fromObs.clone().multiplyScalar(repWeight)).normalize();
          arrowAtt.position.copy(origin); arrowAtt.setDirection(toGoal);
          arrowRep.position.copy(origin); arrowRep.setDirection(fromObs); arrowRep.visible = repWeight > 0.05;
          arrowRes.position.copy(origin); arrowRes.setDirection(res);
        }

        let body = '';
        if (cue === 'pf_concept' || cue === 'pf_equations') {
          body = `
            <div class="eq-box"><div class="eq-label">Attractive &amp; Repulsive Potential Fields</div>
              <div class="eq-math" style="font-size:21px;">${tex('U = U_{\\text{att}} + U_{\\text{rep}}, \\quad \\mathbf{F} = -\\nabla U = -k_{\\text{att}}(\\mathbf{q} - \\mathbf{q}_{\\text{goal}}) + \\mathbf{F}_{\\text{rep}}')}</div>
              <div class="eq-math" style="font-size:21px;">${tex('|\\mathbf{F}_{\\text{rep}}| = \\eta\\left(\\frac{1}{\\rho} - \\frac{1}{\\rho_0}\\right)\\frac{1}{\\rho^2}\\;\\text{for }\\rho \\le \\rho_0')}</div>
            </div>
            ${svgPotentialField(bFrac, false)}`;
        } else if (cue === 'pf_worked_example') {
          body = `
            ${svgPotentialField(1, false)}
            <div class="step-row active"><span class="tag-pill">ATTRACTIVE</span> Robot (1,1), Goal (5,4), ${tex('k_{\\text{att}}=1')}: ${tex('\\mathbf{F}_{\\text{att}} = -1((1,1)-(5,4)) = (4,3)')}, mag = <b>5 units</b>.</div>
            <div class="step-row answer"><span class="tag-pill green">REPULSIVE</span> ${tex('\\rho=0.5\\text{ m}, \\rho_0=1\\text{ m}, \\eta=1')}: ${tex('|\\mathbf{F}_{\\text{rep}}| = 1(\\frac{1}{0.5}-1)(\\frac{1}{0.5^2}) = 1\\times 1\\times 4 = \\mathbf{4\\text{ units}}')}</div>`;
        } else {
          body = `
            ${svgPotentialField(1, true)}
            <div class="step-row warn"><span class="tag-pill red">3 LIMITATIONS</span> (1) <b>Local minima</b> (U-trap) · (2) <b>Oscillation</b> in narrow corridors · (3) <b>Unreachable goal</b> near obstacle.</div>
            <div class="step-row active"><span class="tag-pill green">REMEDIES</span> Random-walk escapes, navigation functions, or use locally under a global planner.</div>`;
        }
        hud = topBarHTML(sceneMeta, t) + `<div class="panel panel-right"><div class="panel-hdr">5.6 Potential Field Method</div>${body}</div>`;
      } else if (sceneId === 's13_dwa') {
        const u = smoothstep(0.4, sceneMeta.duration - 0.5, t);
        rx = lerp(-4.5, 4.0, u);
        rz = Math.sin(u * Math.PI) * 1.5;
        ryaw = -Math.atan2(Math.cos(u * Math.PI) * 1.5 * Math.PI, 8.5);
        camera.position.set(rx - 2.6, 3.9, rz + 3.8);
        camera.lookAt(rx + 2.2, 0.3, rz);

        hud = topBarHTML(sceneMeta, t) + `
          <div class="panel panel-right">
            <div class="panel-hdr">5.7 Dynamic Window Approach (DWA)</div>
            ${svgDWA(bIdx === 1 ? 0.8 : 0.2)}
            <div class="eq-box"><div class="eq-label">DWA Velocity-Space Objective</div><div class="eq-math" style="font-size:22px;">${tex('G(v, \\omega) = \\alpha\\cdot\\text{heading} + \\beta\\cdot\\text{dist} + \\gamma\\cdot\\text{vel}')}</div></div>
            <div class="step-row ${bIdx === 0 ? 'active' : ''}">
              <span class="tag-pill">SEARCH SPACE</span> ${tex('V_s \\cap V_a \\cap V_d')} (robot limits ∩ safe braking ∩ acceleration reachable).
            </div>
            <div class="step-row ${bIdx === 1 ? 'answer' : ''}">
              <span class="tag-pill green">EXAMPLE</span> ${tex('v=0.5\\text{ m/s},\\ a=0.5\\text{ m/s}^2,\\ \\Delta t=0.25\\text{ s} \\Rightarrow 0.5 \\pm 0.125 = \\mathbf{[0.375,\\; 0.625]\\text{ m/s}}')}
            </div>
          </div>`;
      } else if (sceneId === 's14_costmaps_nav2_rev') {
        const u = smoothstep(0.3, sceneMeta.duration, t);
        rx = lerp(-7.5, 7.5, u); rz = 0; ryaw = 0;
        camera.position.set(rx - 3.5, 6.4, 8.2);
        camera.lookAt(rx + 1, 0.3, 0);

        if (cue === 'costmap_layers') {
          hud = topBarHTML(sceneMeta, t) + `
            <div class="panel panel-right">
              <div class="panel-hdr">5.8 Layered Costmaps (0 Free → 254 Lethal)</div>
              ${svgCostmaps(clamp(bFrac * 1.25, 0.1, 1.0))}
              <div class="step-row active"><span class="tag-pill">STATIC LAYER</span> Saved SLAM map walls &amp; racks.</div>
              <div class="step-row active"><span class="tag-pill amber">OBSTACLE LAYER</span> Live LiDAR &amp; 3D depth hits.</div>
              <div class="step-row answer"><span class="tag-pill green">INFLATION LAYER</span> Expands obstacle cost by <b>robot radius + safety margin</b> so planner treats robot as a point!</div>
            </div>`;
        } else if (cue === 'ros2_nav2') {
          hud = topBarHTML(sceneMeta, t) + `
            <div class="panel panel-right">
              <div class="panel-hdr">5.8 ROS 2 Navigation Stack (Nav2)</div>
              ${svgNav2(t)}
              <div class="step-row active"><span class="tag-pill">BT NAVIGATOR</span> Behaviour Tree coordinating <b>AMCL</b>, <b>Planner Server</b> (NavFn: Dijkstra/A*), <b>Controller Server</b> (DWB), and <b>Recovery Behaviours</b> (spin, back up, clear costmap).</div>
            </div>`;
        } else {
          hud = topBarHTML(sceneMeta, t) + `
            <div class="panel panel-center" style="${fadeStyle(bFrac * 4)}">
              <div class="panel-hdr">5.9 Choosing a Planner &amp; Chapter 2 Revision</div>
              <table class="doc-table" style="font-size:16px;">
                <tr><th>Method</th><th>Type</th><th>Optimal?</th><th>Best for</th><th>Main limitation</th></tr>
                <tr><td><b>Dijkstra</b></td><td>Global, graph</td><td>Yes</td><td>Small graphs, all-pairs</td><td>Expands many nodes</td></tr>
                <tr class="hi"><td><b>A*</b></td><td>Global, graph</td><td>Yes (admissible h)</td><td>Warehouse grids</td><td>Memory on huge grids</td></tr>
                <tr><td><b>RRT / RRT*</b></td><td>Global, sampling</td><td>No / asymptotic</td><td>High-DOF, car-like</td><td>Jagged / random</td></tr>
                <tr><td><b>Potential field</b></td><td>Local, reactive</td><td>No</td><td>Fast smooth avoidance</td><td>Local minima, oscillation</td></tr>
                <tr class="hi"><td><b>DWA</b></td><td>Local, velocity space</td><td>Best in window</td><td>Dynamic obstacles</td><td>Short horizon</td></tr>
              </table>
              <div class="eq-box green" style="margin-top:auto;">
                <div class="eq-label">Chapter 2 Checkpoint</div>
                <div class="sub-copy" style="font-size:18px;">Global (~1 Hz) + Local (10–20 Hz) · Dijkstra/A* (${tex('f=g+h')}) · RRT* rewiring · Potential fields &amp; DWA (${tex('V_s \\cap V_a \\cap V_d')}) · Layered Costmaps &amp; Nav2.</div>
              </div>
            </div>`;
        }
      }

      amr.root.position.set(rx, 0, rz);
      amr.root.rotation.y = ryaw;
      amr.wheels.forEach((w) => (w.rotation.z = -t * 5.0));
      amr.updateLidarScan(t, obstacles, 8.8);
      hudEl.innerHTML = hud;
    },
  };
}
