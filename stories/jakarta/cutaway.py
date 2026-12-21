"""Side inspection of the same rig with the roof and near door hidden."""
from pathlib import Path


from engine.renderer import Renderer
from engine.review import grid
from .scene import scene, occupants, Shot, Scene


def main():
    shots=[]
    for i,s in enumerate((-1,1)):
        eye=(3.92*s,1.78,.54)
        target=(s*.42,1.24,.065)
        shots.append(Shot(str(s),i,[(t,eye,target,41) for t in (0,2)],
                          light="noon",shadow=((0,1,0),6),rim=.73))
    def animate(m,t):
        occupants(m,.65,open_side=int(m.shot))
    review=Scene(length=2,shots=shots,world=lambda m:None,animate=animate,
                 cast=scene.cast,shader=scene.shader)
    r=Renderer(review,1080)
    try:
        frames=[r.draw(f,still=True) for f in (15,45)]
        grid([("Jali    /    Pengemudi",frames[0]),("Beni    /    Penumpang",frames[1])],
             Path(__file__).parent/'preview/kabin-samping.jpg',2)
    finally:
        r.ctx.release()


if __name__=='__main__':
    main()

