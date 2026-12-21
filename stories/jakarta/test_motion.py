"""Tests for the action cut, including properties that camera motion can obscure."""
import unittest
import numpy as np
from engine.camera import project
from engine.core import V
from . import cabin, film, motion, stunt
from .derek import SCALE, shell


class ActionCut(unittest.TestCase):
    def test_cross_the_door_and_land_on_each_cushion(self):
        for s in cabin.SIDES:
            landing=stunt.LAND[s]
            self.assertEqual(film.scene.shot(round(landing*30)).name,"lompat")
            np.testing.assert_allclose(stunt.jump(landing,s)[0],cabin.anchor(s),atol=1e-6)
            frames=range(round(stunt.TAKE[s]*30),round(landing*30)+1)
            airborne=[]
            for f in frames:
                t=f/30
                hip=stunt.jump(t,s)[0]
                if .88<abs(hip[0])<1.17:
                    self.assertGreater(hip[1],1.9)
                    airborne.append(f)
                # Both heads must stay visible in the same shot as the hood and seats.
                vp=project(film.scene.shot(f).spline(t))[3]
                p=stunt.path(t)+SCALE*stunt.chassis(t)@(hip+V(0,.96,.05))
                clip=vp@np.r_[p,1.]
                self.assertLess(abs(clip[0]/clip[3]),.95)
                self.assertLess(abs(clip[1]/clip[3]),.93)
            self.assertGreaterEqual(len(airborne),3)

    def test_road_motion_in_world_coordinates(self):
        zs=np.array([stunt.path(t)[2] for t in np.arange(17.8,19.27,.01)])
        self.assertGreater(np.ptp(zs),20.)
        self.assertGreaterEqual(np.diff(zs).min(),-1e-6)
        rev=np.array([stunt.path(t) for t in np.linspace(36.2,40.24,121)])
        self.assertTrue((np.diff(rev[:,2])<0.).all())
        self.assertGreater(np.ptp(rev[:,2]),12.5)
        self.assertGreater(np.ptp(rev[:,0]),1.55)
        self.assertLess(np.linalg.norm(stunt.path(40.2399)-stunt.path(40.2401)),.001)
        self.assertLess(stunt.heading(37.),-.25)
        self.assertGreater(stunt.heading(38.),.25)

    def test_traffic_passes_fixed_landmarks(self):
        for t in (2.,5.,12.,16.,24.,32.,38.,47.,55.,60.):
            start=list(motion.fleet(t))
            end=list(motion.fleet(t+.5))
            for (side,j,p,_,_,_),(_,_,q,_,_,_) in zip(start,end):
                if j<12:
                    distance=(side*(q[2]-p[2]))%160
                    self.assertGreater(distance,3.)
                    self.assertLess(distance,10.)

    def test_only_wheels_spin(self):
        for open_top in (False,True):
            vertices,_,mask=shell(open_top)
            self.assertTrue(np.all(np.abs(vertices[mask,0])>.88))
            self.assertFalse(np.any(vertices[mask,1]>.91))
            self.assertEqual(set(vertices[mask,9]),{123,81,82,83})

