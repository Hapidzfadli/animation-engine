r"""Rebuild the full-size stills with the engine. Run from animation-engine.
.venv\Scripts\python.exe -m stories.jakarta.preview
"""
from pathlib import Path

import cv2
from engine.renderer import Renderer
from engine.review import save
from .city import scene


def main():
    dest = Path(__file__).parent / 'preview'
    dest.mkdir(exist_ok=True)
    renderer = Renderer(scene, 1080)
    panels = {}
    try:
        for shot in scene.shots:
            frame = renderer.draw(round(shot.start * scene.fps), still=True)
            assert frame.shape == (1920, 1080, 3) and frame.std() > 20
            save(dest / (shot.name + '.png'), frame)
            panels[shot.name] = cv2.resize(frame, (396, 704), interpolation=cv2.INTER_AREA)
            print(shot.name, flush=True)
    finally:
        renderer.ctx.release()

    def strip(*names):
        return cv2.hconcat([cv2.copyMakeBorder(panels[name], 3, 3, 3, 3,
                           cv2.BORDER_CONSTANT, value=(45, 30, 22)) for name in names])

    first = strip('koridor', 'taksi', 'warung')
    save(dest / 'jakarta.jpg', first)
    save(dest / 'semua.jpg', cv2.vconcat([first, strip('menara', 'udara', 'aspal')]))


if __name__ == '__main__':
    main()

