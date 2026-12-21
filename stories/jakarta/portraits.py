"""Still portraits without subtitles, using exactly the lighting and wardrobe of the draft."""
from pathlib import Path

from engine.renderer import Renderer
from engine.review import save
from .scene import scene, STOP


def main():
    out=Path(__file__).parent/'preview'
    out.mkdir(exist_ok=True)
    r=Renderer(scene,1080)
    try:
        for name,t in [('kabin-depan',.65),('kabin-beni',2.61),('kabin-jali',3.86),
                       ('kabin-udin',STOP+.28),('kabin-koper',6.43),('kabin-truk',10.78)]:
            save(out/(name+'.png'),r.draw(round(t*scene.fps),still=True))
    finally:
        r.ctx.release()


if __name__=='__main__':
    main()

