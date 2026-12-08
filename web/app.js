import * as THREE from 'three';
import { buildCh1Scene } from './scenes_ch1.js';
import { buildCh2Scene } from './scenes_ch2.js';
import { buildCh3Scene } from './scenes_ch3.js';

const canvas = document.getElementById('gl');
const hudEl = document.getElementById('hud');
const curtainEl = document.getElementById('curtain');

const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: true,
  powerPreference: 'high-performance',
  preserveDrawingBuffer: true,
});
renderer.setSize(1920, 1080, false);
renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;

const camera = new THREE.PerspectiveCamera(44, 16 / 9, 0.1, 120);

let timeline = null;
let currentSceneId = null;
let currentThreeScene = null;
let currentCtrl = null;

async function init() {
  const resp = await fetch('/timeline.json');
  timeline = await resp.json();
  window.TIMELINE = timeline;
  window.APP_READY = true;
}

function buildSceneController(sceneId) {
  const sc = new THREE.Scene();
  const ch1Ids = new Set([
    's00_intro', 's01_ch1_intro', 's02_metric_topo_hybrid', 's03_occupancy_lidar',
    's04_log_odds_numerical', 's05_slam_loop_closure', 's06_ekf_vs_graphslam', 's07_features_ch1_rev',
  ]);
  const ch2Ids = new Set([
    's08_ch2_hierarchy_graph', 's09_dijkstra_demo', 's10_astar_comparison',
    's11_rrt_rrtstar', 's12_potential_field', 's13_dwa', 's14_costmaps_nav2_rev',
  ]);

  let ctrl;
  if (ch1Ids.has(sceneId)) ctrl = buildCh1Scene(sceneId, sc, camera);
  else if (ch2Ids.has(sceneId)) ctrl = buildCh2Scene(sceneId, sc, camera);
  else ctrl = buildCh3Scene(sceneId, sc, camera);
  return { sc, ctrl };
}

window.renderSceneFrame = function (sceneId, frameIdxInScene) {
  if (!timeline) throw new Error('Timeline not loaded');
  const meta = timeline.scenes.find((s) => s.id === sceneId);
  if (!meta) throw new Error(`Unknown sceneId: ${sceneId}`);

  if (currentSceneId !== sceneId) {
    currentSceneId = sceneId;
    const built = buildSceneController(sceneId);
    currentThreeScene = built.sc;
    currentCtrl = built.ctrl;
  }

  const fps = timeline.fps || 30;
  const localT = frameIdxInScene / fps;
  currentCtrl.render(meta, localT, hudEl);

  // Smooth transition curtain at scene edges (0.35s fade-in, 0.35s fade-out)
  const fadeDur = 0.35;
  let fadeOpacity = 0;
  if (localT < fadeDur) {
    fadeOpacity = 1 - localT / fadeDur;
  } else if (meta.duration - localT < fadeDur) {
    fadeOpacity = 1 - (meta.duration - localT) / fadeDur;
  }
  curtainEl.style.opacity = Math.max(0, Math.min(1, fadeOpacity)).toFixed(3);

  renderer.render(currentThreeScene, camera);
};

init();
