import * as THREE from 'three';
import {
  clamp,
  lerp,
  smoothstep,
  easeInOutCubic,
  createIndustrialStudio,
  createAMR,
  buildWarehouseEnvironment,
  createOccupancyGridFloor,
  createPathTube,
  makeTextSprite,
} from './amr_world.js';
import {
  tex,
  fadeStyle,
  topBarHTML,
  svgMetricVsTopo,
  svgInverseSensorModel,
  svgLogOdds,
  svgGraphSlam,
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

// Helper to move AMR along polyline waypoints smoothly
function samplePolyline(pts, u) {
  u = clamp(u, 0, 1);
  let total = 0;
  const segs = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const d = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]);
    segs.push(d);
    total += d;
  }
  let target = u * total;
  for (let i = 0; i < segs.length; i++) {
    if (target <= segs[i] || i === segs.length - 1) {
      const f = segs[i] > 1e-6 ? target / segs[i] : 0;
      const x = lerp(pts[i][0], pts[i + 1][0], f);
      const z = lerp(pts[i][1], pts[i + 1][1], f);
      const ang = Math.atan2(-(pts[i + 1][1] - pts[i][1]), pts[i + 1][0] - pts[i][0]);
      return { x, z, yaw: ang, dist: u * total };
    }
    target -= segs[i];
  }
  return { x: pts[0][0], z: pts[0][1], yaw: 0, dist: 0 };
}

export function buildCh1Scene(sceneId, threeScene, camera) {
  createIndustrialStudio(threeScene);
  const { obstacles } = buildWarehouseEnvironment(threeScene, { includeLabels: true });
  const amr = createAMR({ accentColor: 0x00e5ff, payload: 'tote', withLidarRays: true, numRays: 96 });
  threeScene.add(amr.root);
  amr.attachRaysToScene(threeScene);

  // Scene-specific 3D props
  let gridFloor = null;
  let extraGroup = new THREE.Group();
  threeScene.add(extraGroup);

  if (sceneId === 's02_metric_topo_hybrid' || sceneId === 's03_occupancy_lidar') {
    gridFloor = createOccupancyGridFloor(threeScene, 44, 36, 0.5, -11, -9);
    if (sceneId === 's02_metric_topo_hybrid') {
      // Pre-populate crisp static metric grid on floor
      for (let r = 0; r < 36; r++) {
        for (let c = 0; c < 44; c++) {
          const wx = -11 + (c + 0.5) * 0.5;
          const wz = -9 + (r + 0.5) * 0.5;
          let occ = false;
          for (const ob of obstacles) {
            if (wx >= ob.minX && wx <= ob.maxX && wz >= ob.minZ && wz <= ob.maxZ) { occ = true; break; }
          }
          gridFloor.setCell(c, r, occ ? 0.95 : 0.05);
        }
      }
      gridFloor.commit();
      gridFloor.mesh.visible = true;

      // Topological 3D nodes & elevated edges
      const topoPts = {
        Dock: [-8.2, -1.8],
        Junction: [-1.5, 0],
        'Aisle 1': [-4.5, -2.2],
        'Aisle 2': [3.5, -2.2],
        Packing: [3.2, 2.2],
      };
      const nodeColors = 0x38bdf8;
      Object.entries(topoPts).forEach(([name, [nx, nz]]) => {
        const cyl = new THREE.Mesh(
          new THREE.CylinderGeometry(0.45, 0.45, 0.14, 24),
          new THREE.MeshStandardMaterial({ color: nodeColors, emissive: 0x0284c7, emissiveIntensity: 1.1 })
        );
        cyl.position.set(nx, 1.35, nz);
        extraGroup.add(cyl);
        const sp = makeTextSprite(name, 'rgba(8,15,28,0.9)', '#38bdf8', '#fff', 0.6);
        sp.position.set(nx, 2.1, nz);
        extraGroup.add(sp);
      });
      [['Dock','Junction'],['Junction','Aisle 1'],['Junction','Aisle 2'],['Junction','Packing'],['Aisle 2','Packing']].forEach(([a,b]) => {
        const pa = topoPts[a], pb = topoPts[b];
        const tube = createPathTube([new THREE.Vector3(pa[0], 1.35, pa[1]), new THREE.Vector3(pb[0], 1.35, pb[1])], 0xfbbf24, 0.05, 0.9);
        extraGroup.add(tube);
      });
    }
  }

  // Precompute exploration path for s03 occupancy grid building
  const explorePts = [
    [-8.0, -2.0], [-5.2, -2.0], [-4.0, 1.8], [0.5, 2.2], [4.5, 2.2], [7.5, -1.8], [2.5, -2.2], [-2.5, -2.2]
  ];
  // Cache incremental occupancy snapshots for s03 so frame jumps are O(1)!
  let s03Snapshots = null;
  if (sceneId === 's03_occupancy_lidar') {
    const N = 120;
    s03Snapshots = [];
    const curProb = new Float32Array(gridFloor.cols * gridFloor.rows).fill(0.5);
    for (let step = 0; step <= N; step++) {
      const pose = samplePolyline(explorePts, step / N);
      amr.root.position.set(pose.x, 0, pose.z);
      amr.root.rotation.y = pose.yaw;
      const hits = amr.updateLidarScan(step * 0.1, obstacles, 8.5);
      for (const h of hits) {
        const stepsRay = Math.ceil(h.dist / 0.35);
        for (let k = 1; k < stepsRay; k++) {
          const f = k / stepsRay;
          const wx = lerp(h.rx, h.hx, f);
          const wz = lerp(h.rz, h.hz, f);
          const cc = Math.floor((wx - gridFloor.originX) / gridFloor.cellSize);
          const rr = Math.floor((wz - gridFloor.originZ) / gridFloor.cellSize);
          if (cc >= 0 && cc < gridFloor.cols && rr >= 0 && rr < gridFloor.rows) {
            const idx = rr * gridFloor.cols + cc;
            curProb[idx] = Math.max(0.05, curProb[idx] - 0.18);
          }
        }
        if (h.hit) {
          const cc = Math.floor((h.hx - gridFloor.originX) / gridFloor.cellSize);
          const rr = Math.floor((h.hz - gridFloor.originZ) / gridFloor.cellSize);
          if (cc >= 0 && cc < gridFloor.cols && rr >= 0 && rr < gridFloor.rows) {
            const idx = rr * gridFloor.cols + cc;
            curProb[idx] = Math.min(0.96, curProb[idx] + 0.32);
          }
        }
      }
      s03Snapshots.push(new Float32Array(curProb));
    }
  }

  // Loop closure props for s05
  let ghostGroup = null;
  let ghostPathMesh = null;
  let loopLinkMesh = null;
  const loopPts = [[-6.5, -2.2], [5.8, -2.2], [5.8, 2.2], [-6.5, 2.2], [-6.5, -2.2]];
  if (sceneId === 's05_slam_loop_closure') {
    ghostGroup = new THREE.Group();
    // Ghosted drifted rack outline representing accumulated odometry error
    const ghostMat = new THREE.MeshBasicMaterial({ color: 0xf43f5e, wireframe: true, transparent: true, opacity: 0.7 });
    const gBox = new THREE.Mesh(new THREE.BoxGeometry(4.8, 2.2, 1.4), ghostMat);
    gBox.position.set(2.5, 1.1, -4.5);
    const gBox2 = new THREE.Mesh(new THREE.BoxGeometry(4.8, 2.2, 1.4), ghostMat);
    gBox2.position.set(-5.5, 1.1, 4.5);
    ghostGroup.add(gBox, gBox2);
    threeScene.add(ghostGroup);

    const gVecs = loopPts.map(([x, z], i) => new THREE.Vector3(x + i * 0.25, 0.12, z + i * 0.18));
    ghostPathMesh = createPathTube(gVecs, 0xf43f5e, 0.055, 0.75);
    threeScene.add(ghostPathMesh);

    loopLinkMesh = createPathTube([new THREE.Vector3(-6.5, 0.3, -2.2), new THREE.Vector3(-5.5, 0.3, -2.0)], 0x10b981, 0.09, 0.95);
    loopLinkMesh.visible = false;
    threeScene.add(loopLinkMesh);
  }

  // GraphSLAM 3D props for s06
  if (sceneId === 's06_ekf_vs_graphslam') {
    const p3 = [[-6, 1.8], [-3, 0.8], [0, -0.5], [3.5, 0.9], [6.5, -0.8]];
    const l3 = [[-4.2, -3.5], [1.5, -3.5], [5.2, 3.5]];
    p3.forEach(([x, z], i) => {
      const m = new THREE.Mesh(new THREE.SphereGeometry(0.28, 16, 16), new THREE.MeshStandardMaterial({ color: 0x38bdf8, emissive: 0x0284c7, emissiveIntensity: 1.1 }));
      m.position.set(x, 0.9, z);
      extraGroup.add(m);
      const sp = makeTextSprite(`x${i}`, 'rgba(10,17,32,0.9)', '#38bdf8', '#fff', 0.45);
      sp.position.set(x, 1.45, z);
      extraGroup.add(sp);
      if (i > 0) {
        extraGroup.add(createPathTube([new THREE.Vector3(p3[i-1][0], 0.9, p3[i-1][1]), new THREE.Vector3(x, 0.9, z)], 0x38bdf8, 0.045));
      }
    });
    l3.forEach(([x, z], i) => {
      const m = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.45, 0.45), new THREE.MeshStandardMaterial({ color: 0xf59e0b, emissive: 0xb45309, emissiveIntensity: 1.0 }));
      m.position.set(x, 1.6, z);
      extraGroup.add(m);
      const sp = makeTextSprite(`m${i+1}`, 'rgba(69,26,3,0.9)', '#f59e0b', '#fef3c7', 0.45);
      sp.position.set(x, 2.2, z);
      extraGroup.add(sp);
    });
    [[0,0],[1,0],[2,1],[3,1],[3,2],[4,2]].forEach(([pi, li]) => {
      extraGroup.add(createPathTube([new THREE.Vector3(p3[pi][0], 0.9, p3[pi][1]), new THREE.Vector3(l3[li][0], 1.6, l3[li][1])], 0x22c55e, 0.025, 0.75));
    });
  }

  // Feature extraction markers for s07
  if (sceneId === 's07_features_ch1_rev') {
    // Line features along racks
    [[-5.5, -3.75], [2.5, -3.75], [-5.5, 3.75]].forEach(([cx, cz]) => {
      const line = new THREE.Mesh(
        new THREE.BoxGeometry(4.8, 0.09, 0.09),
        new THREE.MeshBasicMaterial({ color: 0xf97316 })
      );
      line.position.set(cx, 0.45, cz);
      extraGroup.add(line);
    });
    // Corner features
    [[-7.9, -3.75], [-3.1, -3.75], [0.1, -3.75], [4.9, -3.75]].forEach(([cx, cz]) => {
      const c = new THREE.Mesh(new THREE.SphereGeometry(0.16, 12, 12), new THREE.MeshBasicMaterial({ color: 0x00f0ff }));
      c.position.set(cx, 0.45, cz);
      extraGroup.add(c);
    });
    // Cylinder pillar highlights
    [[-1.5, 0], [6.8, 0]].forEach(([px, pz]) => {
      const ring = new THREE.Mesh(new THREE.TorusGeometry(0.45, 0.04, 12, 24), new THREE.MeshBasicMaterial({ color: 0x10b981 }));
      ring.rotation.x = Math.PI / 2;
      ring.position.set(px, 0.45, pz);
      extraGroup.add(ring);
    });
  }

  return {
    render(sceneMeta, t, hudEl) {
      const { active: beat, idx: bIdx, frac: bFrac } = beatProgress(sceneMeta, t);
      const cue = beat.cue;
      let hud = '';

      // Default AMR motion & LiDAR
      let rx = -3.0 + Math.sin(t * 0.25) * 3.5;
      let rz = Math.cos(t * 0.22) * 1.6;
      let ryaw = -Math.atan2(-Math.sin(t * 0.22) * 1.6 * 0.22, Math.cos(t * 0.25) * 3.5 * 0.25);

      if (sceneId === 's00_intro') {
        const u = smoothstep(0, sceneMeta.duration, t);
        rx = lerp(-8.5, 4.2, u);
        rz = Math.sin(u * Math.PI * 1.5) * 1.2;
        ryaw = -Math.atan2(Math.cos(u * Math.PI * 1.5) * 1.2 * Math.PI * 1.5, 12.7) * 0.4;
        camera.position.set(rx - 3.6, lerp(1.5, 5.2, u), rz + 5.8);
        camera.lookAt(rx + 1.2, 0.6, rz);

        const c1 = cue === 'story_arc' && bFrac < 0.38;
        const c2 = cue === 'story_arc' && bFrac >= 0.38 && bFrac < 0.70;
        const c3 = cue === 'story_arc' && bFrac >= 0.70;
        hud = `
          <div class="hero-overlay">
            <div class="hero-kicker" style="${fadeStyle(t * 1.5)}">26EARE301 · AUTONOMOUS MOBILE ROBOTS</div>
            <div class="hero-title" style="${fadeStyle((t - 0.3) * 1.4)}">AUTONOMOUS MOBILE ROBOTS<br><span style="color:#38bdf8;">COMPLETE UNIT II EXPLAINED</span></div>
            <div class="hero-rule"></div>
            <div class="hero-sub" style="${fadeStyle((t - 0.6) * 1.3)}">Mapping · Path Planning · Autonomous Navigation</div>
            ${cue === 'story_arc' ? `
              <div class="story-cards" style="${fadeStyle(bFrac * 4)}">
                <div class="story-card ${c1 ? 'active' : ''}">
                  <div class="story-num">Chapter 1</div>
                  <div class="story-h">1. Build a Map</div>
                  <div class="story-p">Metric & topological maps, occupancy grids, log-odds Bayes updates, SLAM & loop closure.</div>
                </div>
                <div class="story-card ${c2 ? 'active' : ''}">
                  <div class="story-num">Chapter 2</div>
                  <div class="story-h">2. Plan & Avoid</div>
                  <div class="story-p">Global & local planning, Dijkstra, A*, RRT*, potential fields, DWA, costmaps & Nav2.</div>
                </div>
                <div class="story-card ${c3 ? 'active' : ''}">
                  <div class="story-num">Chapter 3</div>
                  <div class="story-h">3. Execute & Coordinate</div>
                  <div class="story-p">Hybrid architectures, behaviours, FSMs, VDA 5050 fleets & industrial safety layers.</div>
                </div>
              </div>
            ` : ''}
          </div>`;
      } else if (sceneId === 's01_ch1_intro') {
        camera.position.set(lerp(-6, -2, t / sceneMeta.duration), 4.2, 7.5);
        camera.lookAt(1.5, 0.6, -0.5);
        if (cue === 'chapter_card') {
          hud = `<div class="hero-overlay">
            <div class="hero-kicker" style="${fadeStyle(bFrac * 3)}">PART 1 · STUDY NOTES CHAPTER 4</div>
            <div class="hero-title" style="${fadeStyle(bFrac * 3)}">CHAPTER 1<br><span style="color:#38bdf8;">MAPPING &amp; OCCUPANCY GRID METHODS</span></div>
            <div class="hero-rule"></div>
            <div class="hero-sub">How an AMR builds memory of an unknown world</div>
          </div>`;
        } else {
          hud = topBarHTML(sceneMeta, t) + `
            <div class="panel panel-right" style="${fadeStyle(bFrac * 3)}">
              <div class="panel-hdr">4.1 Why a Robot Needs a Map</div>
              <div class="big-heading">A Map <span class="kw">m</span> is the Robot’s Memory</div>
              <div class="sub-copy">Without a map, a robot can only react blindly to instantaneous sensor readings.</div>
              <div class="step-row ${cue === 'map_three_uses' ? 'active' : ''}">
                <span class="tag-pill">1</span><b>Localisation:</b> Compare live LiDAR scans with map to find pose <span class="kw">(x, y, θ)</span>
              </div>
              <div class="step-row ${cue === 'map_three_uses' ? 'active' : ''}">
                <span class="tag-pill">2</span><b>Path Planning:</b> Search the map for a collision-free route to goal
              </div>
              <div class="step-row ${cue === 'map_three_uses' ? 'active' : ''}">
                <span class="tag-pill">3</span><b>Mission Execution:</b> Reference named places (<span class="kw-amber">"go to dock 3"</span>)
              </div>
              <div class="eq-box amber" style="margin-top:auto;">
                <div class="eq-label">Two Fundamental Mapping Problems</div>
                <div class="sub-copy" style="font-size:18px;">
                  • <b>Known Poses</b> → Occupancy Grids (Sections 1.4 – 1.6)<br>
                  • <b>Unknown Poses</b> → <span class="kw-amber">SLAM</span> (Simultaneous Localization &amp; Mapping)
                </div>
              </div>
            </div>`;
        }
      } else if (sceneId === 's02_metric_topo_hybrid') {
        const showTopo = cue === 'topo_map' || cue === 'metric_topo_table' || cue === 'hybrid_map';
        if (gridFloor) gridFloor.mesh.visible = cue === 'metric_map' || cue === 'hybrid_map';
        extraGroup.visible = showTopo;

        if (cue === 'hybrid_map') {
          camera.position.set(-1.5, 4.4, 4.8);
          camera.lookAt(-1.5, 0.5, 0);
        } else {
          camera.position.set(-2.5, 8.8, 10.5);
          camera.lookAt(0.8, 0.5, 0);
        }

        const showTable = cue === 'metric_topo_table';
        hud = topBarHTML(sceneMeta, t) + `
          <div class="panel panel-right">
            <div class="panel-hdr">4.2 Metric, Topological &amp; Hybrid Maps</div>
            ${showTable ? `
              <table class="doc-table">
                <tr><th>Feature</th><th>Metric Map</th><th>Topological Map</th></tr>
                <tr class="${bFrac < 0.25 ? 'hi' : ''}"><td><b>What is stored</b></td><td>Exact positions (x, y) in global frame</td><td>Places (nodes) &amp; links (edges)</td></tr>
                <tr><td><b>Typical form</b></td><td>Occupancy grid, landmarks, point cloud</td><td>Graph with optional edge costs</td></tr>
                <tr class="${bFrac >= 0.25 && bFrac < 0.5 ? 'hi' : ''}"><td><b>Memory</b></td><td>Large (grows with area &amp; resolution)</td><td>Small (grows with number of places)</td></tr>
                <tr><td><b>Accuracy / Plan</b></td><td>High geometry; fine docking paths</td><td>No geometry; fast route-level plans</td></tr>
                <tr class="${bFrac >= 0.5 && bFrac < 0.78 ? 'hi' : ''}"><td><b>Weakness</b></td><td>Costly for large areas; sensitive to drift</td><td>No precise motion; places must look distinct</td></tr>
                <tr class="${bFrac >= 0.78 ? 'hi' : ''}"><td><b>Typical use</b></td><td>AMCL localisation, conveyor docking</td><td>Campus, hospital, multi-floor routing</td></tr>
              </table>
              <div class="eq-box green" style="margin-top:auto;">
                <div class="eq-label">Exam Key Idea</div>
                <div class="sub-copy"><b>Metric</b> answers <span class="kw">"where exactly?"</span> · <b>Topological</b> answers <span class="kw-amber">"how are places connected?"</span></div>
              </div>
            ` : `
              ${svgMetricVsTopo(bFrac, cue === 'hybrid_map')}
              <div class="step-row active">
                ${cue === 'metric_map'
                  ? '<span class="tag-pill">METRIC</span> Stores exact geometry <span class="kw">(x, y)</span>, wall positions, and distances (e.g., <span class="kw">3.5 m</span> aisle).'
                  : cue === 'topo_map'
                  ? '<span class="tag-pill amber">TOPOLOGICAL</span> Like a metro map: nodes (<b>Dock, Junction, Aisle</b>) connected by traversable edges.'
                  : '<span class="tag-pill green">HYBRID MAP</span> Global topological graph of rooms + <b>small local metric grid inside each node</b> for precision docking.'}
              </div>
            `}
          </div>`;
      } else if (sceneId === 's03_occupancy_lidar') {
        const u = smoothstep(0.35, sceneMeta.duration * 0.72, t);
        const pose = samplePolyline(explorePts, u);
        rx = pose.x; rz = pose.z; ryaw = pose.yaw;
        if (gridFloor && s03Snapshots) {
          const snapIdx = Math.min(s03Snapshots.length - 1, Math.floor(u * (s03Snapshots.length - 1)));
          const snap = s03Snapshots[snapIdx];
          for (let r = 0; r < gridFloor.rows; r++) {
            for (let c = 0; c < gridFloor.cols; c++) {
              gridFloor.setCell(c, r, snap[r * gridFloor.cols + c]);
            }
          }
          gridFloor.commit();
        }
        camera.position.set(rx - 4.5, 7.6, rz + 7.2);
        camera.lookAt(rx + 1.0, 0.2, rz);

        let nFree = 0, nOcc = 0, nUnk = 0;
        if (gridFloor) {
          for (let i = 0; i < gridFloor.prob.length; i++) {
            if (gridFloor.prob[i] > 0.65) nOcc++;
            else if (gridFloor.prob[i] < 0.35) nFree++;
            else nUnk++;
          }
        }
        hud = topBarHTML(sceneMeta, t) + `
          <div class="panel panel-right">
            <div class="panel-hdr">4.3 Occupancy Grid &amp; Inverse Sensor Model</div>
            <div class="grid-3">
              <div class="step-row"><span class="tag-pill">FREE (p→0)</span><br><b style="font-size:24px;color:#e2e8f0;">${nFree}</b> cells</div>
              <div class="step-row warn"><span class="tag-pill red">OCCUPIED (p→1)</span><br><b style="font-size:24px;color:#fca5a5;">${nOcc}</b> cells</div>
              <div class="step-row"><span class="tag-pill amber">UNKNOWN (0.5)</span><br><b style="font-size:24px;color:#94a3b8;">${nUnk}</b> cells</div>
            </div>
            ${cue === 'inverse_sensor_model'
              ? svgInverseSensorModel(clamp((bFrac * 1.8) % 1.2, 0.1, 1.0)) + `
                <div class="eq-box">
                  <div class="eq-label">Inverse Sensor Model</div>
                  <div class="eq-math">${tex('p(m_i \\mid z_t, x_t)')}</div>
                </div>
                <div class="sub-copy" style="font-size:18px;">• Beam passes through → <span class="kw">FREE (lower p)</span><br>• Beam ends here → <span class="kw-red">OCCUPIED (raise p)</span><br>• Beyond end → unobserved (keep old value)</div>`
              : `<div class="step-row active"><span class="tag-pill">CELL SIZE</span> Typically <b>5 cm</b> square cells storing probability ${tex('p(m_i) \\in [0, 1]')}.</div>
                 <div class="step-row"><span class="tag-pill">ASSUMPTION 1</span> World is <b>static</b> (obstacles don't move during mapping).</div>
                 <div class="step-row"><span class="tag-pill">ASSUMPTION 2</span> Each cell is <b>independent</b> of its neighbours.</div>`}
          </div>`;
      } else if (sceneId === 's04_log_odds_numerical') {
        rx = -4.2; rz = -1.8; ryaw = 0.55;
        camera.position.set(-4.2, 3.8, 3.2);
        camera.lookAt(-2.6, 0.5, -2.5);
        const stepBar = cue === 'worked_example_setup' ? 0 : cue === 'worked_example_calc1' ? 1 : cue === 'worked_example_calc2' ? Math.min(3, 1 + Math.floor(bFrac * 2.5)) : 3;

        let rightBody = '';
        if (cue === 'log_odds_intro' || cue === 'log_odds_formulas') {
          rightBody = `
            <div class="eq-box"><div class="eq-label">Log-Odds Definition</div><div class="eq-math">${tex('l = \\ln\\left(\\frac{p}{1 - p}\\right)')}</div></div>
            <div class="eq-box green"><div class="eq-label">Additive Bayesian Update (With prior p=0.5, l₀ = 0)</div><div class="eq-math">${tex('l_t = l_{t-1} + l_{\\text{inv}} - l_0 \\qquad p = 1 - \\frac{1}{1 + e^l}')}</div></div>
            ${svgLogOdds(cue === 'log_odds_intro' ? 0 : 3)}
            <div class="sub-copy" style="font-size:17px;"><b>Why Log-Odds?</b> (1) Fast additions · (2) Never stuck at 0 or 1 · (3) Unknown is l = 0 · (4) Fair evidence accumulation.</div>`;
        } else {
          const s1 = bIdx >= 3;
          const s2 = bIdx >= 4;
          const s3 = bIdx >= 5;
          rightBody = `
            ${svgLogOdds(stepBar)}
            <div class="step-row ${bIdx === 2 ? 'active' : ''}"><span class="tag-pill">GIVEN</span> Start ${tex('p=0.5 \\Rightarrow l_0=0')}; Hit ${tex('p=0.8')}; Miss ${tex('p=0.3')}. Sequence: <b>hit, miss, hit</b>.</div>
            ${s1 ? `<div class="step-row ${bIdx === 3 ? 'active' : ''}"><span class="tag-pill">STEP 1</span> ${tex('l_{\\text{hit}} = \\ln(0.8/0.2) = 1.386')} ; ${tex('l_{\\text{miss}} = \\ln(0.3/0.7) = -0.847')}</div>` : ''}
            ${s2 ? `<div class="step-row ${bIdx === 4 ? 'active' : ''}"><span class="tag-pill">STEP 2</span> Hit: ${tex('0+1.386=1.386\\ (p=0.80)')} → Miss: ${tex('0.539\\ (p=0.63)')} → Hit: ${tex('\\mathbf{1.925}')}</div>` : ''}
            ${s3 ? `<div class="step-row answer"><span class="tag-pill green">ANSWER</span> ${tex('p = 1 - \\frac{1}{1 + e^{1.925}} = \\mathbf{0.873} > 0.5 \\Rightarrow \\text{OCCUPIED}')} · Sanity: ${tex('0.873 > 0.80')} ✓</div>
                    <div class="step-row warn"><span class="tag-pill red">COMMON MISTAKES</span> Adding probabilities (0.8+0.3…) · Forgetting l₀ ≠ 0 · Forgetting convert back to p.</div>` : ''}`;
        }
        hud = topBarHTML(sceneMeta, t) + `<div class="panel panel-right"><div class="panel-hdr">4.4 Bayesian Update in Log-Odds Form</div>${rightBody}</div>`;
      } else if (sceneId === 's05_slam_loop_closure') {
        const uLoop = smoothstep(sceneMeta.beats[1].local_start, sceneMeta.beats[2].local_start + 3.5, t);
        const pose = samplePolyline(loopPts, uLoop);
        rx = pose.x; rz = pose.z; ryaw = pose.yaw;

        // Drift builds smoothly during beat 1, then snaps closed during beat 2!
        const snapP = cue === 'loop_closure_snap' ? smoothstep(0.18, 0.55, bFrac) : 0;
        const driftScale = (cue === 'slam_formula' ? 0.1 : uLoop) * (1 - snapP);
        if (ghostGroup) {
          ghostGroup.position.set(driftScale * 0.95, 0, driftScale * 0.75);
          ghostGroup.rotation.y = driftScale * 0.14;
        }
        if (ghostPathMesh) {
          ghostPathMesh.scale.set(1 + driftScale * 0.08, 1, 1 + driftScale * 0.08);
          ghostPathMesh.rotation.y = driftScale * 0.10;
        }
        if (loopLinkMesh) loopLinkMesh.visible = cue === 'loop_closure_snap';
        amr.setLedColor(snapP > 0.5 ? 0x10b981 : driftScale > 0.4 ? 0xf59e0b : 0x00e5ff);

        camera.position.set(0.5, 9.5, 11.2);
        camera.lookAt(0, 0.3, 0);

        const driftMeters = (driftScale * 1.32).toFixed(2);
        hud = topBarHTML(sceneMeta, t) + `
          <div class="panel panel-right">
            <div class="panel-hdr">4.5 SLAM &amp; Loop Closure</div>
            <div class="eq-box">
              <div class="eq-label">The SLAM Joint Posterior</div>
              <div class="eq-math">${tex('p(x_{1:t},\\, m \\mid z_{1:t},\\, u_{1:t})')}</div>
            </div>
            <div class="step-row ${cue === 'slam_formula' ? 'active' : ''}">
              <span class="tag-pill">FULL vs ONLINE</span> <b>Full SLAM</b> estimates whole trajectory ${tex('x_{1:t}')} + map; <b>Online SLAM</b> estimates current pose ${tex('x_t')} + map.
            </div>
            <div class="step-row ${cue === 'slam_drift' ? 'warn' : snapP > 0.5 ? 'answer' : ''}">
              <span class="tag-pill ${snapP > 0.5 ? 'green' : 'amber'}">${snapP > 0.5 ? 'LOOP CLOSED!' : 'ODOMETRY DRIFT'}</span>
              Accumulated Drift Error: <b style="font-size:22px;">${driftMeters} m</b>
              <div style="font-size:17px;margin-top:6px;">${snapP > 0.5
                ? 'Robot recognises previously visited junction → constraint snaps and corrects drift all along the entire loop!'
                : 'Odometry slip causes predicted pose and map walls (red wireframe) to drift apart.'}</div>
            </div>
          </div>`;
      } else if (sceneId === 's06_ekf_vs_graphslam') {
        camera.position.set(lerp(-5, 3, t / sceneMeta.duration), 6.2, 8.8);
        camera.lookAt(0.5, 1.0, 0);
        const showTable = cue === 'slam_compare_table';
        hud = topBarHTML(sceneMeta, t) + `
          <div class="panel panel-right">
            <div class="panel-hdr">4.6 EKF-SLAM vs GraphSLAM</div>
            ${showTable ? `
              <table class="doc-table">
                <tr><th>Aspect</th><th>EKF-SLAM</th><th>GraphSLAM</th></tr>
                <tr class="hi"><td><b>Representation</b></td><td>One Gaussian mean &amp; covariance</td><td>Graph of poses/landmarks + edges</td></tr>
                <tr><td><b>Solution</b></td><td>Recursive filter (online, step-by-step)</td><td>Batch least-squares (full SLAM)</td></tr>
                <tr class="hi"><td><b>Cost</b></td><td>Grows as <b>O(n²)</b> with n landmarks</td><td>Sparse; scales to huge maps</td></tr>
                <tr><td><b>Weakness</b></td><td>Linearisation errors; permanent mistakes</td><td>Needs optimiser; heavier per update</td></tr>
                <tr class="hi"><td><b>Used in</b></td><td>Small feature maps; teaching</td><td>Modern LiDAR/visual (slam_toolbox, Cartographer)</td></tr>
              </table>` : `
              <div class="step-row ${cue === 'ekf_slam' ? 'active' : ''}">
                <span class="tag-pill amber">EKF-SLAM</span> Single Gaussian state vector + covariance matrix. <b>Predict</b> (motion) → <b>Correct</b> (landmarks). Cost grows as <b>O(n²)</b>.
              </div>
              <div class="step-row ${cue === 'graph_slam' ? 'active' : ''}">
                <span class="tag-pill">GRAPHSLAM</span> Poses ${tex('x_0..x_4')} &amp; landmarks ${tex('m_1..m_3')} are nodes; odometry ${tex('u')} &amp; observations ${tex('z')} are elastic <b>"springs"</b>.
              </div>
              ${svgGraphSlam(t)}`}
          </div>`;
      } else if (sceneId === 's07_features_ch1_rev') {
        camera.position.set(lerp(-4, 2, t / sceneMeta.duration), 5.0, 8.2);
        camera.lookAt(0, 0.8, 0);
        if (cue === 'ch1_revision') {
          hud = topBarHTML(sceneMeta, t) + `
            <div class="panel panel-center" style="${fadeStyle(bFrac * 4)}">
              <div class="panel-hdr">Chapter 1 Revision Summary — Checklist</div>
              <div class="big-heading">Mapping &amp; Occupancy Grid Methods</div>
              <div class="grid-2">
                <div class="step-row active"><span class="tag-pill">1. MAPS</span> <b>Metric</b> (exact x,y) vs <b>Topological</b> (nodes/links) vs <b>Hybrid</b> (grid inside nodes).</div>
                <div class="step-row active"><span class="tag-pill">2. LOG-ODDS</span> ${tex('l_t = l_{t-1} + l_{\\text{inv}} - l_0')}, unknown ${tex('l=0')}, convert via ${tex('p = 1 - \\frac{1}{1+e^l}')}.</div>
                <div class="step-row active"><span class="tag-pill">3. SLAM</span> Joint posterior ${tex('p(x_{1:t}, m \\mid z_{1:t}, u_{1:t})')}; <b>loop closure</b> removes drift.</div>
                <div class="step-row active"><span class="tag-pill">4. SOLVERS &amp; FEATURES</span> <b>EKF-SLAM</b> ${tex('O(n^2)')} vs sparse <b>GraphSLAM</b>; LiDAR lines/pillars &amp; ORB/SIFT/AprilTags.</div>
              </div>
            </div>`;
        } else {
          hud = topBarHTML(sceneMeta, t) + `
            <div class="panel panel-right">
              <div class="panel-hdr">4.7 Feature Extraction (LiDAR &amp; Cameras)</div>
              <div class="step-row ${cue === 'lidar_camera_features' ? 'active' : ''}">
                <span class="tag-pill">2-D LiDAR</span> <b>Line segments</b> (walls via <span class="kw">split-and-merge</span> or <span class="kw">RANSAC</span>), <b>corners</b>, and cylindrical <b>pillars</b>.
              </div>
              <div class="step-row ${cue === 'lidar_camera_features' ? 'active' : ''}">
                <span class="tag-pill amber">CAMERAS</span> Visual keypoints (<span class="kw-amber">ORB, SIFT</span>) matched across frames + exact fiducial <span class="kw-amber">AprilTags</span>.
              </div>
              <div class="step-row ${cue === 'structured_vs_unstructured' ? 'active' : ''}">
                <span class="tag-pill green">ENVIRONMENTS</span> <b>Structured</b> (factories/warehouses) → straight lines.<br><b>Unstructured</b> (outdoors/farms) → grids, point clouds, visual keypoints.
              </div>
              <div class="eq-box" style="margin-top:auto;">
                <div class="eq-label">3 Properties of a Good Feature</div>
                <div class="sub-copy"><b>Distinctive</b> · <b>Repeatable</b> from different viewpoints · <b>Cheap</b> to detect</div>
              </div>
            </div>`;
        }
      }

      amr.root.position.set(rx, 0, rz);
      amr.root.rotation.y = ryaw;
      amr.wheels.forEach((w) => (w.rotation.z = -t * 5.0));
      if (sceneId !== 's03_occupancy_lidar') {
        amr.updateLidarScan(t, obstacles, 9.0);
      } else {
        amr.updateLidarScan(t, obstacles, 8.5);
      }

      hudEl.innerHTML = hud;
    },
  };
}
