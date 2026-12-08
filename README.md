# AMR Unit II — 3D Interactive Visualizer & Documentary Renderer

3D animated educational visualizer and documentary pipeline covering **Autonomous Mobile Robots (Unit II)**:
1. Chapter 1: Mapping & Occupancy Grid Methods
2. Chapter 2: Path Planning for Mobile Robots
3. Chapter 3: Autonomous Navigation & Mission Execution

## Interactive Web Visualizer (`web/`)
The `web/` directory is a self-contained static Three.js + KaTeX application (`web/vendor/` bundles Three.js and KaTeX).
```bash
npx serve web
```

## Video Rendering Pipeline (Local CLI)
Requires Node.js, Python, Puppeteer, and FFmpeg:
```bash
npm install
node scripts/render_video.js
```
