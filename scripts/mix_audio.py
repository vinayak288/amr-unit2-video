# -*- coding: utf-8 -*-
"""
Step 2 of Audio Pipeline (100% offline, runs in sandbox):
1. Decodes TTS beats to 48kHz PCM WAV via ffmpeg-static.
2. Computes exact frame-locked scene and beat timings (30 FPS exact).
3. Synthesizes subtle futuristic documentary background music & subtle SFX.
4. Applies smooth sidechain ducking whenever narration plays.
5. Exports per-chapter WAVs, full WAV, and timeline.json for video sync.
"""
import json
import os
import subprocess
import sys
import wave

ROOT = r"C:\Users\Arjun\Documents\AMR_Unit2_Video"
sys.path.insert(0, os.path.join(ROOT, "pylibs"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import numpy as np
from scipy.signal import butter, filtfilt, lfilter
from narration_plan import SCENES

SR = 48000
FPS = 30
FFMPEG = os.path.join(ROOT, "node_modules", "ffmpeg-static", "ffmpeg.exe")
BEATS_DIR = os.path.join(ROOT, "audio", "beats")


def decode_mp3_to_float(mp3_path):
    wav_tmp = mp3_path[:-4] + ".wav"
    if not os.path.exists(wav_tmp) or os.path.getmtime(wav_tmp) < os.path.getmtime(mp3_path):
        subprocess.run(
            [FFMPEG, "-y", "-i", mp3_path, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", wav_tmp],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
    with wave.open(wav_tmp, "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    # Trim leading/trailing near-silence (< -48dB) gently keeping 40ms padding
    thresh = 0.004
    idx = np.where(np.abs(arr) > thresh)[0]
    if len(idx) > 0:
        pad = int(0.04 * SR)
        s = max(0, idx[0] - pad)
        e = min(len(arr), idx[-1] + pad)
        arr = arr[s:e]
    # Normalize speech RMS to 0.14 (~ -17 dBFS) with soft limiting
    rms = np.sqrt(np.mean(arr ** 2) + 1e-9)
    if rms > 1e-5:
        arr = arr * (0.14 / rms)
    arr = np.tanh(arr * 0.9) / 0.9
    return arr


def make_sfx(kind):
    if kind is None:
        return np.zeros((1, 2), dtype=np.float32)

    if kind == "whoosh":
        dur = 0.75
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        rng = np.random.default_rng(42)
        noise = rng.normal(0, 1, n).astype(np.float32)
        b, a = butter(2, [220 / (SR / 2), 1800 / (SR / 2)], btype="band")
        sw = filtfilt(b, a, noise)
        env = np.sin(np.pi * t / dur) ** 1.8
        thump = np.sin(2 * np.pi * (85 * np.exp(-3 * t)) * t) * np.exp(-7 * t) * 0.45
        sig = (sw * env * 0.35 + thump) * 0.25
        return np.column_stack([sig, sig * 0.96]).astype(np.float32)

    if kind == "lidar_scan":
        dur = 0.65
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        freq = 1200 + 900 * t / dur
        phase = 2 * np.pi * np.cumsum(freq) / SR
        sig = (np.sin(phase) * 0.6 + np.sin(phase * 2.0) * 0.18)
        env = np.sin(np.pi * t / dur) ** 1.6 * np.exp(-1.8 * t)
        sig = sig * env * 0.08
        pan = 0.5 + 0.2 * np.sin(2 * np.pi * 2.5 * t)
        return np.column_stack([sig * (1 - pan * 0.3), sig * (0.7 + pan * 0.3)]).astype(np.float32)

    if kind == "chime":
        dur = 0.7
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        env = np.minimum(t / 0.012, 1.0) * np.exp(-5.5 * t)
        sig = (np.sin(2 * np.pi * 587.33 * t) * 0.55 + np.sin(2 * np.pi * 880.0 * t) * 0.35) * env * 0.11
        return np.column_stack([sig, sig * 0.95]).astype(np.float32)

    if kind == "lock":
        dur = 0.22
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        f1 = np.sin(2 * np.pi * 740 * t) * np.exp(-35 * t)
        f2 = np.sin(2 * np.pi * 1108.73 * np.maximum(t - 0.045, 0)) * np.exp(-28 * np.maximum(t - 0.045, 0)) * (t >= 0.045)
        sig = (f1 * 0.5 + f2 * 0.65) * 0.12
        return np.column_stack([sig, sig]).astype(np.float32)

    if kind == "servo":
        dur = 0.85
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        freq = 140 + 75 * np.sin(np.pi * t / dur)
        phase = 2 * np.pi * np.cumsum(freq) / SR
        sig = (np.sin(phase) + 0.25 * np.sin(phase * 2)) * np.sin(np.pi * t / dur) ** 1.3 * 0.075
        return np.column_stack([sig, sig]).astype(np.float32)

    if kind == "alert":
        dur = 0.42
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        p1 = ((t < 0.11) * np.sin(2 * np.pi * 659.25 * t) * np.exp(-16 * t))
        t2 = np.maximum(t - 0.14, 0)
        p2 = ((t >= 0.14) * np.sin(2 * np.pi * 523.25 * t2) * np.exp(-14 * t2))
        sig = (p1 + p2) * 0.11
        return np.column_stack([sig, sig]).astype(np.float32)

    if kind == "success":
        dur = 1.05
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        freqs = [587.33, 739.99, 880.0, 1174.66]  # D major chord
        sig = np.zeros(n, dtype=np.float32)
        for i, f in enumerate(freqs):
            delay = i * 0.035
            tt = np.maximum(t - delay, 0)
            mask = (t >= delay).astype(np.float32)
            env = np.minimum(tt / 0.015, 1.0) * np.exp(-3.8 * tt)
            sig += np.sin(2 * np.pi * f * tt) * env * mask
        sig *= 0.065
        return np.column_stack([sig, sig * 0.97]).astype(np.float32)

    return np.zeros((1, 2), dtype=np.float32)


def synth_ambient_music(total_samples):
    """Generates a gentle, futuristic educational documentary synth bed."""
    t = np.arange(total_samples, dtype=np.float64) / SR
    # Chord progression in D minor / Dorian (warm, thoughtful, tech):
    # Dm9 -> Bbmaj7 -> C6 -> Asus4/A
    chords = [
        [146.83, 220.00, 261.63, 329.63],  # Dm9
        [116.54, 174.61, 220.00, 293.66],  # Bbmaj7
        [130.81, 196.00, 220.00, 261.63],  # C6
        [110.00, 164.81, 220.00, 293.66],  # Asus4
    ]
    chord_dur = 4.0  # 4 seconds per chord (16-sec loop)
    pad_l = np.zeros(total_samples, dtype=np.float64)
    pad_r = np.zeros(total_samples, dtype=np.float64)

    # Render looping 16s segment and tile cleanly for speed & zero memory spike!
    loop_len = int(16.0 * SR)
    tl = np.arange(loop_len, dtype=np.float64) / SR
    pl = np.zeros(loop_len, dtype=np.float64)
    pr = np.zeros(loop_len, dtype=np.float64)

    for ci, freqs in enumerate(chords):
        s = int(ci * chord_dur * SR)
        e = int((ci + 1) * chord_dur * SR)
        tc = tl[s:e] - ci * chord_dur
        # Crossfade smooth envelope inside chord
        env = np.sin(np.pi * np.clip(tc / chord_dur, 0, 1)) ** 0.35
        # Sub-bass root
        root = freqs[0] * 0.5
        sub = np.sin(2 * np.pi * root * tc) * 0.32
        pl[s:e] += sub * env
        pr[s:e] += sub * env
        for fi, f in enumerate(freqs):
            det = 1.0 + 0.0018 * (fi % 2 * 2 - 1)
            w1 = np.sin(2 * np.pi * f * tc) + 0.25 * np.sin(2 * np.pi * f * 2 * tc) * 0.3
            w2 = np.sin(2 * np.pi * (f * det) * tc + 0.7)
            pl[s:e] += (w1 * 0.16 + w2 * 0.08) * env
            pr[s:e] += (w2 * 0.16 + w1 * 0.08) * env

    # Subtle gentle pulse (100 BPM = 0.6s per step, arpeggio note)
    step_dur = 0.5
    n_steps = int(16.0 / step_dur)
    for st in range(n_steps):
        ci = int((st * step_dur) // chord_dur) % 4
        freqs = chords[ci]
        f = freqs[st % len(freqs)] * 2.0
        s = int(st * step_dur * SR)
        ln = int(0.42 * SR)
        e = min(loop_len, s + ln)
        tp = np.arange(e - s, dtype=np.float64) / SR
        p_env = np.minimum(tp / 0.012, 1.0) * np.exp(-7.5 * tp)
        arp = np.sin(2 * np.pi * f * tp) * p_env * 0.075
        if st % 2 == 0:
            pl[s:e] += arp * 0.85
            pr[s:e] += arp * 0.60
        else:
            pl[s:e] += arp * 0.60
            pr[s:e] += arp * 0.85

    # Warm low-pass filter on the pad loop
    b, a = butter(2, 1350.0 / (SR / 2), btype="low")
    pl = lfilter(b, a, pl)
    pr = lfilter(b, a, pr)

    reps = int(np.ceil(total_samples / loop_len))
    pad_l = np.tile(pl, reps)[:total_samples]
    pad_r = np.tile(pr, reps)[:total_samples]

    # Gentle fade in/out
    fade_n = int(1.5 * SR)
    pad_l[:fade_n] *= np.linspace(0, 1, fade_n)
    pad_r[:fade_n] *= np.linspace(0, 1, fade_n)
    pad_l[-fade_n:] *= np.linspace(1, 0, fade_n)
    pad_r[-fade_n:] *= np.linspace(1, 0, fade_n)

    return np.column_stack([pad_l, pad_r]).astype(np.float32)


def write_wav(path, audio_stereo):
    clipped = np.clip(audio_stereo, -0.98, 0.98)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def main():
    os.makedirs(os.path.join(ROOT, "audio"), exist_ok=True)
    sfx_cache = {k: make_sfx(k) for k in [None, "whoosh", "lidar_scan", "chime", "lock", "servo", "alert", "success"]}

    scene_records = []
    t_cursor = 0.0
    frame_cursor = 0

    decoded_beats = {}
    for sc in SCENES:
        sc_start_frame = frame_cursor
        sc_start_t = sc_start_frame / FPS
        beat_cursor = 0.0
        beat_records = []

        # Small pre-roll at start of each scene for clean transition
        pre_roll = 0.45 if sc["id"] == "s00_intro" else 0.35
        beat_cursor += pre_roll

        for bi, b in enumerate(sc["beats"]):
            key = f"{sc['id']}_{b['id']}"
            mp3_path = os.path.join(BEATS_DIR, key + ".mp3")
            arr = decode_mp3_to_float(mp3_path)
            decoded_beats[key] = arr
            speech_dur = len(arr) / SR
            b_start = beat_cursor
            b_speak_end = b_start + speech_dur
            b_end = b_speak_end + b.get("pause_after", 0.5)
            beat_records.append({
                "id": b["id"],
                "key": key,
                "cue": b["cue"],
                "sfx": b.get("sfx"),
                "local_start": round(b_start, 4),
                "local_speak_end": round(b_speak_end, 4),
                "local_end": round(b_end, 4),
                "global_start": round(sc_start_t + b_start, 4),
                "global_speak_end": round(sc_start_t + b_speak_end, 4),
                "global_end": round(sc_start_t + b_end, 4),
                "text": b["text"],
            })
            beat_cursor = b_end

        # Lock scene duration to exact integer frame count!
        sc_frames = int(np.ceil(beat_cursor * FPS))
        sc_dur = sc_frames / FPS
        sc_end_frame = sc_start_frame + sc_frames

        scene_records.append({
            "id": sc["id"],
            "chapter": sc["chapter"],
            "section": sc["section"],
            "title": sc["title"],
            "start_frame": sc_start_frame,
            "end_frame": sc_end_frame,
            "frames": sc_frames,
            "start": round(sc_start_t, 4),
            "duration": round(sc_dur, 4),
            "end": round(sc_end_frame / FPS, 4),
            "beats": beat_records,
        })
        frame_cursor = sc_end_frame
        t_cursor = frame_cursor / FPS

    total_frames = frame_cursor
    total_dur = total_frames / FPS
    total_samples = int(round(total_dur * SR))
    print(f"Total timeline: {total_dur:.2f}s ({total_dur/60:.2f} min), {total_frames} frames @ {FPS}fps")

    # Assemble voice track & SFX track
    voice = np.zeros((total_samples, 2), dtype=np.float32)
    sfx_track = np.zeros((total_samples, 2), dtype=np.float32)

    for sc in scene_records:
        for b in sc["beats"]:
            arr = decoded_beats[b["key"]]
            s_idx = int(round(b["global_start"] * SR))
            e_idx = min(total_samples, s_idx + len(arr))
            ln = e_idx - s_idx
            voice[s_idx:e_idx, 0] += arr[:ln]
            voice[s_idx:e_idx, 1] += arr[:ln]

            sfx = sfx_cache.get(b["sfx"])
            if sfx is not None and len(sfx) > 1:
                sfx_start = max(0, s_idx - int(0.15 * SR))
                sfx_end = min(total_samples, sfx_start + len(sfx))
                slen = sfx_end - sfx_start
                sfx_track[sfx_start:sfx_end] += sfx[:slen]

    # Generate ambient music & compute smooth speech ducking envelope
    music = synth_ambient_music(total_samples)
    # Envelope of voice energy using downsampled block RMS for ultra-fast smooth ducking
    hop = 240  # 5ms blocks
    n_blocks = int(np.ceil(total_samples / hop))
    v_mono = np.abs(voice[:, 0])
    padded = np.pad(v_mono, (0, n_blocks * hop - total_samples))
    blk_max = padded.reshape(n_blocks, hop).max(axis=1)
    active = (blk_max > 0.015).astype(np.float32)

    # Smooth attack/release envelope at block level (200Hz)
    env = np.zeros(n_blocks, dtype=np.float32)
    cur = 0.0
    att = 1.0 - np.exp(-1.0 / (0.12 * 200))  # 120ms ducking attack
    rel = 1.0 - np.exp(-1.0 / (0.55 * 200))  # 550ms gentle release
    for i in range(n_blocks):
        target = active[i]
        coeff = att if target > cur else rel
        cur += coeff * (target - cur)
        env[i] = cur

    env_full = np.interp(
        np.arange(total_samples, dtype=np.float32),
        np.arange(n_blocks, dtype=np.float32) * hop,
        env
    )
    # Music level: 0.22 when quiet, ducks smoothly down to 0.065 during narration
    duck_gain = (0.22 - 0.155 * env_full)[:, None]
    mix = voice * 0.92 + music * duck_gain + sfx_track * 0.80
    mix = np.tanh(mix * 0.95) / 0.95

    full_wav = os.path.join(ROOT, "audio", "full_documentary.wav")
    write_wav(full_wav, mix)

    # Export per-part WAVs cleanly matching exact scene frame boundaries!
    # Part 1 (Ch 1 + Intro): chapter == 1
    # Part 2 (Ch 2): chapter == 2
    # Part 3 (Ch 3 + Exam Revision): chapter in (3, 4)
    parts = [
        ("chapter_1", [sc for sc in scene_records if sc["chapter"] == 1]),
        ("chapter_2", [sc for sc in scene_records if sc["chapter"] == 2]),
        ("chapter_3", [sc for sc in scene_records if sc["chapter"] in (3, 4)]),
    ]
    for pname, pscenes in parts:
        sf = pscenes[0]["start_frame"]
        ef = pscenes[-1]["end_frame"]
        ss = int(round((sf / FPS) * SR))
        es = min(total_samples, int(round((ef / FPS) * SR)))
        pwav = os.path.join(ROOT, "audio", f"{pname}.wav")
        write_wav(pwav, mix[ss:es])
        print(f"Saved {pname}.wav: {(ef - sf) / FPS:.2f}s ({ef - sf} frames)")

    timeline = {
        "fps": FPS,
        "total_frames": total_frames,
        "total_duration": round(total_dur, 4),
        "parts": [
            {
                "name": pname,
                "start_frame": pscenes[0]["start_frame"],
                "end_frame": pscenes[-1]["end_frame"],
                "scene_ids": [s["id"] for s in pscenes],
            }
            for pname, pscenes in parts
        ],
        "scenes": scene_records,
    }
    with open(os.path.join(ROOT, "timeline.json"), "w", encoding="utf-8") as f:
        json.dump(timeline, f, indent=2)
    print("Saved timeline.json successfully.")


if __name__ == "__main__":
    main()
