import * as THREE from 'three';

// Deterministic PRNG & Math Utilities
export function mulberry32(a) {
  return function () {
    let t = (a += 0x6d2b79f5);
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const smoothstep = (e0, e1, x) => {
  const t = clamp((x - e0) / Math.max(1e-6, e1 - e0), 0, 1);
  return t * t * (3 - 2 * t);
};
export const easeOutCubic = (t) => 1 - Math.pow(1 - clamp(t, 0, 1), 3);
export const easeInOutCubic = (t) => {
  t = clamp(t, 0, 1);
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
};

// Procedural industrial floor texture
function createFloorTexture() {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 512;
  const ctx = canvas.getContext('2d');
  ctx.fillStyle = '#0d1522';
  ctx.fillRect(0, 0, 512, 512);

  // Subtle metallic grid
  ctx.strokeStyle = 'rgba(56, 189, 248, 0.14)';
  ctx.lineWidth = 2;
  for (let i = 0; i <= 512; i += 64) {
    ctx.beginPath(); ctx.moveTo(i, 0); ctx.lineTo(i, 512); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, i); ctx.lineTo(512, i); ctx.stroke();
  }
  ctx.strokeStyle = 'rgba(56, 189, 248, 0.05)';
  ctx.lineWidth = 1;
  for (let i = 0; i <= 512; i += 16) {
    ctx.beginPath(); ctx.moveTo(i, 0); ctx.lineTo(i, 512); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, i); ctx.lineTo(512, i); ctx.stroke();
  }
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(24, 24);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// Create floating crisp label sprite
export function makeTextSprite(text, bg = 'rgba(10, 18, 32, 0.88)', border = '#38bdf8', fg = '#f8fafc', scale = 1.0) {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 128;
  const ctx = canvas.getContext('2d');
  ctx.clearRect(0, 0, 512, 128);

  // Rounded rect
  const r = 18;
  ctx.fillStyle = bg;
  ctx.strokeStyle = border;
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.roundRect(12, 14, 488, 100, r);
  ctx.fill();
  ctx.stroke();

  ctx.fillStyle = fg;
  ctx.font = '700 42px "Segoe UI", system-ui, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, 256, 65);

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  const mat = new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: true });
  const sp = new THREE.Sprite(mat);
  sp.scale.set(2.1 * scale, 0.52 * scale, 1);
  return sp;
}

export function createIndustrialStudio(scene) {
  scene.background = new THREE.Color(0x070c14);
  scene.fog = new THREE.FogExp2(0x070c14, 0.018);

  const hemi = new THREE.HemisphereLight(0x93c5fd, 0x0f172a, 0.85);
  scene.add(hemi);

  const key = new THREE.DirectionalLight(0xf8fafc, 1.85);
  key.position.set(14, 24, 16);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  key.shadow.camera.near = 2;
  key.shadow.camera.far = 70;
  key.shadow.camera.left = -22;
  key.shadow.camera.right = 22;
  key.shadow.camera.top = 22;
  key.shadow.camera.bottom = -22;
  key.shadow.bias = -0.0005;
  scene.add(key);

  const rimCyan = new THREE.DirectionalLight(0x22d3ee, 0.9);
  rimCyan.position.set(-16, 10, -14);
  scene.add(rimCyan);

  const rimAmber = new THREE.DirectionalLight(0xf59e0b, 0.45);
  rimAmber.position.set(12, 6, -18);
  scene.add(rimAmber);

  const floorTex = createFloorTexture();
  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(90, 90),
    new THREE.MeshStandardMaterial({
      map: floorTex,
      roughness: 0.42,
      metalness: 0.25,
    })
  );
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  scene.add(floor);

  return { floor, key, hemi };
}

// Consistent Signature Industrial AMR ("SYRAX-II" Style)
export function createAMR(opts = {}) {
  const {
    accentColor = 0x00e5ff,
    payload = 'none',
    withLidarRays = true,
    numRays = 90,
    withSafetyFields = false,
    label = '',
  } = opts;

  const root = new THREE.Group();

  const matChassis = new THREE.MeshStandardMaterial({ color: 0x1b2433, metalness: 0.65, roughness: 0.32 });
  const matDeck = new THREE.MeshStandardMaterial({ color: 0x334155, metalness: 0.72, roughness: 0.25 });
  const matSteel = new THREE.MeshStandardMaterial({ color: 0x94a3b8, metalness: 0.85, roughness: 0.2 });
  const matRubber = new THREE.MeshStandardMaterial({ color: 0x111827, metalness: 0.1, roughness: 0.85 });
  const matAmber = new THREE.MeshStandardMaterial({ color: 0xf59e0b, metalness: 0.3, roughness: 0.4 });
  const matLed = new THREE.MeshStandardMaterial({
    color: accentColor,
    emissive: accentColor,
    emissiveIntensity: 1.5,
    roughness: 0.2,
  });

  // Main chassis body (0.95m long x 0.68m wide x 0.28m tall)
  const base = new THREE.Mesh(new THREE.BoxGeometry(0.96, 0.22, 0.68), matChassis);
  base.position.y = 0.17;
  base.castShadow = true;
  base.receiveShadow = true;
  root.add(base);

  // Top brushed payload deck
  const deck = new THREE.Mesh(new THREE.BoxGeometry(0.88, 0.04, 0.62), matDeck);
  deck.position.y = 0.30;
  deck.castShadow = true;
  root.add(deck);

  // Glowing LED waist strip
  const ledStrip = new THREE.Mesh(new THREE.BoxGeometry(0.98, 0.032, 0.70), matLed);
  ledStrip.position.y = 0.22;
  root.add(ledStrip);

  // Safety yellow corner bumpers
  const corners = [
    [0.45, 0.32], [0.45, -0.32], [-0.45, 0.32], [-0.45, -0.32]
  ];
  corners.forEach(([cx, cz]) => {
    const b = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.11, 0.09), matAmber);
    b.position.set(cx, 0.11, cz);
    root.add(b);
  });

  // Differential drive wheels (left/right)
  const wheelGeo = new THREE.CylinderGeometry(0.105, 0.105, 0.06, 20);
  wheelGeo.rotateX(Math.PI / 2);
  const rimGeo = new THREE.CylinderGeometry(0.06, 0.06, 0.065, 12);
  rimGeo.rotateX(Math.PI / 2);

  const wheels = [];
  [-0.35, 0.35].forEach((wz) => {
    const wg = new THREE.Group();
    wg.position.set(0, 0.105, wz);
    const tire = new THREE.Mesh(wheelGeo, matRubber);
    const rim = new THREE.Mesh(rimGeo, matSteel);
    wg.add(tire, rim);
    root.add(wg);
    wheels.push(wg);
  });

  // Omni casters front & back
  [-0.36, 0.36].forEach((cx) => {
    const c = new THREE.Mesh(new THREE.SphereGeometry(0.045, 12, 12), matSteel);
    c.position.set(cx, 0.045, 0);
    root.add(c);
  });

  // Front depth camera bar (+X is forward)
  const camBar = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.055, 0.26), matChassis);
  camBar.position.set(0.47, 0.27, 0);
  root.add(camBar);
  [-0.07, 0.07].forEach((lz) => {
    const lens = new THREE.Mesh(
      new THREE.CylinderGeometry(0.018, 0.018, 0.02, 12),
      new THREE.MeshStandardMaterial({ color: 0x38bdf8, emissive: 0x0284c7, emissiveIntensity: 1.2 })
    );
    lens.rotation.z = Math.PI / 2;
    lens.position.set(0.50, 0.27, lz);
    root.add(lens);
  });

  // 360° LiDAR Mast & Turret
  const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.085, 0.08, 20), matDeck);
  mast.position.set(0.28, 0.35, 0);
  root.add(mast);

  const lidarHead = new THREE.Group();
  lidarHead.position.set(0.28, 0.42, 0);
  const turret = new THREE.Mesh(new THREE.CylinderGeometry(0.068, 0.068, 0.075, 24), matChassis);
  const scanRing = new THREE.Mesh(
    new THREE.CylinderGeometry(0.071, 0.071, 0.022, 24),
    new THREE.MeshStandardMaterial({ color: 0x00f0ff, emissive: 0x00f0ff, emissiveIntensity: 2.0 })
  );
  const visor = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.03, 0.04), matSteel);
  visor.position.x = 0.055;
  lidarHead.add(turret, scanRing, visor);
  root.add(lidarHead);

  // Payload variants
  const payloadGroup = new THREE.Group();
  payloadGroup.position.set(-0.08, 0.32, 0);
  if (payload === 'pallet' || payload === 'crate') {
    const pal = new THREE.Mesh(
      new THREE.BoxGeometry(0.56, 0.05, 0.48),
      new THREE.MeshStandardMaterial({ color: 0x92400e, roughness: 0.8 })
    );
    pal.position.y = 0.025;
    pal.castShadow = true;
    payloadGroup.add(pal);
    const box = new THREE.Mesh(
      new THREE.BoxGeometry(0.46, 0.34, 0.40),
      new THREE.MeshStandardMaterial({ color: 0xd97706, roughness: 0.65 })
    );
    box.position.y = 0.22;
    box.castShadow = true;
    payloadGroup.add(box);
  } else if (payload === 'tote') {
    const tote = new THREE.Mesh(
      new THREE.BoxGeometry(0.50, 0.24, 0.42),
      new THREE.MeshStandardMaterial({ color: 0x0284c7, roughness: 0.45, metalness: 0.2 })
    );
    tote.position.y = 0.12;
    tote.castShadow = true;
    payloadGroup.add(tote);
  } else if (payload === 'arm') {
    const baseRing = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.13, 0.10, 16), matSteel);
    baseRing.position.y = 0.05;
    const arm1 = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.42, 0.08), matAmber);
    arm1.position.set(0, 0.28, 0);
    arm1.rotation.z = -0.35;
    const arm2 = new THREE.Mesh(new THREE.BoxGeometry(0.065, 0.36, 0.065), matSteel);
    arm2.position.set(0.18, 0.52, 0);
    arm2.rotation.z = 0.75;
    payloadGroup.add(baseRing, arm1, arm2);
  }
  root.add(payloadGroup);

  // Live 2D LiDAR laser fan rays + endpoint dots
  let rayLines = null;
  let hitPoints = null;
  if (withLidarRays) {
    const linePos = new Float32Array(numRays * 2 * 3);
    const lineGeo = new THREE.BufferGeometry();
    lineGeo.setAttribute('position', new THREE.BufferAttribute(linePos, 3));
    const lineMat = new THREE.LineBasicMaterial({
      color: 0x00f0ff,
      transparent: true,
      opacity: 0.38,
    });
    rayLines = new THREE.LineSegments(lineGeo, lineMat);
    rayLines.frustumCulled = false;

    const ptPos = new Float32Array(numRays * 3);
    const ptGeo = new THREE.BufferGeometry();
    ptGeo.setAttribute('position', new THREE.BufferAttribute(ptPos, 3));
    const ptMat = new THREE.PointsMaterial({
      color: 0x38bdf8,
      size: 0.11,
      transparent: true,
      opacity: 0.9,
    });
    hitPoints = new THREE.Points(ptGeo, ptMat);
    hitPoints.frustumCulled = false;
  }

  // Optional Safety Laser Fields (outer amber warning, inner red protective)
  let warningMesh = null;
  let protectiveMesh = null;
  if (withSafetyFields) {
    const wGeo = new THREE.RingGeometry(0.4, 1.0, 32, 1, -Math.PI * 0.42, Math.PI * 0.84);
    wGeo.rotateX(-Math.PI / 2);
    warningMesh = new THREE.Mesh(
      wGeo,
      new THREE.MeshBasicMaterial({ color: 0xf59e0b, transparent: true, opacity: 0.40, side: THREE.DoubleSide, depthWrite: false })
    );
    warningMesh.position.set(0.32, 0.03, 0);
    root.add(warningMesh);

    const pGeo = new THREE.RingGeometry(0.35, 1.0, 32, 1, -Math.PI * 0.38, Math.PI * 0.76);
    pGeo.rotateX(-Math.PI / 2);
    protectiveMesh = new THREE.Mesh(
      pGeo,
      new THREE.MeshBasicMaterial({ color: 0xef4444, transparent: true, opacity: 0.58, side: THREE.DoubleSide, depthWrite: false })
    );
    protectiveMesh.position.set(0.32, 0.04, 0);
    root.add(protectiveMesh);
  }

  let labelSprite = null;
  if (label) {
    labelSprite = makeTextSprite(label, 'rgba(8, 15, 28, 0.88)', '#22d3ee', '#f8fafc', 0.52);
    labelSprite.position.set(0, 1.05, 0);
    root.add(labelSprite);
  }

  return {
    root,
    lidarHead,
    ledStrip,
    matLed,
    wheels,
    payloadGroup,
    rayLines,
    hitPoints,
    numRays,
    warningMesh,
    protectiveMesh,
    setLedColor(hex) {
      matLed.color.setHex(hex);
      matLed.emissive.setHex(hex);
    },
    attachRaysToScene(scene) {
      if (rayLines) scene.add(rayLines);
      if (hitPoints) scene.add(hitPoints);
    },
    setRaysVisible(vis) {
      if (rayLines) rayLines.visible = vis;
      if (hitPoints) hitPoints.visible = vis;
    },
    updateLidarScan(t, obstacles, maxRange = 9.0, worldY = 0.42) {
      lidarHead.rotation.y = t * 8.0;
      if (!rayLines || !hitPoints) return [];
      const rx = root.position.x + Math.cos(root.rotation.y) * 0.28;
      const rz = root.position.z - Math.sin(root.rotation.y) * 0.28;
      const lPos = rayLines.geometry.attributes.position.array;
      const pPos = hitPoints.geometry.attributes.position.array;
      const hits = [];

      for (let i = 0; i < numRays; i++) {
        const ang = (i / numRays) * Math.PI * 2 + root.rotation.y;
        const dx = Math.cos(ang);
        const dz = -Math.sin(ang);
        let bestT = maxRange;
        let hitSomething = false;

        for (let k = 0; k < obstacles.length; k++) {
          const ob = obstacles[k];
          // Ray vs Axis-Aligned Box in XZ
          const t1 = (ob.minX - rx) / (Math.abs(dx) < 1e-6 ? 1e-6 : dx);
          const t2 = (ob.maxX - rx) / (Math.abs(dx) < 1e-6 ? 1e-6 : dx);
          const t3 = (ob.minZ - rz) / (Math.abs(dz) < 1e-6 ? 1e-6 : dz);
          const t4 = (ob.maxZ - rz) / (Math.abs(dz) < 1e-6 ? 1e-6 : dz);
          const tmin = Math.max(Math.min(t1, t2), Math.min(t3, t4));
          const tmax = Math.min(Math.max(t1, t2), Math.max(t3, t4));
          if (tmax >= 0 && tmin <= tmax && tmin > 0.15 && tmin < bestT) {
            bestT = tmin;
            hitSomething = true;
          }
        }

        const hx = rx + dx * bestT;
        const hz = rz + dz * bestT;
        const idx6 = i * 6;
        lPos[idx6] = rx; lPos[idx6 + 1] = worldY; lPos[idx6 + 2] = rz;
        lPos[idx6 + 3] = hx; lPos[idx6 + 4] = worldY; lPos[idx6 + 5] = hz;

        const idx3 = i * 3;
        pPos[idx3] = hx;
        pPos[idx3 + 1] = hitSomething ? worldY : -50;
        pPos[idx3 + 2] = hz;

        hits.push({ rx, rz, hx, hz, dist: bestT, hit: hitSomething, ang });
      }
      rayLines.geometry.attributes.position.needsUpdate = true;
      hitPoints.geometry.attributes.position.needsUpdate = true;
      return hits;
    },
    updateSafetyFields(warnScale, protScale) {
      if (warningMesh) warningMesh.scale.set(warnScale, 1, warnScale);
      if (protectiveMesh) protectiveMesh.scale.set(protScale, 1, protScale);
    },
  };
}

// Industrial Pallet Rack builder + returns obstacle AABB list for raycasting
export function buildWarehouseEnvironment(scene, options = {}) {
  const { includeLabels = true, extraObstacles = [] } = options;
  const group = new THREE.Group();
  const obstacles = []; // { minX, maxX, minZ, maxZ }

  const matUpright = new THREE.MeshStandardMaterial({ color: 0x1e40af, metalness: 0.6, roughness: 0.35 });
  const matBeam = new THREE.MeshStandardMaterial({ color: 0xea580c, metalness: 0.4, roughness: 0.45 });
  const matCrate = new THREE.MeshStandardMaterial({ color: 0xb45309, roughness: 0.75 });
  const matCardboard = new THREE.MeshStandardMaterial({ color: 0xd6b37c, roughness: 0.85 });
  const matWall = new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.3, roughness: 0.6 });
  const matStripe = new THREE.MeshStandardMaterial({ color: 0xfacc15, emissive: 0x713f12, emissiveIntensity: 0.3 });

  function addRack(cx, cz, lenX, lenZ, tiers = 2, tag = '') {
    const r = new THREE.Group();
    r.position.set(cx, 0, cz);
    const h = tiers * 1.45 + 0.3;

    // 4 upright posts
    const xs = [-lenX / 2 + 0.08, lenX / 2 - 0.08];
    const zs = [-lenZ / 2 + 0.08, lenZ / 2 - 0.08];
    xs.forEach((px) => {
      zs.forEach((pz) => {
        const post = new THREE.Mesh(new THREE.BoxGeometry(0.11, h, 0.11), matUpright);
        post.position.set(px, h / 2, pz);
        post.castShadow = true;
        r.add(post);
      });
    });

    for (let t = 0; t < tiers; t++) {
      const y = 0.35 + t * 1.45;
      const shelf = new THREE.Mesh(new THREE.BoxGeometry(lenX, 0.09, lenZ), matBeam);
      shelf.position.y = y;
      shelf.castShadow = true;
      shelf.receiveShadow = true;
      r.add(shelf);

      // Add cargo boxes on shelf
      const nBoxes = Math.max(1, Math.floor(lenX / 1.2));
      for (let b = 0; b < nBoxes; b++) {
        const bx = -lenX / 2 + (b + 0.5) * (lenX / nBoxes);
        const bw = (lenX / nBoxes) * 0.72;
        const bh = 0.65 + ((b + t) % 2) * 0.25;
        const box = new THREE.Mesh(
          new THREE.BoxGeometry(bw, bh, lenZ * 0.78),
          (b + t) % 2 === 0 ? matCardboard : matCrate
        );
        box.position.set(bx, y + 0.045 + bh / 2, 0);
        box.castShadow = true;
        r.add(box);
      }
    }

    if (includeLabels && tag) {
      const sp = makeTextSprite(tag, 'rgba(15, 23, 42, 0.9)', '#f59e0b', '#fef3c7', 0.7);
      sp.position.set(0, h + 0.55, 0);
      r.add(sp);
    }

    group.add(r);
    obstacles.push({
      minX: cx - lenX / 2,
      maxX: cx + lenX / 2,
      minZ: cz - lenZ / 2,
      maxZ: cz + lenZ / 2,
    });
  }

  // Standard industrial warehouse layout around wide central aisle
  addRack(-5.5, -4.8, 4.8, 1.4, 2, 'RACK A1');
  addRack(2.5, -4.8, 4.8, 1.4, 2, 'RACK A2');
  addRack(-5.5, 5.6, 4.8, 1.4, 2, 'RACK B4');
  addRack(2.5, 5.6, 4.8, 1.4, 2, 'PACKING');

  // Outer perimeter walls (keep back & side walls for realistic LiDAR hits)
  const walls = [
    { x: 0, z: -8.8, w: 22, d: 0.5, h: 3.4 },
    { x: 0, z: 8.8, w: 22, d: 0.5, h: 3.4 },
    { x: -10.8, z: 0, w: 0.5, d: 18, h: 3.4 },
    { x: 10.8, z: 0, w: 0.5, d: 18, h: 3.4 },
  ];
  walls.forEach((wl) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(wl.w, wl.h, wl.d), matWall);
    m.position.set(wl.x, wl.h / 2, wl.z);
    m.receiveShadow = true;
    group.add(m);
    obstacles.push({
      minX: wl.x - wl.w / 2,
      maxX: wl.x + wl.w / 2,
      minZ: wl.z - wl.d / 2,
      maxZ: wl.z + wl.d / 2,
    });
  });

  // Structural pillars with safety stripes
  [[-1.5, 0], [6.8, 0]].forEach(([px, pz]) => {
    const pil = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.32, 3.6, 16), matWall);
    pil.position.set(px, 1.8, pz);
    pil.castShadow = true;
    const band = new THREE.Mesh(new THREE.CylinderGeometry(0.33, 0.33, 0.35, 16), matStripe);
    band.position.set(px, 0.45, pz);
    group.add(pil, band);
    obstacles.push({ minX: px - 0.36, maxX: px + 0.36, minZ: pz - 0.36, maxZ: pz + 0.36 });
  });

  // Yellow floor navigation lane markings
  const laneMat = new THREE.MeshBasicMaterial({ color: 0xeab308, transparent: true, opacity: 0.55 });
  const lane1 = new THREE.Mesh(new THREE.PlaneGeometry(18, 0.08), laneMat);
  lane1.rotation.x = -Math.PI / 2; lane1.position.set(0, 0.008, -2.1);
  const lane2 = new THREE.Mesh(new THREE.PlaneGeometry(18, 0.08), laneMat);
  lane2.rotation.x = -Math.PI / 2; lane2.position.set(0, 0.008, 2.1);
  group.add(lane1, lane2);

  // Charging dock bay at (-8.8, -1.8)
  const pad = new THREE.Mesh(
    new THREE.BoxGeometry(1.5, 0.04, 1.5),
    new THREE.MeshStandardMaterial({ color: 0x0f172a, emissive: 0x0284c7, emissiveIntensity: 0.45 })
  );
  pad.position.set(-8.8, 0.02, -2.0);
  group.add(pad);
  if (includeLabels) {
    const csp = makeTextSprite('DOCK / CHARGER', 'rgba(8, 15, 28, 0.9)', '#38bdf8', '#e0f2fe', 0.65);
    csp.position.set(-8.8, 1.3, -2.0);
    group.add(csp);
  }

  extraObstacles.forEach((ob) => {
    const m = new THREE.Mesh(
      new THREE.BoxGeometry(ob.w, ob.h || 1.0, ob.d),
      new THREE.MeshStandardMaterial({ color: ob.color || 0xef4444, roughness: 0.5 })
    );
    m.position.set(ob.x, (ob.h || 1.0) / 2, ob.z);
    m.castShadow = true;
    group.add(m);
    obstacles.push({
      minX: ob.x - ob.w / 2,
      maxX: ob.x + ob.w / 2,
      minZ: ob.z - ob.d / 2,
      maxZ: ob.z + ob.d / 2,
    });
  });

  scene.add(group);
  return { group, obstacles };
}

// 3D Occupancy Grid Floor Overlay using InstancedMesh (blazingly fast!)
export function createOccupancyGridFloor(scene, cols = 44, rows = 36, cellSize = 0.5, originX = -11, originZ = -9) {
  const geo = new THREE.BoxGeometry(cellSize * 0.92, 0.04, cellSize * 0.92);
  const mat = new THREE.MeshStandardMaterial({
    color: 0xffffff,
    roughness: 0.35,
    metalness: 0.15,
    transparent: true,
    opacity: 0.85,
  });
  const count = cols * rows;
  const mesh = new THREE.InstancedMesh(geo, mat, count);
  mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);

  const dummy = new THREE.Object3D();
  const cUnknown = new THREE.Color(0x334155);
  const cFree = new THREE.Color(0xe2e8f0);
  const cOccupied = new THREE.Color(0xef4444);

  const prob = new Float32Array(count).fill(0.5);
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const idx = r * cols + c;
      dummy.position.set(originX + (c + 0.5) * cellSize, 0.025, originZ + (r + 0.5) * cellSize);
      dummy.scale.set(1, 1, 1);
      dummy.updateMatrix();
      mesh.setMatrixAt(idx, dummy.matrix);
      mesh.setColorAt(idx, cUnknown);
    }
  }
  mesh.instanceMatrix.needsUpdate = true;
  mesh.instanceColor.needsUpdate = true;
  scene.add(mesh);

  return {
    mesh,
    cols,
    rows,
    cellSize,
    originX,
    originZ,
    prob,
    setCell(c, r, p) {
      if (c < 0 || c >= cols || r < 0 || r >= rows) return;
      const idx = r * cols + c;
      prob[idx] = p;
      const col = new THREE.Color();
      if (p > 0.65) {
        col.copy(cOccupied);
        dummy.position.set(originX + (c + 0.5) * cellSize, 0.18, originZ + (r + 0.5) * cellSize);
        dummy.scale.set(1, 7.5, 1);
      } else if (p < 0.35) {
        col.copy(cFree);
        dummy.position.set(originX + (c + 0.5) * cellSize, 0.025, originZ + (r + 0.5) * cellSize);
        dummy.scale.set(1, 1, 1);
      } else {
        col.copy(cUnknown);
        dummy.position.set(originX + (c + 0.5) * cellSize, 0.025, originZ + (r + 0.5) * cellSize);
        dummy.scale.set(1, 0.8, 1);
      }
      dummy.updateMatrix();
      mesh.setMatrixAt(idx, dummy.matrix);
      mesh.setColorAt(idx, col);
    },
    commit() {
      mesh.instanceMatrix.needsUpdate = true;
      mesh.instanceColor.needsUpdate = true;
    },
  };
}

// Smooth 3D path ribbon
export function createPathTube(points3, color = 0x38bdf8, radius = 0.06, opacity = 0.9) {
  const curve = new THREE.CatmullRomCurve3(points3);
  const geo = new THREE.TubeGeometry(curve, Math.max(24, points3.length * 10), radius, 8, false);
  const mat = new THREE.MeshStandardMaterial({
    color,
    emissive: color,
    emissiveIntensity: 0.9,
    transparent: opacity < 1,
    opacity,
  });
  return new THREE.Mesh(geo, mat);
}

// Automobile Assembly Line Environment (Chapter 3)
export function buildAssemblyLine(scene) {
  const g = new THREE.Group();
  const matRail = new THREE.MeshStandardMaterial({ color: 0x334155, metalness: 0.7, roughness: 0.3 });
  const matBody = new THREE.MeshStandardMaterial({ color: 0x0ea5e9, metalness: 0.75, roughness: 0.2 });
  const matRobotArm = new THREE.MeshStandardMaterial({ color: 0xf97316, metalness: 0.45, roughness: 0.35 });
  const matJoint = new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.6, roughness: 0.3 });

  // Conveyor belt base
  const conv = new THREE.Mesh(new THREE.BoxGeometry(20, 0.25, 2.2), matRail);
  conv.position.set(0, 0.125, -3.2);
  conv.receiveShadow = true;
  g.add(conv);

  // Car chassis shells on line
  const cars = [];
  [-5.5, 0, 5.5].forEach((cx) => {
    const cg = new THREE.Group();
    cg.position.set(cx, 0.45, -3.2);
    const lower = new THREE.Mesh(new THREE.BoxGeometry(2.8, 0.55, 1.45), matBody);
    const cabin = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.5, 1.3), matBody);
    cabin.position.set(-0.1, 0.48, 0);
    lower.castShadow = true; cabin.castShadow = true;
    cg.add(lower, cabin);
    g.add(cg);
    cars.push(cg);
  });

  // Two articulated 6-DOF industrial welding arms
  const arms = [];
  [-3.2, 2.8].forEach((ax) => {
    const base = new THREE.Group();
    base.position.set(ax, 0, -5.2);
    const ped = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.4, 0.6, 16), matJoint);
    ped.position.y = 0.3;
    const shoulder = new THREE.Group();
    shoulder.position.y = 0.6;
    const upper = new THREE.Mesh(new THREE.BoxGeometry(0.24, 1.35, 0.24), matRobotArm);
    upper.position.y = 0.65;
    upper.castShadow = true;
    const elbow = new THREE.Group();
    elbow.position.y = 1.3;
    const fore = new THREE.Mesh(new THREE.BoxGeometry(0.18, 1.1, 0.18), matRobotArm);
    fore.position.y = 0.55;
    fore.castShadow = true;
    const spark = new THREE.Mesh(
      new THREE.SphereGeometry(0.08, 10, 10),
      new THREE.MeshBasicMaterial({ color: 0xfef08a })
    );
    spark.position.y = 1.15;
    elbow.add(fore, spark);
    shoulder.add(upper, elbow);
    base.add(ped, shoulder);
    g.add(base);
    arms.push({ base, shoulder, elbow, spark });
  });

  // Yellow safety walkway line
  const walk = new THREE.Mesh(
    new THREE.PlaneGeometry(20, 0.12),
    new THREE.MeshBasicMaterial({ color: 0x22c55e, transparent: true, opacity: 0.6 })
  );
  walk.rotation.x = -Math.PI / 2;
  walk.position.set(0, 0.01, 0.8);
  g.add(walk);

  const spLine = makeTextSprite('OEM ASSEMBLY LINE · STATION 01-03', 'rgba(15, 23, 42, 0.9)', '#f97316', '#fff7ed', 0.85);
  spLine.position.set(0, 2.8, -3.2);
  g.add(spLine);

  scene.add(g);
  return {
    group: g,
    arms,
    update(t) {
      arms.forEach((a, i) => {
        a.shoulder.rotation.x = 0.55 + 0.28 * Math.sin(t * 2.1 + i * 1.7);
        a.shoulder.rotation.y = 0.35 * Math.sin(t * 1.3 + i);
        a.elbow.rotation.x = 0.85 + 0.35 * Math.cos(t * 2.6 + i);
        const s = 0.7 + 0.6 * Math.abs(Math.sin(t * 18 + i));
        a.spark.scale.setScalar(s);
      });
    },
  };
}
