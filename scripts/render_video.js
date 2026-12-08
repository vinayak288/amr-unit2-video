const http = require('http');
const fs = require('fs');
const path = require('path');
const { spawn, execFileSync } = require('child_process');
const puppeteer = require('C:/Users/Arjun/Documents/AMR_Unit2_Video/node_modules/puppeteer-core');
const ffmpegPath = require('C:/Users/Arjun/Documents/AMR_Unit2_Video/node_modules/ffmpeg-static');

const ROOT = 'C:/Users/Arjun/Documents/AMR_Unit2_Video';
const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.woff2': 'font/woff2',
  '.woff': 'font/woff',
  '.ttf': 'font/ttf',
  '.png': 'image/png',
};

function startServer() {
  const server = http.createServer((req, res) => {
    const cleanUrl = decodeURIComponent(req.url.split('?')[0]);
    const rel = cleanUrl === '/' ? 'web/index.html' : cleanUrl.replace(/^\/+/, '');
    const filePath = path.join(ROOT, rel);
    if (fs.existsSync(filePath) && fs.statSync(filePath).isFile()) {
      const ext = path.extname(filePath).toLowerCase();
      res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
      fs.createReadStream(filePath).pipe(res);
    } else {
      res.writeHead(404);
      res.end('Not found: ' + rel);
    }
  });
  return new Promise((resolve) => server.listen(0, '127.0.0.1', () => resolve(server)));
}

async function launchBrowser(workerIdx) {
  const userDir = path.join(ROOT, `chrome_tmp_w${workerIdx}`);
  fs.mkdirSync(userDir, { recursive: true });
  return puppeteer.launch({
    executablePath: CHROME,
    headless: 'new',
    userDataDir: userDir,
    args: [
      '--no-sandbox',
      '--disable-setuid-sandbox',
      '--disable-dev-shm-usage',
      '--enable-webgl',
      '--ignore-gpu-blocklist',
      '--use-gl=angle',
      '--use-angle=d3d11',
      '--window-size=1920,1080',
    ],
  });
}

async function runPreviews(port, timeline) {
  const outDir = path.join(ROOT, 'renders', 'previews');
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await launchBrowser(0);
  const page = await browser.newPage();
  await page.setViewport({ width: 1920, height: 1080, deviceScaleFactor: 1 });
  page.on('pageerror', (err) => console.error('PAGE ERROR:', err.message));
  await page.goto(`http://127.0.0.1:${port}/`, { waitUntil: 'networkidle0' });
  await page.waitForFunction('window.APP_READY === true');

  const targets = [
    ['s00_intro', 0.65],
    ['s02_metric_topo_hybrid', 0.55],
    ['s03_occupancy_lidar', 0.72],
    ['s04_log_odds_numerical', 0.85],
    ['s05_slam_loop_closure', 0.65],
    ['s09_dijkstra_demo', 0.75],
    ['s10_astar_comparison', 0.75],
    ['s12_potential_field', 0.65],
    ['s13_dwa', 0.70],
    ['s14_costmaps_nav2_rev', 0.55],
    ['s15_ch3_architectures', 0.55],
    ['s16_behaviour_fsm', 0.80],
    ['s17_fleet_vda5050', 0.55],
    ['s18_safety_stopping', 0.50],
    ['s19_apps_trends_ch3_rev', 0.30],
    ['s20_exam_revision_outro', 0.25],
  ];

  for (const [sid, frac] of targets) {
    const sc = timeline.scenes.find((s) => s.id === sid);
    const frame = Math.min(sc.frames - 1, Math.max(0, Math.floor(sc.frames * frac)));
    await page.evaluate((id, f) => window.renderSceneFrame(id, f), sid, frame);
    await page.screenshot({ path: path.join(outDir, `${sid}.png`) });
    console.log(`Preview saved: ${sid}.png`);
  }
  await browser.close();
}

function encodeSceneWithFFmpeg(scene, page, client, outMp4) {
  return new Promise(async (resolve, reject) => {
    const tmpMp4 = outMp4 + '.tmp.mp4';
    const ff = spawn(ffmpegPath, [
      '-y', '-f', 'image2pipe', '-vcodec', 'mjpeg', '-r', '30', '-i', '-',
      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'veryfast', '-crf', '18',
      tmpMp4,
    ]);
    let stderr = '';
    ff.stderr.on('data', (d) => { stderr += d.toString(); });
    ff.on('close', (code) => {
      if (code === 0) {
        fs.renameSync(tmpMp4, outMp4);
        resolve();
      } else {
        reject(new Error(`FFmpeg failed (${code}) for ${scene.id}: ${stderr.slice(-400)}`));
      }
    });

    try {
      for (let f = 0; f < scene.frames; f++) {
        await page.evaluate((id, idx) => window.renderSceneFrame(id, idx), scene.id, f);
        const { data } = await client.send('Page.captureScreenshot', {
          format: 'jpeg',
          quality: 92,
          optimizeForSpeed: true,
        });
        const buf = Buffer.from(data, 'base64');
        if (!ff.stdin.write(buf)) {
          await new Promise((r) => ff.stdin.once('drain', r));
        }
      }
      ff.stdin.end();
    } catch (err) {
      ff.kill();
      reject(err);
    }
  });
}

async function renderAllScenes(port, timeline, numWorkers, onlyPart = null) {
  const scenesDir = path.join(ROOT, 'renders', 'scenes');
  fs.mkdirSync(scenesDir, { recursive: true });

  let allowedSet = null;
  if (onlyPart) {
    const pObj = timeline.parts.find((p) => p.name === onlyPart);
    if (!pObj) throw new Error(`Unknown part: ${onlyPart}`);
    allowedSet = new Set(pObj.scene_ids);
  }

  const queue = timeline.scenes.filter((sc) => {
    if (allowedSet && !allowedSet.has(sc.id)) return false;
    const outMp4 = path.join(scenesDir, `${sc.id}.mp4`);
    return !(fs.existsSync(outMp4) && fs.statSync(outMp4).size > 20000);
  }).sort((a, b) => b.frames - a.frames);

  console.log(`Queue has ${queue.length} scenes to render across ${numWorkers} workers.`);
  if (queue.length === 0) return;

  let cursor = 0;
  async function workerLoop(wIdx) {
    const browser = await launchBrowser(wIdx);
    const page = await browser.newPage();
    await page.setViewport({ width: 1920, height: 1080, deviceScaleFactor: 1 });
    page.on('pageerror', (err) => console.error(`[W${wIdx}] PAGE ERROR:`, err.message));
    await page.goto(`http://127.0.0.1:${port}/`, { waitUntil: 'networkidle0' });
    await page.waitForFunction('window.APP_READY === true');
    const client = await page.createCDPSession();

    while (true) {
      const idx = cursor++;
      if (idx >= queue.length) break;
      const sc = queue[idx];
      const outMp4 = path.join(scenesDir, `${sc.id}.mp4`);
      const t0 = Date.now();
      console.log(`[W${wIdx}] Starting ${sc.id} (${sc.frames} frames, ${sc.duration.toFixed(1)}s)...`);
      await encodeSceneWithFFmpeg(sc, page, client, outMp4);
      const sec = (Date.now() - t0) / 1000;
      console.log(`[W${wIdx}] Finished ${sc.id} in ${sec.toFixed(1)}s (${(sc.frames / sec).toFixed(2)} fps)`);
    }
    await browser.close();
  }

  const workers = [];
  for (let w = 0; w < Math.min(numWorkers, queue.length); w++) {
    workers.push(workerLoop(w));
  }
  await Promise.all(workers);
}

function assembleDeliverables(timeline) {
  const scenesDir = path.join(ROOT, 'renders', 'scenes');
  const outMap = {
    chapter_1: path.join(ROOT, 'Chapter_1_Mapping_and_Occupancy_Grid_Methods.mp4'),
    chapter_2: path.join(ROOT, 'Chapter_2_Path_Planning_for_Mobile_Robots.mp4'),
    chapter_3: path.join(ROOT, 'Chapter_3_Autonomous_Navigation_and_Mission_Execution.mp4'),
  };

  const chapterFiles = [];
  for (const part of timeline.parts) {
    const allReady = part.scene_ids.every((id) => fs.existsSync(path.join(scenesDir, `${id}.mp4`)));
    if (!allReady) {
      console.log(`Skipping ${part.name} assembly (missing scene MP4s).`);
      continue;
    }
    const listPath = path.join(scenesDir, `${part.name}_concat.txt`);
    const lines = part.scene_ids.map((id) => `file '${path.join(scenesDir, id + '.mp4').replace(/\\/g, '/')}'`);
    fs.writeFileSync(listPath, lines.join('\n'), 'utf8');

    const videoOnly = path.join(scenesDir, `${part.name}_video.mp4`);
    execFileSync(ffmpegPath, ['-y', '-f', 'concat', '-safe', '0', '-i', listPath, '-c', 'copy', videoOnly], { stdio: 'inherit' });

    const wavPath = path.join(ROOT, 'audio', `${part.name}.wav`);
    const finalMp4 = outMap[part.name];
    execFileSync(
      ffmpegPath,
      ['-y', '-i', videoOnly, '-i', wavPath, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', finalMp4],
      { stdio: 'inherit' }
    );
    console.log(`Assembled ${finalMp4}`);
    chapterFiles.push(finalMp4);
  }

  if (chapterFiles.length === 3) {
    const allSceneIds = timeline.parts.flatMap((p) => p.scene_ids);
    const fullVideoList = path.join(scenesDir, 'full_video_concat.txt');
    fs.writeFileSync(
      fullVideoList,
      allSceneIds.map((id) => `file '${path.join(scenesDir, id + '.mp4').replace(/\\/g, '/')}'`).join('\n'),
      'utf8'
    );
    const fullVideoOnly = path.join(scenesDir, 'full_video.mp4');
    execFileSync(ffmpegPath, ['-y', '-f', 'concat', '-safe', '0', '-i', fullVideoList, '-c', 'copy', fullVideoOnly], { stdio: 'inherit' });

    const fullWav = path.join(ROOT, 'audio', 'full_documentary.wav');
    const fullMp4 = path.join(ROOT, 'Autonomous_Mobile_Robots_Complete_Unit_II_Explained.mp4');
    execFileSync(
      ffmpegPath,
      ['-y', '-i', fullVideoOnly, '-i', fullWav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', fullMp4],
      { stdio: 'inherit' }
    );
    console.log(`Assembled COMPLETE DOCUMENTARY: ${fullMp4}`);
  }
}

async function main() {
  const args = process.argv.slice(2);
  const isPreview = args.includes('--preview');
  const assembleOnly = args.includes('--assemble');
  const workersArg = args.indexOf('--workers');
  const numWorkers = workersArg >= 0 ? parseInt(args[workersArg + 1], 10) : 4;
  const partArg = args.indexOf('--part');
  const onlyPart = partArg >= 0 ? args[partArg + 1] : null;

  const timeline = JSON.parse(fs.readFileSync(path.join(ROOT, 'timeline.json'), 'utf8'));
  if (assembleOnly) {
    assembleDeliverables(timeline);
    return;
  }

  const server = await startServer();
  const port = server.address().port;
  try {
    if (isPreview) {
      await runPreviews(port, timeline);
    } else {
      await renderAllScenes(port, timeline, numWorkers, onlyPart);
      assembleDeliverables(timeline);
    }
  } finally {
    server.close();
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
