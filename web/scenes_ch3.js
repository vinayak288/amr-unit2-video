import * as THREE from 'three';
import {
  clamp,
  lerp,
  smoothstep,
  createIndustrialStudio,
  createAMR,
  buildWarehouseEnvironment,
  buildAssemblyLine,
  createPathTube,
  makeTextSprite,
} from './amr_world.js';
import {
  tex,
  fadeStyle,
  topBarHTML,
  svgArchitectures,
  svgBehaviourModes,
  svgFSM,
  svgFleetManager,
  svgSafetyFields,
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

export function buildCh3Scene(sceneId, threeScene, camera) {
  createIndustrialStudio(threeScene);

  // Assembly line environment for s19_apps_trends_ch3_rev, standard warehouse otherwise
  let assemblyLine = null;
  let obstacles = [];
  if (sceneId === 's19_apps_trends_ch3_rev') {
    assemblyLine = buildAssemblyLine(threeScene);
    // Simple outer walls for LiDAR hits
    obstacles = [
      { minX: -12, maxX: 12, minZ: -9, maxZ: -8.5 },
      { minX: -12, maxX: 12, minZ: 8.5, maxZ: 9 },
    ];
  } else {
    const extraObs = sceneId === 's16_behaviour_fsm' ? [{ x: 1.5, z: 0.4, w: 0.9, d: 0.9, h: 0.85, color: 0xef4444 }] : [];
    const wh = buildWarehouseEnvironment(threeScene, { includeLabels: true, extraObstacles: extraObs });
    obstacles = wh.obstacles;
  }

  const fxGroup = new THREE.Group();
  threeScene.add(fxGroup);

  // Primary AMR
  const mainAmr = createAMR({
    accentColor: 0x00e5ff,
    payload: sceneId === 's19_apps_trends_ch3_rev' ? 'tote' : 'pallet',
    withLidarRays: true,
    numRays: 72,
    withSafetyFields: sceneId === 's18_safety_stopping',
    label: sceneId === 's17_fleet_vda5050' ? 'AMR-01 (VDA)' : '',
  });
  threeScene.add(mainAmr.root);
  mainAmr.attachRaysToScene(threeScene);

  // Multi-AMR Fleet props for s17 & s20
  const fleetRobots = [];
  let rollerDoor = null;
  if (sceneId === 's17_fleet_vda5050' || sceneId === 's20_exam_revision_outro') {
    const configs = [
      { color: 0xf59e0b, payload: 'crate', label: 'AMR-02 (Vendor B)' },
      { color: 0x10b981, payload: 'tote', label: 'AMR-03 (Vendor C)' },
      { color: 0xa855f7, payload: 'none', label: 'AMR-04 (CHARGING)' },
    ];
    configs.forEach((cfg) => {
      const bot = createAMR({ accentColor: cfg.color, payload: cfg.payload, withLidarRays: false, label: cfg.label });
      threeScene.add(bot.root);
      fleetRobots.push(bot);
    });

    // Reserved intersection zone glow on floor
    const zone = new THREE.Mesh(
      new THREE.PlaneGeometry(3.2, 3.2),
      new THREE.MeshBasicMaterial({ color: 0x10b981, transparent: true, opacity: 0.24, side: THREE.DoubleSide })
    );
    zone.rotation.x = -Math.PI / 2;
    zone.position.set(1.5, 0.015, 0);
    fxGroup.add(zone);

    // Automated door frame on right wall
    const frame = new THREE.Mesh(new THREE.BoxGeometry(0.4, 2.8, 3.2), new THREE.MeshStandardMaterial({ color: 0x334155 }));
    frame.position.set(10.5, 1.4, 0);
    rollerDoor = new THREE.Mesh(new THREE.BoxGeometry(0.18, 2.4, 2.6), new THREE.MeshStandardMaterial({ color: 0xf59e0b, metalness: 0.5 }));
    rollerDoor.position.set(10.3, 1.2, 0);
    fxGroup.add(frame, rollerDoor);
  }

  // Stylized human worker in s18 Safety scene (on clear z=1.8 lane)
  let workerGroup = null;
  if (sceneId === 's18_safety_stopping') {
    workerGroup = new THREE.Group();
    workerGroup.position.set(0.6, 0, 1.8);
    const matVest = new THREE.MeshStandardMaterial({ color: 0xfacc15, roughness: 0.5 });
    const matDark = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.7 });
    const matHead = new THREE.MeshStandardMaterial({ color: 0xfde68a, roughness: 0.6 });
    const legs = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.85, 0.22), matDark);
    legs.position.y = 0.425;
    const torso = new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.62, 0.26), matVest);
    torso.position.y = 1.15;
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.14, 16, 16), matHead);
    head.position.y = 1.62;
    const spW = makeTextSprite('HUMAN WORKER', 'rgba(127,29,29,0.9)', '#ef4444', '#fff', 0.52);
    spW.position.set(0, 2.15, 0);
    workerGroup.add(legs, torso, head, spW);
    threeScene.add(workerGroup);
  }

  return {
    render(sceneMeta, t, hudEl) {
      const { active: beat, idx: bIdx, frac: bFrac } = beatProgress(sceneMeta, t);
      const cue = beat.cue;
      let hud = '';

      let rx = -4.0 + Math.sin(t * 0.25) * 3.0;
      let rz = 0;
      let ryaw = 0;

      if (sceneId === 's15_ch3_architectures') {
        const u = smoothstep(0.4, sceneMeta.duration, t);
        rx = lerp(-6.5, 5.5, u);
        rz = Math.sin(u * Math.PI * 2) * 1.1;
        ryaw = -Math.atan2(Math.cos(u * Math.PI * 2) * 1.1 * Math.PI * 2, 12);
        camera.position.set(rx - 3.8, 5.0, rz + 7.2);
        camera.lookAt(rx + 1.5, 0.5, rz);

        if (cue === 'ch3_title') {
          hud = `<div class="hero-overlay">
            <div class="hero-kicker" style="${fadeStyle(bFrac * 3)}">PART 3 · STUDY NOTES CHAPTER 6</div>
            <div class="hero-title" style="${fadeStyle(bFrac * 3)}">CHAPTER 3<br><span style="color:#38bdf8;">AUTONOMOUS NAVIGATION &amp; MISSION EXECUTION</span></div>
            <div class="hero-rule"></div>
            <div class="hero-sub">Architectures · Behaviours · FSMs · Fleet Management · VDA 5050 · Safety</div>
          </div>`;
        } else if (cue === 'arch_reactive_delib') {
          hud = topBarHTML(sceneMeta, t) + `
            <div class="panel panel-right">
              <div class="panel-hdr">6.1 Navigation Architectures</div>
              ${svgArchitectures(t)}
              <div class="step-row active"><span class="tag-pill">REACTIVE</span> Sense → Act (ms response, cleaning robots, traps in dead ends).</div>
              <div class="step-row active"><span class="tag-pill amber">DELIBERATIVE</span> Sense → Model → Plan → Act (optimal on map, slow to react).</div>
            </div>`;
        } else {
          hud = topBarHTML(sceneMeta, t) + `
            <div class="panel panel-right">
              <div class="panel-hdr">6.1 Hybrid Architecture &amp; Comparison</div>
              <table class="doc-table" style="font-size:16px;">
                <tr><th>Property</th><th>Reactive</th><th>Deliberative</th><th>Hybrid (3-Layer)</th></tr>
                <tr><td><b>World model</b></td><td>None</td><td>Full map</td><td>Map + local sensing</td></tr>
                <tr class="hi"><td><b>Response time</b></td><td>Milliseconds</td><td>Seconds</td><td>Fast (reactive layer)</td></tr>
                <tr><td><b>Path quality</b></td><td>Poor, myopic</td><td>Optimal on model</td><td>Near-optimal</td></tr>
                <tr class="hi"><td><b>Surprises</b></td><td>Very well</td><td>Poorly</td><td>Well</td></tr>
                <tr><td><b>Typical robot</b></td><td>Cleaning robot</td><td>Shakey robot</td><td><b>Industrial AMR (Nav2)</b></td></tr>
              </table>
              <div class="eq-box green" style="margin-top:auto;">
                <div class="eq-label">Why Industrial AMRs Use Hybrid</div>
                <div class="sub-copy" style="font-size:18px;">Efficient global aisle routing (<b>Deliberative</b>) + instant obstacle dodging (<b>Reactive</b>), coordinated by an <b>Executive Sequencer</b>.</div>
              </div>
            </div>`;
        }
      } else if (sceneId === 's16_behaviour_fsm') {
        // Animate pick -> load -> blocked -> recovery -> drop -> unload
        const total = sceneMeta.duration;
        const p = clamp(t / total, 0, 1);
        let fsmState = 0;
        if (p < 0.35) { rx = -7.5; rz = -1.8; fsmState = 0; }
        else if (p < 0.50) { const u = (p - 0.35)/0.15; rx = lerp(-7.5, -3.5, u); rz = -1.8; fsmState = 1; }
        else if (p < 0.60) { rx = -3.5; rz = -1.8; fsmState = 2; }
        else if (p < 0.72) { const u = (p - 0.60)/0.12; rx = lerp(-3.5, -0.2, u); rz = lerp(-1.8, 0.2, u); fsmState = 3; }
        else if (p < 0.86) { const u = (p - 0.72)/0.14; rx = lerp(-0.2, 2.8, u); rz = Math.sin(u * Math.PI) * 2.2; fsmState = 5; } // RECOVERY detour!
        else { const u = (p - 0.86)/0.14; rx = lerp(2.8, 5.2, u); rz = lerp(0.2, 2.2, u); fsmState = p > 0.94 ? 4 : 3; }

        mainAmr.setLedColor(fsmState === 5 ? 0xef4444 : fsmState === 2 || fsmState === 4 ? 0x10b981 : 0x00e5ff);
        camera.position.set(rx - 2.8, 4.8, rz + 4.0);
        camera.lookAt(rx + 1.8, 0.4, rz);

        hud = topBarHTML(sceneMeta, t) + `
          <div class="panel panel-right">
            <div class="panel-hdr">6.2 – 6.3 Behaviour-Based Navigation &amp; FSMs</div>
            ${bIdx === 0
              ? svgBehaviourModes(bFrac) + `
                <div class="step-row active"><span class="tag-pill">ARBITRATION</span> Brooks' subsumption: higher priority suppresses lower (avoid-obstacle overrides go-to-goal).</div>
                <div class="step-row active"><span class="tag-pill green">COMMAND FUSION</span> Motor schemas: behaviours output velocity vectors blended via weighted sum.</div>`
              : svgFSM(fsmState) + `
                <div class="step-row ${fsmState === 5 ? 'warn' : 'active'}">
                  <span class="tag-pill ${fsmState === 5 ? 'red' : ''}">${fsmState === 5 ? 'RECOVERY TRIGGERED' : 'MISSION HIERARCHY'}</span>
                  <b>Mission</b> ("move pallet 17") → <b>Tasks</b> (pick, load, drop, unload) → <b>Actions</b>.
                  ${fsmState === 5 ? '<br>Blocked aisle detected → Executive triggers replanning / wait / charger recovery!' : ''}
                </div>`}
          </div>`;
      } else if (sceneId === 's17_fleet_vda5050') {
        const u = (t / sceneMeta.duration);
        rx = lerp(-7.5, 6.5, u); rz = -1.8; ryaw = 0;
        if (fleetRobots.length >= 3) {
          // AMR-02 crosses intersection cleanly after AMR-01 clears
          const u2 = smoothstep(0.1, 0.95, u);
          fleetRobots[0].root.position.set(1.5, 0, lerp(5.2, -5.2, u2));
          fleetRobots[0].root.rotation.y = Math.PI / 2;
          // AMR-03 drives toward automated door
          const u3 = smoothstep(0.0, 0.9, u);
          const x3 = lerp(2.0, 9.2, u3);
          fleetRobots[1].root.position.set(x3, 0, 2.0);
          fleetRobots[1].root.rotation.y = 0;
          if (rollerDoor) rollerDoor.position.y = lerp(1.2, 3.2, smoothstep(5.5, 8.5, x3));
          // AMR-04 routes into charging dock (-8.8, -2.0)
          const u4 = smoothstep(0.15, 0.75, u);
          fleetRobots[2].root.position.set(lerp(-3.5, -8.8, u4), 0, lerp(2.2, -2.0, u4));
          fleetRobots[2].root.rotation.y = Math.PI;
        }
        camera.position.set(-3.2, 10.6, 13.0);
        camera.lookAt(1.8, 0.3, 0);

        hud = topBarHTML(sceneMeta, t) + `
          <div class="panel panel-right">
            <div class="panel-hdr">6.4 Fleet Management &amp; VDA 5050</div>
            ${svgFleetManager(t)}
            <div class="grid-2">
              <div class="step-row active"><span class="tag-pill">1. TASK ALLOCATION</span> Assign by distance, battery &amp; load.</div>
              <div class="step-row active"><span class="tag-pill green">2. TRAFFIC CONTROL</span> Reserve intersections; prevent deadlock.</div>
              <div class="step-row active"><span class="tag-pill amber">3. CHARGING</span> Route idle low-battery AMRs to dock.</div>
              <div class="step-row active"><span class="tag-pill">4. VDA 5050</span> Open interface uniting mixed-vendor fleets!</div>
            </div>
          </div>`;
      } else if (sceneId === 's18_safety_stopping') {
        const u = smoothstep(0.2, sceneMeta.duration * 0.65, t);
        // Approaches worker at (0.6, 1.8) on clear lane and slows smoothly to stop at (-1.8, 1.8)
        rx = lerp(-6.6, -1.8, easeOutQuad(u));
        rz = 1.8;
        const speedRatio = clamp(1.0 - u, 0.05, 1.0);
        mainAmr.updateSafetyFields(1.2 + speedRatio * 1.4, 0.8 + speedRatio * 1.0);
        mainAmr.setLedColor(u > 0.75 ? 0xef4444 : u > 0.45 ? 0xf59e0b : 0x00e5ff);
        camera.position.set(-3.6, 3.6, 4.3);
        camera.lookAt(0.2, 0.5, 1.8);

        if (cue === 'safety_8_layers') {
          hud = topBarHTML(sceneMeta, t) + `
            <div class="panel panel-right">
              <div class="panel-hdr">6.5 Eight-Layer Industrial Safety Stack</div>
              <table class="doc-table" style="font-size:15px;">
                <tr><th>Layer</th><th>Safety Measure</th><th>Function</th></tr>
                <tr class="hi"><td><b>Sensing</b></td><td>Safety LiDAR + 3D cams / bumpers</td><td>Protective/warning fields; overhang detection</td></tr>
                <tr><td><b>Hardware</b></td><td>E-stops, safe torque off, brakes</td><td>Immediate certified stop</td></tr>
                <tr class="hi"><td><b>Software</b></td><td>Speed zones, costmap inflation, DWA</td><td>Maintain safe clearance &amp; limits</td></tr>
                <tr><td><b>System / HMI</b></td><td>Fleet lanes, warning lights &amp; sounds</td><td>Prevent conflicts; alert human workers</td></tr>
                <tr class="hi"><td><b>Process</b></td><td><b>ISO 3691-4 · ISO 13849 PL d · IEC 61496</b></td><td>Certified risk assessment before deployment</td></tr>
              </table>
            </div>`;
        } else {
          hud = topBarHTML(sceneMeta, t) + `
            <div class="panel panel-right">
              <div class="panel-hdr">6.5 Safety Laser Fields &amp; Stopping Distance</div>
              ${svgSafetyFields(speedRatio)}
              <div class="eq-box"><div class="eq-label">Stopping Distance Equation</div><div class="eq-math">${tex('d_{\\text{stop}} = v \\cdot t_r + \\frac{v^2}{2a}')}</div></div>
              <div class="step-row ${cue === 'stopping_distance_calc' ? 'active' : ''}">
                <span class="tag-pill">GIVEN</span> ${tex('v = 1.5\\text{ m/s},\\quad t_r = 0.2\\text{ s},\\quad a = 1.0\\text{ m/s}^2')}
              </div>
              <div class="step-row answer">
                <span class="tag-pill green">ANSWER</span> ${tex('d_{\\text{stop}} = (1.5)(0.2) + \\frac{1.5^2}{2(1.0)} = 0.30 + 1.125 = \\mathbf{1.425\\text{ m}}')}
                <div style="font-size:17px;margin-top:4px;">Protective field must reach at least <b>~1.5 m ahead</b> + safety margin!</div>
              </div>
            </div>`;
        }
      } else if (sceneId === 's19_apps_trends_ch3_rev') {
        if (assemblyLine) assemblyLine.update(t);
        const u = (t * 0.14) % 1;
        rx = lerp(-7.5, 7.5, u); rz = 0.8; ryaw = 0;
        camera.position.set(rx - 2.8, 4.8, 6.8);
        camera.lookAt(rx + 2.2, 0.8, -1.8);

        if (cue === 'ch3_revision') {
          hud = topBarHTML(sceneMeta, t) + `
            <div class="panel panel-center" style="${fadeStyle(bFrac * 4)}">
              <div class="panel-hdr">Chapter 3 Revision Summary — Checklist</div>
              <div class="big-heading">Autonomous Navigation &amp; Mission Execution</div>
              <div class="grid-2">
                <div class="step-row active"><span class="tag-pill">1. ARCHITECTURES</span> <b>Hybrid (3 layers)</b> pairs slow global plan with fast reactive avoidance via an Executive.</div>
                <div class="step-row active"><span class="tag-pill">2. BEHAVIOURS &amp; FSM</span> <b>Arbitration</b> vs <b>Command Fusion</b>; missions run via FSMs with a <b>Recovery</b> branch.</div>
                <div class="step-row active"><span class="tag-pill">3. FLEET &amp; VDA 5050</span> Task allocation, traffic reservation, charging, and <b>VDA 5050</b> interoperability.</div>
                <div class="step-row active"><span class="tag-pill">4. SAFETY</span> Dynamic scanner fields + 8 safety layers; ${tex('d_{\\text{stop}} = v t_r + \\frac{v^2}{2a}')} &amp; <b>ISO 3691-4</b>.</div>
              </div>
            </div>`;
        } else if (cue === 'emerging_trends') {
          hud = topBarHTML(sceneMeta, t) + `
            <div class="panel panel-right">
              <div class="panel-hdr">6.7 Emerging Trends in Mobile Robotics</div>
              <div class="step-row active"><span class="tag-pill">1. LEARNING-BASED</span> Deep RL &amp; imitation learning for dense human crowds.</div>
              <div class="step-row active"><span class="tag-pill green">2. SEMANTIC MAPS</span> Maps recognizing objects &amp; zones (<i>"pallet"</i>, <i>"walkway"</i>).</div>
              <div class="step-row active"><span class="tag-pill amber">3. MOBILE MANIPULATION</span> Robotic arm mounted on AMR (pick + move).</div>
              <div class="step-row active"><span class="tag-pill">4. CLOUD, 5G &amp; DIGITAL TWINS</span> Validating mixed VDA 5050 fleets in 3D simulation first.</div>
            </div>`;
        } else {
          hud = topBarHTML(sceneMeta, t) + `
            <div class="panel panel-right">
              <div class="panel-hdr">6.6 Industrial Applications of AMRs</div>
              <div class="step-row active"><span class="tag-pill">MANUFACTURING</span> Line-side component delivery along automobile assembly lines, WIP transfer &amp; machine tending.</div>
              <div class="step-row active"><span class="tag-pill green">WAREHOUSING</span> Goods-to-person picking, pallet/tote transport &amp; inventory scanning.</div>
              <div class="step-row active"><span class="tag-pill amber">LOGISTICS</span> Cart tuggers, cross-docking &amp; high-speed parcel sorting.</div>
              <div class="step-row active"><span class="tag-pill">SERVICES</span> Hospital medicine/linen delivery, airport &amp; retail assistance.</div>
            </div>`;
        }
      } else if (sceneId === 's20_exam_revision_outro') {
        rx = lerp(-5, 5, t / sceneMeta.duration);
        camera.position.set(0, 7.5, 11.5);
        camera.lookAt(0, 0.5, 0);
        if (fleetRobots.length >= 3) {
          fleetRobots[0].root.position.set(1.5, 0, Math.sin(t * 0.6) * 3);
          fleetRobots[1].root.position.set(-4.0, 0, 2.2);
          fleetRobots[2].root.position.set(5.0, 0, -2.0);
        }

        if (cue === 'master_formula_sheet') {
          hud = topBarHTML(sceneMeta, t) + `
            <div class="panel panel-center">
              <div class="panel-hdr">Examination Formula Sheet — Complete Unit II</div>
              <table class="doc-table" style="font-size:17px;">
                <tr><th>Topic</th><th>Governing Equation</th></tr>
                <tr><td><b>Log-odds &amp; Convert Back</b></td><td>${tex('l = \\ln\\frac{p}{1-p}, \\qquad p = 1 - \\frac{1}{1 + e^l}')}</td></tr>
                <tr class="hi"><td><b>Occupancy Grid Update</b></td><td>${tex('l_t = l_{t-1} + l_{\\text{inv}} - l_0 \\quad (l_0=0\\text{ for }p=0.5)')}</td></tr>
                <tr><td><b>SLAM Posterior</b></td><td>${tex('p(x_{1:t},\\, m \\mid z_{1:t},\\, u_{1:t})')}</td></tr>
                <tr class="hi"><td><b>Dijkstra Relaxation &amp; A*</b></td><td>${tex('d(v) = \\min(d(v),\\, d(u)+w(u,v)) \\qquad f(n) = g(n) + h(n)')}</td></tr>
                <tr><td><b>Potential Field &amp; Repulsion</b></td><td>${tex('\\mathbf{F} = -\\nabla U,\\; \\mathbf{F}_{\\text{att}}=-k_{\\text{att}}(\\mathbf{q}-\\mathbf{q}_{\\text{goal}}),\\; |\\mathbf{F}_{\\text{rep}}|=\\eta(\\frac{1}{\\rho}-\\frac{1}{\\rho_0})\\frac{1}{\\rho^2}')}</td></tr>
                <tr class="hi"><td><b>DWA Velocity Objective</b></td><td>${tex('G(v,\\omega) = \\alpha\\cdot\\text{heading} + \\beta\\cdot\\text{dist} + \\gamma\\cdot\\text{vel}\\;\\text{over } V_s \\cap V_a \\cap V_d')}</td></tr>
                <tr><td><b>Safety Stopping Distance</b></td><td>${tex('d_{\\text{stop}} = v\\cdot t_r + \\frac{v^2}{2a}')}</td></tr>
              </table>
              <div class="grid-2" style="gap:10px;margin-top:4px;">
                <div class="step-row" style="font-size:15px;padding:9px 14px;">• <b>Metric vs Topo:</b> exact geometry vs place connectivity</div>
                <div class="step-row" style="font-size:15px;padding:9px 14px;">• <b>Occupancy Grid:</b> additive log-odds; l = 0 means unknown</div>
                <div class="step-row" style="font-size:15px;padding:9px 14px;">• <b>SLAM &amp; Loop Closure:</b> joint map+pose; loop closure removes drift</div>
                <div class="step-row" style="font-size:15px;padding:9px 14px;">• <b>Dijkstra / A* / DWA:</b> cheapest node; heuristic h; safe reachable (v,ω)</div>
                <div class="step-row" style="font-size:15px;padding:9px 14px;">• <b>Potential Field:</b> attract to goal, repel obstacles; beware local minima</div>
                <div class="step-row" style="font-size:15px;padding:9px 14px;">• <b>Hybrid &amp; Nav2:</b> global plan + reactive avoidance + costmap inflation</div>
                <div class="step-row" style="font-size:15px;padding:9px 14px;">• <b>Fleet &amp; Safety:</b> VDA 5050 fleet control; scanner fields &amp; ISO 3691-4</div>
                <div class="step-row" style="font-size:15px;padding:9px 14px;">• <b>Exam Tip:</b> state formula, units, substitution &amp; one-line sanity check!</div>
              </div>
            </div>`;
        } else if (cue === 'exam_strategy') {
          hud = topBarHTML(sceneMeta, t) + `
            <div class="panel panel-center">
              <div class="panel-hdr">Exam Scoring Strategy — Top Marks Checklist</div>
              <div class="grid-2">
                <div class="panel" style="position:static;">
                  <div class="big-heading" style="font-size:26px;color:#38bdf8;">4 Moves for Theory Answers</div>
                  <ul class="bullet-list" style="margin-top:14px;">
                    <li><b>1. Define</b> the term precisely in 1–2 crisp lines.</li>
                    <li><b>2. Draw</b> a neat, cleanly labelled block or path diagram.</li>
                    <li><b>3. Write</b> the governing equation or algorithm steps.</li>
                    <li><b>4. Conclude</b> with one sentence on what it gives the robot.</li>
                  </ul>
                </div>
                <div class="panel" style="position:static;">
                  <div class="big-heading" style="font-size:26px;color:#34d399;">5 Moves for Numericals</div>
                  <ul class="bullet-list" style="margin-top:14px;">
                    <li><b>1. List givens</b> explicitly with SI units.</li>
                    <li><b>2. Write formula</b> symbolically before plugging numbers.</li>
                    <li><b>3. Substitute</b> step-by-step clearly.</li>
                    <li><b>4. Compute</b> final value with units &amp; decision (e.g. Occupied).</li>
                    <li><b>5. Sanity check</b> in one short line!</li>
                  </ul>
                </div>
              </div>
            </div>`;
        } else {
          hud = `<div class="hero-overlay">
            <div class="hero-kicker" style="${fadeStyle(bFrac * 3)}">26EARE301 · UNIT II COMPLETE</div>
            <div class="hero-title" style="${fadeStyle(bFrac * 3)}">MAP · PLAN · NAVIGATE<br><span style="color:#38bdf8;">ALL THE BEST FOR YOUR EXAMS!</span></div>
            <div class="hero-rule"></div>
            <div class="hero-sub">Based on Unit-II Study Notes · KLE Technological University</div>
          </div>`;
        }
      }

      mainAmr.root.position.set(rx, 0, rz);
      mainAmr.root.rotation.y = ryaw;
      mainAmr.wheels.forEach((w) => (w.rotation.z = -t * 5.0));
      mainAmr.updateLidarScan(t, obstacles, 8.8);
      hudEl.innerHTML = hud;
    },
  };
}

function easeOutQuad(t) {
  return 1 - (1 - clamp(t, 0, 1)) * (1 - clamp(t, 0, 1));
}
