"""Render paralel: frame dibagi ke beberapa proses, masing-masing dengan konteks GL sendiri.

Engine membangun ulang dunia di Python untuk setiap eksposur motion blur (5-40 per frame),
jadi satu proses hanya memakai satu inti CPU dan GPU banyak menganggur. Di sini N proses
merender potongan frame berurutan ke segmen H.264 tanpa audio, lalu segmen disambung
(salin aliran, tanpa encode ulang) dan digabung dengan mix audio engine.

Pakai: python colab/parallel_render.py stories/<slug> <kualitas> [jumlah_proses]
"""
import json
import os
import runpy
import subprocess
import sys
from multiprocessing import get_context
from pathlib import Path
from time import monotonic

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
SIZES = {"draft": 540, "preview": 1080, "final": 2160}


def _load(folder):
    from engine.voice import _validate

    scene = runpy.run_path(str(folder / "scene.py"))["scene"]
    words = _validate(json.loads((folder / "words.json").read_text(encoding="utf-8-sig")))
    return scene, words


def _worker(args):
    folder, quality, frames, seg, idx = args
    os.chdir(Path(__file__).resolve().parents[1])
    sys.path.insert(0, str(folder))
    from engine.audio import ffmpeg
    from engine.renderer import Renderer

    scene, words = _load(folder)
    r = Renderer(scene, SIZES[quality], words)
    cmd = [ffmpeg(), "-loglevel", "error", "-y", "-f", "rawvideo", "-pixel_format", "bgr24",
           "-s", f"{r.w}x{r.h}", "-r", str(scene.fps), "-i", "-",
           "-c:v", "libx264", "-preset", "fast" if r.w < 2160 else "medium", "-threads", "2",
           "-crf", "17" if r.w == 540 else "14",
           "-vf", "scale=out_color_matrix=bt709,format=yuv420p",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(seg)]
    start = monotonic()
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
        for i, f in enumerate(frames):
            if i % 30 == 0:
                print(f"[{idx}] {i}/{len(frames)} frames | {monotonic() - start:.1f}s", flush=True)
            pipe.stdin.write(r.draw(f).tobytes())
        pipe.stdin.close()
        if pipe.wait():
            raise RuntimeError(f"segmen {idx} gagal")
    print(f"[{idx}] selesai {len(frames)} frames | {monotonic() - start:.1f}s", flush=True)
    return str(seg)


def main():
    folder = Path(sys.argv[1]).resolve()
    quality = sys.argv[2] if len(sys.argv) > 2 else "preview"
    # Satu proses per vCPU (maks 6): proses bergantian antara Python (bangun dunia) dan GPU,
    # jadi cpu-1 menyia-nyiakan separuh T4 standar (2 vCPU -> hanya 1 proses).
    n = int(sys.argv[3]) if len(sys.argv) > 3 else min(6, os.cpu_count() or 2)
    sys.path.insert(0, str(folder))
    from engine.audio import ffmpeg, mix
    from engine.review import decode

    start = monotonic()
    scene, _ = _load(folder)
    frames = scene.frames()
    if os.environ.get("BATAS"):
        frames = frames[:int(os.environ["BATAS"])]
    out = folder / "out"
    tmp = out / "segmen"
    tmp.mkdir(parents=True, exist_ok=True)
    chunks = [frames[i * len(frames) // n:(i + 1) * len(frames) // n] for i in range(n)]
    jobs = [(folder, quality, list(c), tmp / f"seg{i:02}.mp4", i) for i, c in enumerate(chunks) if c]
    print(f"{len(frames)} frames, {len(jobs)} proses, kualitas {quality}", flush=True)
    with get_context("spawn").Pool(len(jobs)) as pool:
        segs = pool.map(_worker, jobs)
    audio = tmp / "mix.wav"
    mix(scene, folder / "voice.mp3", frames, audio)
    # Sambung lewat MPEG-TS: concat demuxer MP4 pernah merusak batas segmen (NAL size).
    ts = []
    for sp in segs:
        t = Path(sp).with_suffix(".ts")
        subprocess.run([ffmpeg(), "-loglevel", "error", "-y", "-i", sp, "-c", "copy",
                        "-bsf:v", "h264_mp4toannexb", "-f", "mpegts", str(t)], check=True)
        ts.append(str(t))
    dest = out / f"{quality}.mp4"
    part = out / f"{quality}.partial.mp4"
    subprocess.run([ffmpeg(), "-loglevel", "error", "-y", "-i", "concat:" + "|".join(ts), "-i", str(audio),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest",
                    "-movflags", "+faststart", str(part)], check=True)
    levels = decode(part)
    if levels["peak_dbtp"] > -1:
        raise ValueError("True peak exceeds -1 dBTP")
    part.replace(dest)
    print(f"{dest} | {len(frames)} frames | {monotonic() - start:.1f}s", flush=True)


if __name__ == "__main__":
    main()
