"""Standalone cover still. Place the two lines of title type in the 3D scene."""
from math import pi, cos, sin
from pathlib import Path

from engine.camera import Shot, project
from engine.core import V, roll
from engine.renderer import Renderer
from engine.review import save
from engine.scene import Scene
from . import city, film


def make():
    time=39.92
    pos=film.location(time)
    eye=pos+V(-.23,3.19,5.52)
    aim=pos+V(0,2.94,0)
    shot=Shot('cover',0,[(u,eye,aim,54,-3.5) for u in (0,1)],
              rim=.73,shadow=((0,0,-36),85))
    def animate(m,t):
        film.car(m,time)
        e,b,lens,_,focus=project(shot.spline(0.))
        distance=focus*.81
        size=2*lens*distance
        def line(word,y,w,h,k,angle):
            R=b@roll(angle)
            c=e+b@V(0,(.5-y)*size,-distance)
            for depth,offset,radius in [(-.004,-.007,.0058),(-.001,0,.0058)]:
                for j in range(12):
                    a=j*pi/6
                    p=c+size*(R@V(radius*cos(a),offset+radius*sin(a),depth))
                    city.label(m,word,p,w*size,h*size,123,R,resolution=194)
            city.label(m,word,c,w*size,h*size,k,R,resolution=360)
        line("TERUS, TERUS...",.107,.419,.045,94,.058)
        line("HOP!",.217,.356,.118,96,.058)
    cover=Scene(1,[shot],film.scene.world,animate,cast=film.scene.cast,shader=film.scene.shader)
    r=Renderer(cover,1080)
    try:
        save(Path(__file__).parent/'preview'/'sampul.jpg',r.draw(0,still=True))
    finally:
        r.ctx.release()

if __name__=='__main__':
    make()

