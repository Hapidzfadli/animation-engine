import base64
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

from engine import audio, voice
from engine.animation import walk
from engine.camera import Shot, metrics
from engine.characters import pose
from engine.characters.presets import dew, pip, ren
from engine.checks import _contacts, _rim
from engine.core import Mesh, V
from engine.export import caption
from engine.scene import Scene


class TestEngine(unittest.TestCase):
    def test_sequential_rim_samples_in_trimmed_clip(self):
        keys = [(0, (0, 2, 5), (0, 2, 0), 55), (1, (0, 2, 5), (0, 2, 0), 55)]
        clip = Scene(1, [Shot("a", 0, keys), Shot("b", .5, keys)], lambda m: None,
                     lambda m, t: None, cast=(pip,))

        class Capture:
            index = 0

            def grab(self):
                self.index += 1
                return True

            def read(self):
                result = np.full((16, 9, 3), self.index, np.uint8)
                self.index += 1
                return True, result

        class Renderer:
            scene, h, w = clip, 16, 9

            def draw(self, f, still):
                return None

            def _mask(self):
                return np.zeros((16, 9, 3), dtype=np.uint8)

        with patch("engine.checks._pairs", return_value=[[.6, .4]]) as pairs:
            _rim(Renderer(), clip.frames("b"), Capture())
            self.assertEqual([call.args[0][0, 0, 0] for call in pairs.call_args_list], [0, 6, 12])

    def test_seated_anchor_replaces_walk_and_foot_contacts(self):
        seat = V(0.42, 0.76, -0.1)
        for t in (0, 0.65, 1.4):
            m = Mesh()
            m.eye = V(0, 2, 5)
            head, _ = pose(m, t, dew, V(0, 0, 0), bob=0.2, hip_anchor=seat, draw_limbs=False)
            np.testing.assert_allclose(head, seat + V(0, 1.49, 0.082))
            self.assertFalse(m.contacts)
            self.assertFalse(m.soles)

    def test_cabin_caption_position(self):
        keys = [(0, (0, 2, 5), (0, 2, 0), 55), (1, (0, 2, 5), (0, 2, 0), 55)]
        for y in (0.685, 0.825):
            shot = Shot("inside", 0, keys, caption_y=y)
            frame = np.zeros((960, 540, 3), dtype=np.uint8)
            caption(frame, 0.1, [dict(w="bukit?", s=0, e=0.3)], shot.caption_y)
            rows = np.where(frame.any(axis=(1, 2)))[0]
            self.assertAlmostEqual((rows[0] + rows[-1]) / 2, 960 * y, delta=2)
        with self.assertRaises(ValueError):
            Shot("outside", 0, keys, caption_y=1)

    def test_external_foley_timing_and_destination(self):
        shot = Shot("cue", 0, [(0, (0, 2, 5), (0, 2, 0), 55), (1, (0, 2, 5), (0, 2, 0), 55)])
        scene = Scene(1, [shot], lambda m: None, lambda m, t: None, music=0,
                      audio_start=40.24, samples=((0.5, Path("brake.wav"), 0.25, 1),))
        hit = np.ones(480, dtype="<f4")
        silence = np.zeros(48000, dtype="<f4")
        output = Path("mixed.wav")
        with patch.object(audio.subprocess, "check_output", side_effect=[hit.tobytes(), silence.tobytes()]), \
             patch.object(audio, "_meter", return_value=(-14., -5.)), patch.object(audio, "write") as write:
            audio.mix(scene, Path("voice.mp3"), scene.frames(), output)
        dest, rate, wave = write.call_args.args
        self.assertEqual((dest, rate), (output, 48000))
        self.assertEqual(np.flatnonzero(wave[:, 1]).tolist(), list(range(24000, 24480)))
        self.assertGreater(wave[24000, 1], wave[24000, 0])

    def test_alignment(self):
        alignment = dict(
            characters=list("Hi!  A"),
            character_start_times_seconds=[0, 0.1, 0.2, 0.3, 0.4, 0.5],
            character_end_times_seconds=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6],
        )
        with TemporaryDirectory() as tmp, patch.object(voice, "_api") as api:
            path = Path(tmp)
            api.return_value = {"audio_base64": base64.b64encode(b"sample"), "alignment": alignment}
            voice.synthesize(path, "Hi!  A", "demo", "model", 1.0)
            self.assertEqual(api.call_args.args[0], "text-to-speech/demo/with-timestamps")
            self.assertEqual(
                json.loads((path / "words.json").read_text()),
                [dict(w="Hi!", s=0, e=0.3), dict(w="A", s=0.5, e=0.6)],
            )
            api.return_value = {"words": [dict(text="Hi", type="word", start=0, end=0.2)]}
            voice.transcribe(path, path / "voice.mp3", "Hi!")
            self.assertEqual(json.loads((path / "words.json").read_text())[0]["w"], "Hi!")
            self.assertEqual((path / "voice.mp3").read_bytes(), b"sample")
            alignment["characters"].pop()
            with self.assertRaises(ValueError):
                voice._words(alignment)

    def test_overlapping_words(self):
        with self.assertRaises(ValueError):
            voice._validate([dict(w="One", s=0, e=0.5), dict(w="two", s=0.4, e=0.9)])

    def test_plant_and_slip(self):
        shot = Shot("follow", 0, [(0, (0, 1.5, 6), (0, 1.5, 0), 55), (1, (1, 1.5, 6), (1, 1.5, 0), 55)])

        def drift(animate):
            scene = Scene(1, [shot], lambda m: None, animate)
            rows = _contacts(scene, shot, scene.frames())
            self.assertTrue(any(row["held"] for row in rows))
            return max(max(r["toe_px"], r["heel_px"]) for r in rows)

        for hero in (dew, pip, ren):
            for run in (True, False):
                self.assertLess(drift(lambda m, t: walk(m, t, hero, V(0, 0, 0), 1.4, running=run)), 2)
        self.assertGreater(drift(lambda m, t: pose(m, t, dew, V(t, 0, 0))), 2)

    def test_cut_and_static_camera(self):
        keys = [(0, (1, 2, 6), (0, 1, 0), 55), (2, (1, 2, 6), (0, 1, 0), 55)]
        scene = Scene(2, [Shot("one", 0, keys), Shot("two", 1, keys)], lambda m: None, lambda m, t: None)
        self.assertEqual(scene.frames("two"), range(30, 60))
        self.assertAlmostEqual(metrics(scene.shot(30), np.arange(30, 60) / 30)["isolated_jerk_pct"], 0)
