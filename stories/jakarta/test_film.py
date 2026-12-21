"""Animation regression checks for the complete cut. Run from the engine root."""
import unittest
from pathlib import Path

import numpy as np

from engine.camera import metrics, project
from . import action, cabin, film, scene as ramp
from .film import scene
from .hook import at
from .derek import SCALE


class FullFilm(unittest.TestCase):
    def test_soundtrack(self):
        self.assertEqual(' '.join(w['w'] for w in ramp.WORDS),
                         ' '.join(Path(__file__).with_name("script.txt").read_text(encoding="utf-8").split()))
        self.assertEqual(scene.audio_start,0)
        self.assertEqual(len(scene.frames()),1870)
        self.assertEqual(scene.length,ramp.WORDS[-1]['e'])
        for t,sample,level,pan in scene.samples:
            self.assertTrue(sample.is_file() and sample.stat().st_size>44)
            self.assertTrue(0<=t<scene.length and 0<=level<=1 and -1<=pan<=1)

    def test_cut_on_words(self):
        # Locked beats at 30 fps. The whistle has a short visual anticipation.
        for word,name in [(11,'thamrin'),(16,'bank'),(24,'dor'),(26,'balas'),(29,'lele'),
                          (38,'masuk'),(39,'gas'),(41,'tutup'),(45,'koper'),(48,'ketuk'),(57,'udin'),
                          (76,'kiri'),(81,'bukit'),(84,'beni'),(88,'jali'),(90,'hop'),
                          (93,'derek'),(104,'kaca'),(116,'empat'),(122,'atas'),(126,'diam')]:
            self.assertEqual(scene.shot(round(at(word)*30)).name,name)
        for n,t in enumerate(action.GUN_TIMES):
            self.assertEqual(scene.shot(round(t*30)).name,'dor' if n<2 else 'balas')

    def test_camera(self):
        for sh in scene.shots:
            a=metrics(sh,np.array(scene.frames(sh.name))/scene.fps)
            self.assertLess(a['isolated_jerk_pct'],5.,sh.name)
            self.assertLess(a['isolated_rotation_deg'],.1,sh.name)

    def test_reaction_heads(self):
        for frame in scene.frames("diam"):
            t=frame/scene.fps
            p,R=ramp.base(ramp.END)
            _,_,_,vp,_=project(scene.shot(frame).spline(t))
            for side in cabin.SIDES:
                B=ramp.posture(side,ramp.END)[2]
                center=cabin.anchor(side)+B@np.array([0,1.49,.082])*cabin.SCALE
                c=vp@np.r_[p+SCALE*R@center,1.]
                self.assertGreater(c[3],0.)
                self.assertLess(abs(c[0]/c[3]),.68)
                self.assertGreater(c[1]/c[3],-.1)

