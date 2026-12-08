# -*- coding: utf-8 -*-
"""
Step 1 of Audio Pipeline (requires network):
Synthesizes clear English narration beats using Microsoft Neural Edge TTS,
saving MP3 files and word-boundary timestamps into audio/beats/.
"""
import asyncio
import json
import os
import sys

ROOT = r"C:\Users\Arjun\Documents\AMR_Unit2_Video"
sys.path.insert(0, os.path.join(ROOT, "pylibs"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import edge_tts
from narration_plan import SCENES

VOICE = "en-US-AndrewNeural"  # Warm, friendly, clear engineering professor tone
RATE = "-3%"                  # Slightly measured, crystal-clear educational pacing
OUT_DIR = os.path.join(ROOT, "audio", "beats")


async def synth_beat(sem, scene_id, beat):
    base = f"{scene_id}_{beat['id']}"
    mp3_path = os.path.join(OUT_DIR, base + ".mp3")
    meta_path = os.path.join(OUT_DIR, base + ".json")
    if os.path.exists(mp3_path) and os.path.exists(meta_path) and os.path.getsize(mp3_path) > 1000:
        return base, "cached"

    async with sem:
        for attempt in range(4):
            try:
                communicate = edge_tts.Communicate(beat["text"], VOICE, rate=RATE)
                words = []
                with open(mp3_path, "wb") as f:
                    async for chunk in communicate.stream():
                        if chunk["type"] == "audio":
                            f.write(chunk["data"])
                        elif chunk["type"] == "WordBoundary":
                            words.append({
                                "text": chunk["text"],
                                "offset": chunk["offset"] / 1e7,
                                "duration": chunk["duration"] / 1e7,
                            })
                with open(meta_path, "w", encoding="utf-8") as mf:
                    json.dump({"id": base, "words": words}, mf)
                return base, "ok"
            except Exception as exc:
                if attempt == 3:
                    raise RuntimeError(f"Failed TTS for {base}: {exc}")
                await asyncio.sleep(1.5 * (attempt + 1))


async def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    sem = asyncio.Semaphore(4)
    tasks = []
    total_words = 0
    for sc in SCENES:
        for b in sc["beats"]:
            total_words += len(b["text"].split())
            tasks.append(synth_beat(sem, sc["id"], b))
    print(f"Synthesizing {len(tasks)} narration beats ({total_words} words) with {VOICE}...")
    results = await asyncio.gather(*tasks)
    ok = sum(1 for _, st in results if st == "ok")
    cached = sum(1 for _, st in results if st == "cached")
    print(f"Done: {ok} synthesized, {cached} cached.")


if __name__ == "__main__":
    asyncio.run(main())
