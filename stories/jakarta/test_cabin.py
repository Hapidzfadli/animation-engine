"""Check seated joints in car space, including braking and the ramp transition."""
import unittest

import numpy as np

from engine.core import ease, eye3
from . import cabin
from .scene import scene, STOP, posture, steering_angle


class SeatedCast(unittest.TestCase):
    def test_joint_paths(self):
        for frame in scene.frames():
            t=frame/scene.fps
            angle=steering_angle(t)
            brace=ease(STOP-.16,STOP+.2,t)-ease(STOP+.31,STOP+1.14,t)
            for s in cabin.SIDES:
                B=posture(s,t)[-1]
                self.assertAlmostEqual(cabin.anchor(s)[1],cabin.CUSHION_Y)
                for d,hip,knee,ankle,shoulder,elbow,hand in cabin.joints(s,B,angle,brace):
                    self.assertGreater(knee[1],hip[1])
                    self.assertLess(hip[2],knee[2])
                    self.assertLess(knee[2],ankle[2])
                    self.assertLess(abs(elbow[0])+.045,.92)
                    for v in (hip-knee,ankle-knee):
                        self.assertAlmostEqual(np.linalg.norm(v),.505)
                    for v in (shoulder-elbow,hand-elbow):
                        self.assertAlmostEqual(np.linalg.norm(v),.396)
                    shoe=cabin.DRIVER_FOOT if s<0 else eye3
                    self.assertAlmostEqual((ankle+shoe@cabin.HEEL)[1],cabin.FLOOR)
                    if s<0:
                        self.assertAlmostEqual(np.linalg.norm(hand-cabin.STEERING),cabin.RADIUS)
                    elif d==1:
                        self.assertLess(np.linalg.norm(hand-[.803,1.055,.267]),.026)

