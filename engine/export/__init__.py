from functools import lru_cache
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from ..core import ease


def _font(size):
    font = ImageFont.truetype(str(Path(__file__).parents[1] / "fonts" / "Fredoka.ttf"), size)
    font.set_variation_by_name("Bold")
    return font


INK, WHITE, ACCENT = "#130d1c", "#ffffff", "#ffd23a"
NUMBERS = set(
    "nol satu dua tiga empat lima enam tujuh delapan sembilan sepuluh sebelas belas puluh seratus ratus ratusan "
    "seribu ribu ribuan sejuta juta jutaan miliar persen kali setengah".split()
)


def _bare(word):
    return word.lower().strip("\"'.,!?:;…()")


@lru_cache(256)
def _label(line):
    """Draw ((text, accented), ...) on one line with closed letter counters."""
    font = _font(240)
    pad = 40
    base = 200 + round(-font.getbbox("H", anchor="ls")[1] / 2)  # capitals sit on the tile centre
    space = font.getlength(" ") * 1.15
    width = sum(font.getlength(w) for w, _ in line) + space * (len(line) - 1)
    tile = Image.new("RGBA", (round(width) + 2 * pad, 400))
    draw = ImageDraw.Draw(tile)
    spots, x = [], pad
    for w, hot in line:
        spots.append((x, w, hot))
        x += font.getlength(w) + space
    for x, w, _ in spots:
        draw.text((x, base), w, font=font, fill=INK, stroke_width=32, stroke_fill=INK, anchor="ls")
    # The stroke leaves pinholes inside a, o, e. Fill them so the picture cannot show through.
    alpha = np.array(tile.getchannel("A"))
    outer, _ = cv.findContours((alpha > 127).astype("u1"), cv.RETR_EXTERNAL, cv.CHAIN_APPROX_NONE)
    solid = cv.drawContours(np.zeros_like(alpha), outer, -1, 255, cv.FILLED)
    tile = Image.composite(Image.new("RGBA", tile.size, INK), tile, Image.fromarray(solid))
    draw = ImageDraw.Draw(tile)
    for x, w, hot in spots:
        draw.text((x, base), w, font=font, fill=ACCENT if hot else WHITE, anchor="ls")
    # Trim the sides only: a fixed height keeps the baseline still between words.
    box = tile.getbbox()
    return np.array(tile.crop((box[0], 0, box[2], tile.height)))


def caption_groups(words, limit=15, span=0.75):
    """Split words into phrases of one to three, broken at punctuation, pauses and long spans."""
    groups = []
    for i, w in enumerate(words):
        text = w["w"].strip('" ')
        if groups:
            g = groups[-1]
            last = words[g[-1]]
            size = sum(len(words[k]["w"].strip('" ')) + 1 for k in g) + len(text)
            if (
                len(g) < 3
                and size <= limit
                and last["w"].strip('" ')[-1:] not in tuple(".,!?:;…")
                and w["s"] - last["e"] < 0.25
                and w["s"] - words[g[0]]["s"] < span
            ):
                g.append(i)
                continue
        groups.append([i])
    return groups


def caption(frame, t, words, center=0.685, accents=()):
    if not words:
        return
    groups = caption_groups(words)
    n = next((n for n in reversed(range(len(groups))) if words[groups[n][0]]["s"] <= t + 0.016), -1)
    if n < 0 or t > words[groups[n][-1]]["e"] + 0.3:
        return
    hot = {_bare(a) for a in accents}
    line = []
    for i in groups[n]:
        text = words[i]["w"].strip('" ')
        bare = _bare(text)
        if text:
            line.append((text, bare in hot or bare in NUMBERS or text.endswith("!") or any(c.isdigit() for c in bare)))
    if not line:
        return
    im = _label(tuple(line))
    H, W = frame.shape[:2]
    dt = t - words[groups[n][0]]["s"]
    pop = 0.94 + 0.14 * ease(0, 0.044, dt) - 0.08 * ease(0.044, 0.109, dt)
    scale = min(W * 0.00054, W * 0.86 / im.shape[1]) * pop
    w, h = [max(1, round(a * scale)) for a in im.shape[1::-1]]
    data = cv.resize(im, (w, h), interpolation=cv.INTER_AREA if scale < 1 else cv.INTER_CUBIC)
    x = (W - w) // 2
    y = int(center * H) - h // 2
    roi = frame[y : y + h, x : x + w]
    roi[:] = roi + data[:, :, 3:] / 255.0 * (data[:, :, 2::-1].astype(float) - roi)


@lru_cache(8)
def _badge(text, width):
    """Channel pill: play icon + name. Drawn at 3x and shrunk for smooth edges."""
    u = 3 * width / 1080
    font = _font(round(38 * u))
    box = font.getbbox(text)
    w, h = round(68 * u + box[2] - box[0] + 20 * u), round(56 * u)
    tile = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(tile)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(10, 8, 20, 120), outline=(255, 255, 255, 110), width=round(2 * u))
    cx, cy, r = 30 * u, h / 2, 17 * u
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill="#ffcc33", outline="#241726", width=round(3 * u))
    d.polygon([(cx - 5 * u, cy - 8 * u), (cx + 9 * u, cy), (cx - 5 * u, cy + 8 * u)], fill="#241726")
    d.text((58 * u - box[0], cy), text, font=font, fill="white", anchor="lm")
    return np.array(tile.resize((w // 3, h // 3), Image.LANCZOS)).astype(float)


def watermark(frame, text, opacity=0.8):
    W = frame.shape[1]
    im = _badge(text, W)
    h, w = im.shape[:2]
    x, y = round(W * 40 / 1080), round(W * 118 / 1080)
    roi = frame[y : y + h, x : x + w]
    roi[:] = roi + im[:, :, 3:] / 255 * opacity * (im[:, :, 2::-1] - roi)


def render(renderer, voice, frames, dest, cache):
    import subprocess
    from tempfile import TemporaryDirectory
    from time import monotonic

    from ..audio import ffmpeg, mix
    from ..review import decode

    start = monotonic()
    w, h = renderer.w, renderer.h
    cache.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=cache) as tmp:
        audio = Path(tmp) / "mix.wav"
        mix(renderer.scene, voice, frames, audio)
        output = dest.with_suffix(".partial.mp4")
        cmd = [
            ffmpeg(),
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pixel_format",
            "bgr24",
            "-s",
            f"{w}x{h}",
            "-r",
            str(renderer.scene.fps),
            "-i",
            "-",
            "-i",
            str(audio),
            "-c:v",
            "libx264",
            "-preset",
            "fast" if w < 2160 else "slow",
            "-threads",
            "4",
            "-crf",
            "17" if w == 540 else "14",
            "-vf",
            "scale=out_color_matrix=bt709,format=yuv420p",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-movflags",
            "+faststart",
            str(output),
        ]
        try:
            with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
                for i, f in enumerate(frames):
                    if i % 30 == 0:
                        print(f"{i}/{len(frames)} frames | {monotonic() - start:.1f}s", flush=True)
                    pipe.stdin.write(renderer.draw(f).tobytes())
                pipe.stdin.close()
                if pipe.wait():
                    raise RuntimeError("H.264 encode failed")
            levels = decode(output)
            if levels["peak_dbtp"] > -1:
                raise ValueError("True peak exceeds -1 dBTP")
            output.replace(dest)
            print(f"{dest} | {len(frames)} frames | {monotonic() - start:.1f}s")
        finally:
            output.unlink(missing_ok=True)
