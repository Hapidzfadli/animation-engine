"""Hook: the secret (tow bed and the robbers' car) never enters the frame; the note reads above the caption.

Conservative: every vertex of the bed, the chassis behind the cab, the parked car with its
occupants and both road reflections is projected through the camera. Occlusion is ignored,
so a pass means not one of those vertices falls inside the frame.
"""
import unittest

import numpy as np

from engine.camera import project
from engine.core import Mesh, V
from .derek import tow, CAB
from .hook import scene, note_pose, udin_hand, PAY, ROBBER, LENGTH
from .scene import robbers, END as PARKED

CAPTION_TOP=.74   # caption centre .79 of the frame height, minus half a caption line


def secret_points():
    m=Mesh()
    tow(m,open_window=-1)
    v,_=m.pack()
    # Everything behind the cab's back wall (z -4.785): deck, rails, wheels, chassis.
    bed=v[v[:,2]>CAB[2]+1.81,:3]
    m=Mesh()
    m.eye=V(0,0,0)
    robbers(m,PARKED)
    car,_=m.pack()
    car=car[:,:3]
    mirrored=np.vstack((bed,car))*[1,-1,1]
    return np.vstack((bed,car,mirrored))


def screen(points,t):
    """Return (x,y) in [-1,1] for points in front of the camera, with y up."""
    vp=project(scene.shot(t).spline(t))[3]
    h=np.c_[points,np.ones(len(points))]@vp.T
    front=h[:,3]>1e-6
    return h[front,:2]/h[front,3:4]


class Hook(unittest.TestCase):
    def test_secret_stays_out(self):
        points=secret_points()
        self.assertGreater(len(points),1000)
        worst=np.inf
        for frame in scene.frames():
            t=frame/scene.fps
            xy=screen(points,t)
            margin=np.max(np.abs(xy),axis=1).min() if len(xy) else np.inf
            worst=min(worst,margin)
            self.assertGreater(margin,1.,f"bed or car in frame at {t:.2f}s")
        print(f"closest secret vertex: {worst:.3f} (frame edge is 1.000)")

    def test_note_reads(self):
        for frame in scene.frames():
            t=frame/scene.fps
            if not PAY+.4<=t<=ROBBER:
                continue
            c,R=note_pose(t)
            corners=np.array([c+R@V(x,y,0) for x in (-.31,.31) for y in (-.145,.145)])
            xy=screen(corners,t)
            self.assertEqual(len(xy),4)
            self.assertTrue(np.all(np.abs(xy)<.97),f"note cut by the frame at {t:.2f}s")
            # Screen fraction from the top: the whole note sits above the caption band.
            self.assertLess(((1-xy[:,1])/2).max(),CAPTION_TOP,f"note under the caption at {t:.2f}s")

    def test_palm_meets_note(self):
        t=ROBBER+.4
        self.assertLess(t,LENGTH)
        c,_=note_pose(t)
        palm=udin_hand(t)
        self.assertIsNotNone(palm)
        self.assertLess(np.linalg.norm(palm-c),.3)
        self.assertTrue(np.all(np.abs(screen(np.array([palm,c]),t))<.95))


if __name__=='__main__':
    unittest.main()
