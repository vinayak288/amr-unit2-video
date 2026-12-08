import sys, os, subprocess, time, json, math, hashlib, importlib
import numpy as np, scipy.io.wavfile as wf
from scipy.signal import butter, lfilter
from lib import *

ROOT = '/home/claude/amr'; SEG = ROOT + '/seg'; TTSD = ROOT + '/tts'; OUT = '/mnt/user-data/outputs'
for d in (SEG, TTSD, OUT): os.makedirs(d, exist_ok=True)
SR = 44100; FPS = 30; LEAD = 0.7; GAP = 0.4; TAIL = 1.1
for m in ('scenes1', 'scenes2', 'scenes3', 'scenes4'):
    if os.path.exists(f'{ROOT}/{m}.py'): importlib.import_module(m)

PRON = [("AMRs", "A M Rs"), ("AMR", "A M R"), ("LiDAR", "lie-dar"), ("lidar", "lie-dar"), ("SLAM", "slam"), ("A*", "A star"),
        ("RRT*", "R R T star"), ("RRT", "R R T"), ("DWA", "D W A"), ("DWB", "D W B"), ("EKF", "E K F"), ("ROS 2", "R O S two"),
        ("Nav2", "Nav two"), ("AMCL", "A M C L"), ("Dijkstra's", "Dike-struh's"), ("Dijkstra", "Dike-struh"), ("RANSAC", "ran-sack"),
        ("ORB", "orb"), ("SIFT", "sift"), ("AprilTags", "April tags"), ("WMS", "W M S"), ("VDA 5050", "V D A fifty fifty"),
        ("ISO 3691-4", "I S O three six nine one dash four"), ("ISO 13849", "I S O thirteen eight four nine"), ("IEC 61496", "I E C six one four nine six"),
        ("KLE", "K L E"), ("BT ", "B T "), ("5G", "five G"), ("2-D", "two D"), ("3-D", "three D"), ("m/s²", "metres per second squared"),
        ("m/s", "metres per second"), (" Hz", " hertz"), ("√2", "root two"), ("MES", "M E S"), ("PL d", "performance level d")]


def speech(s):
    for a, b in PRON: s = s.replace(a, b)
    return s


def split_line(l):
    return (l.split('||') + [None])[:2] if '||' in l else (l, None)


def chunks(cap, maxc=150):
    words = cap.split(); out = []; cur = ''
    for w in words:
        if len(cur) + len(w) + 1 > maxc and cur: out.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
        if cur.endswith(('.', ':', ';', '?')) and len(cur) > maxc * 0.55: out.append(cur); cur = ''
    if cur: out.append(cur)
    return out


def tts_one(text):
    h = hashlib.md5(text.encode()).hexdigest()[:12]; p = f'{TTSD}/{h}.wav'
    if not os.path.exists(p):
        open('/tmp/_t.txt', 'w').write(text)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'flite=textfile=/tmp/_t.txt:voice=slt', '-af',
                        'atempo=1.0,aresample=44100,highpass=f=100,equalizer=f=2800:t=q:w=1:g=2,aecho=0.8:0.85:40:0.10', '-ac', '1', p], check=True)
    return p


def timing():
    tj = f'{ROOT}/timing.json'; T = json.load(open(tj)) if os.path.exists(tj) else {}
    for sc in REG:
        lines = [split_line(l) for l in sc['lines']]
        key = hashlib.md5(json.dumps(lines).encode()).hexdigest()[:8]
        if sc['id'] in T and T[sc['id']]['key'] == key: continue
        S, E, W_, caps = [], [], [], []; t = LEAD
        for cap, sp in lines:
            p = tts_one(speech(sp if sp else cap)); sr, d = wf.read(p); dur = len(d) / sr
            S.append(t); E.append(t + dur); W_.append(p); t += dur + GAP; caps.append(cap if not sp else cap)
        tot = math.ceil((E[-1] + TAIL) * FPS) / FPS
        T[sc['id']] = dict(key=key, S=S, E=E, T=tot, wav=W_, caps=[c for c, _ in lines])
    json.dump(T, open(tj, 'w'))
    return T


def cap_schedule(tm):
    out = []
    for s, e, cap in zip(tm['S'], tm['E'], tm['caps']):
        if cap.startswith('~'): continue
        ch = chunks(cap); tot = sum(len(c) for c in ch); t = s
        for c in ch:
            d = (e - s) * len(c) / tot; out.append((t, t + d + 0.12, wrap(c))); t += d
    return out


def render_scene(sc, tm, path):
    S, E, T = tm['S'], tm['E'], tm['T']; n = int(round(T * FPS)); xx = X(S, E, T); sched = cap_schedule(tm)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-tune', 'animation', '-crf', '24', '-pix_fmt', 'yuv420p', path + '.tmp.mp4'], stdin=subprocess.PIPE)
    base = bg('grid')
    for i in range(n):
        t = i / FPS; img = base.copy(); c = Canvas(img)
        sc['fn'](c, t, xx)
        caps = next((l for a, b, l in sched if a <= t < b), None)
        chrome(c, sc, caps, t, T, notitle=xx.st.get('notitle', False))
        transition(img, t, T)
        p.stdin.write(img.data)
    p.stdin.close(); p.wait(); os.replace(path + '.tmp.mp4', path)


def cmd_render(limit, only):
    tm = timing(); t0 = time.time(); done = 0
    for sc in REG:
        if only and sc['id'] not in only: continue
        path = f"{SEG}/{sc['id']}.mp4"
        if os.path.exists(path): continue
        if time.time() - t0 > limit: break
        ts = time.time(); render_scene(sc, tm[sc['id']], path); done += 1
        print(f"rendered {sc['id']} T={tm[sc['id']]['T']:.1f}s in {time.time()-ts:.0f}s", flush=True)
    left = [s['id'] for s in REG if not os.path.exists(f"{SEG}/{s['id']}.mp4")]
    print('remaining', len(left), left[:6])


# ---------------- audio synthesis ----------------
rs = np.random.RandomState(1)
def _fade(y, a=0.02, b=0.05):
    n = len(y); y = y.copy(); na = int(a * SR); nb = int(b * SR)
    if na: y[:na] *= np.linspace(0, 1, na)
    if nb: y[-nb:] *= np.linspace(1, 0, nb)
    return y
def sfx_whoosh(d=0.9):
    n = int(d * SR); b, a = butter(2, [250 / (SR / 2), 3200 / (SR / 2)], 'band'); y = lfilter(b, a, rs.randn(n)); y /= np.abs(y).max()
    env = np.sin(np.pi * np.linspace(0, 1, n)) ** 2; ch = np.sin(2 * np.pi * np.cumsum(np.linspace(180, 1500, n)) / SR) * 0.3
    return (y * 0.5 + ch) * env * 0.45
def sfx_ping(d=0.4):
    n = int(d * SR); t = np.arange(n) / SR; ph = 2 * np.pi * (2600 * t - 4000 * np.minimum(t, 0.15) ** 2 * 0.5 / 0.15 * 0.15 * 6)
    y = np.sin(2 * np.pi * (2400 * t - 7000 * t ** 2)) * np.exp(-t * 16); k = int(0.11 * SR); y[k:] += 0.3 * y[:-k]; return y * 0.35
def sfx_scan(d):
    n = int(d * SR); t = np.arange(n) / SR; y = (np.sin(2 * np.pi * 320 * t) + 0.4 * np.sin(2 * np.pi * 640 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t))
    tk = (np.sin(2 * np.pi * 2000 * t) * (np.mod(t, 0.25) < 0.012)) * 0.6
    return _fade((y * 0.09 + tk * 0.12), 0.4, 0.5)
def sfx_motor(d):
    n = int(d * SR); t = np.arange(n) / SR; y = np.sin(2 * np.pi * 85 * t + 0.6 * np.sin(2 * np.pi * 2.5 * t)) + 0.5 * np.sin(2 * np.pi * 170 * t) + 0.15 * np.sin(2 * np.pi * 510 * t)
    return _fade(y * 0.075, 0.5, 0.6)
def sfx_blip(f=900):
    n = int(0.09 * SR); t = np.arange(n) / SR; return _fade(np.sin(2 * np.pi * f * t) * 0.22, 0.003, 0.04)
def sfx_chime():
    out = np.zeros(int(1.0 * SR)); 
    for i, f in enumerate((660, 880, 1320)):
        t = np.arange(int(0.8 * SR)) / SR; y = np.sin(2 * np.pi * f * t) * np.exp(-t * 5) * 0.2; k = int(i * 0.1 * SR); out[k:k + len(y)] += y[:len(out) - k]
    return out
def sfx_alarm():
    n = int(0.55 * SR); t = np.arange(n) / SR; y = np.sin(2 * np.pi * 1000 * t) * ((np.mod(t, 0.27) < 0.12)); return _fade(y * 0.16, 0.005, 0.02)
def sfx_tick():
    n = int(0.02 * SR); return rs.randn(n) * np.exp(-np.arange(n) / (0.004 * SR)) * 0.12


def music(loop_s=64):
    n = loop_s * SR; t = np.arange(n) / SR; out = np.zeros((n, 2), np.float32)
    chords = [(220.0, 261.63, 329.63, 392.0), (174.61, 220.0, 261.63, 329.63), (261.63, 329.63, 392.0, 493.88), (196.0, 246.94, 293.66, 392.0)]
    seg = loop_s // 4; ns = seg * SR
    for ci, ch in enumerate(chords):
        tt = np.arange(ns + 3 * SR) / SR; pad = np.zeros(len(tt))
        for f in ch:
            for det in (-0.7, 0.0, 0.7): pad += np.sin(2 * np.pi * (f + det) * tt) + 0.3 * np.sin(2 * np.pi * 2 * (f + det) * tt)
        pad += 1.2 * np.sin(2 * np.pi * (ch[0] / 2) * tt)
        env = np.minimum(1, tt / 3.0) * np.minimum(1, (tt[-1] - tt) / 3.0); pad *= env * 0.02
        s0 = ci * ns
        for k in range(len(pad)):
            break
        end = min(s0 + len(pad), n); out[s0:end, 0] += pad[:end - s0]; out[s0:end, 1] += pad[:end - s0]
        w = n - end
        if s0 + len(pad) > n: out[:len(pad) - (n - s0), 0] += pad[n - s0:]; out[:len(pad) - (n - s0), 1] += pad[n - s0:]
    scale = [0, 3, 7, 10, 12, 15, 19]; base = 440.0
    for i in range(int(loop_s / 0.5)):
        if (i * 7 + i // 3) % 4 == 0: continue
        f = base * 2 ** (scale[(i * 5 + i // 4) % 7] / 12) * (1 if i % 8 < 4 else 0.5)
        tt = np.arange(int(1.2 * SR)) / SR; y = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 4) * 0.035
        s0 = int(i * 0.5 * SR); e = min(s0 + len(y), n); out[s0:e, i % 2] += y[:e - s0]
    for i in range(0, loop_s * 2):  # soft pulse
        s0 = int(i * 0.5 * SR); tt = np.arange(int(0.25 * SR)) / SR; y = np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 12) * 0.05
        e = min(s0 + len(y), n); out[s0:e] += y[:e - s0, None]
    return out


def put(track, sig, t0):
    s0 = int(t0 * SR)
    if s0 >= len(track): return
    e = min(s0 + len(sig), len(track)); track[s0:e] += sig[:e - s0]


def cmd_audio():
    tm = timing(); mus = music().astype(np.float32); ML = len(mus); off = 0; out = open(f'{ROOT}/audio.raw', 'wb')
    total = sum(tm[s['id']]['T'] for s in REG); gpos = 0
    for si, sc in enumerate(REG):
        m = tm[sc['id']]; n = int(round(m['T'] * SR)); narr = np.zeros(n + SR * 6, np.float32); sfx = np.zeros(n + SR * 6, np.float32)
        for s_, p in zip(m['S'], m['wav']):
            sr, d = wf.read(p); put(narr, d.astype(np.float32) / 32768 * 1.5, s_)
        put(sfx, sfx_whoosh(), 0.0)
        for ev in sc['sfx']:
            k = ev[0]
            if k == 'scan': put(sfx, sfx_scan(ev[2] - ev[1]), ev[1])
            elif k == 'motor': put(sfx, sfx_motor(ev[2] - ev[1]), ev[1])
            else: put(sfx, dict(ping=sfx_ping, blip=sfx_blip, chime=sfx_chime, alarm=sfx_alarm, tick=sfx_tick, whoosh=sfx_whoosh)[k](), ev[1])
        narr = narr[:n]; sfx = sfx[:n]
        idx = (gpos + np.arange(n)) % ML; mu = mus[idx]
        blk = 1024; nb = n // blk + 1; pad = np.pad(narr, (0, nb * blk - n)); rms = np.sqrt((pad.reshape(nb, blk) ** 2).mean(1))
        tgt = np.where(rms > 0.01, 0.35, 1.0); g = np.convolve(np.pad(tgt, 12, mode='edge'), np.ones(25) / 25, mode='valid')[:nb]
        gain = np.interp(np.arange(n), np.arange(nb) * blk + blk / 2, g).astype(np.float32)
        if si == len(REG) - 1:
            fo = min(int(3 * SR), n); gain[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)
        mix = (narr + sfx * 0.9)[:, None] + mu * gain[:, None] * 0.75
        mix = np.tanh(mix * 1.1) * 0.95; out.write((mix * 32767).astype(np.int16).tobytes()); gpos += n; off += m['T']
    out.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', f'{ROOT}/audio.raw', f'{ROOT}/audio.wav'], check=True)
    os.remove(f'{ROOT}/audio.raw'); print('audio ok', total)


def fmt(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60; return f'{h:02d}:{m:02d}:{int(s):02d},{int((s % 1) * 1000):03d}'


def cmd_mux(name='AMR_Unit-II_Complete_Explained.mp4'):
    tm = timing(); off = 0.0; srt = []; chap = []; n = 1; lastch = None; lst = []
    names = {0: 'Introduction', 1: 'Chapter 1 - Mapping and Occupancy Grid Methods', 2: 'Chapter 2 - Path Planning for Mobile Robots',
             3: 'Chapter 3 - Autonomous Navigation and Mission Execution', 4: 'Numerical Problem Demonstrations', 5: 'Exam Revision and Conclusion'}
    for sc in REG:
        m = tm[sc['id']]; lst.append(f"file '{SEG}/{sc['id']}.mp4'")
        if sc['ch'] != lastch: chap.append([off, sc['ch']]); lastch = sc['ch']
        for a, b, lines in cap_schedule(m): srt.append(f"{n}\n{fmt(off + a)} --> {fmt(off + min(b, m['T']))}\n{' '.join(lines)}\n"); n += 1
        off += m['T']
    open(f'{ROOT}/list.txt', 'w').write('\n'.join(lst)); open(f'{OUT}/AMR_Unit-II_subtitles.srt', 'w').write('\n'.join(srt))
    meta = ';FFMETADATA1\ntitle=Autonomous Mobile Robots - Complete Unit II Explained\n'
    for i, (t0, ch) in enumerate(chap):
        t1 = chap[i + 1][0] if i + 1 < len(chap) else off
        meta += f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={int(t0*1000)}\nEND={int(t1*1000)}\ntitle={names[ch]}\n'
    open(f'{ROOT}/meta.txt', 'w').write(meta)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{ROOT}/list.txt', '-i', f'{ROOT}/audio.wav', '-i', f'{ROOT}/meta.txt',
                    '-map', '0:v', '-map', '1:a', '-map_metadata', '2', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{OUT}/{name}'], check=True)
    print('muxed', off, os.path.getsize(f'{OUT}/{name}') / 1e6, 'MB')


def cmd_frame(ids, fracs, out):
    tm = timing(); import cv2
    tiles = []
    for sid0 in ids:
        sid, _, f0 = sid0.partition('@'); sc = next(s for s in REG if s['id'] == sid); m = tm[sid]
        for fr in ([float(f0)] if f0 else fracs):
            t = m['T'] * fr; img = bg('grid').copy(); c = Canvas(img); xx = X(m['S'], m['E'], m['T']); sc['fn'](c, t, xx)
            caps = next((l for a, b, l in cap_schedule(m) if a <= t < b), None); chrome(c, sc, caps, t, m['T'], xx.st.get('notitle', False))
            tiles.append(cv2.resize(img, (960, 540), interpolation=cv2.INTER_AREA))
    rows = [np.hstack(tiles[i:i + 2] + ([np.zeros_like(tiles[0])] if len(tiles[i:i + 2]) < 2 else [])) for i in range(0, len(tiles), 2)]
    cv2.imwrite(out, cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR))


if __name__ == '__main__':
    a = sys.argv[1]
    if a == 'tts': timing(); print('total', sum(timing()[s['id']]['T'] for s in REG))
    elif a == 'render': cmd_render(float(sys.argv[2]), sys.argv[3:])
    elif a == 'audio': cmd_audio()
    elif a == 'mux': cmd_mux()
    elif a == 'frame': cmd_frame(sys.argv[2].split(','), [float(x) for x in sys.argv[3].split(',')], sys.argv[4])
    elif a == 'list':
        tm = timing()
        for s in REG: print(s['id'], round(tm[s['id']]['T'], 1))
