#!/usr/bin/env python3
"""Synthetic checks for steering, fallback, PID mixing, and road-pattern logic."""
import os
import sys
import unittest

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)

from robot_host import analyze, mix_wheels, PID, road_pattern  # noqa: E402


def line_poly(x, y0, y1, thickness=6):
    return np.array([[x - thickness, y0], [x + thickness, y0],
                     [x + thickness, y1], [x - thickness, y1]], np.int32)


def blank(h=240, w=320):
    return np.zeros((h, w), np.uint8)


class DecisionTests(unittest.TestCase):
    def test_centered_lane_near_zero_error(self):
        h, w = 240, 320
        dets = [
            (4, 0.9, line_poly(80, 0, h - 1)),
            (4, 0.9, line_poly(240, 0, h - 1)),
        ]
        res = analyze(dets, (h, w, 3), {4}, band=0.35, mode="lane", lane_half_width=0.30)
        self.assertIsNotNone(res)
        self.assertLess(abs(res["err"]), 0.08)

    def test_target_on_right_gives_positive_error(self):
        h, w = 240, 320
        dets = [
            (4, 0.9, line_poly(140, 0, h - 1)),
            (4, 0.9, line_poly(300, 0, h - 1)),
        ]
        res = analyze(dets, (h, w, 3), {4}, band=0.35, mode="lane", lane_half_width=0.30)
        self.assertIsNotNone(res)
        self.assertGreater(res["err"], 0.08)

    def test_single_boundary_fallback(self):
        h, w = 240, 320
        dets = [(4, 0.9, line_poly(80, 0, h - 1))]
        res = analyze(dets, (h, w, 3), {4}, band=0.35, mode="lane", lane_half_width=0.30)
        self.assertIsNotNone(res)
        # left line at x=80, half-width 0.30*320=96 -> target near 176, slightly right of center
        self.assertGreater(res["cx"], 150)

    def test_line_mode_tracks_painted_mark(self):
        h, w = 240, 320
        dets = [(4, 0.9, line_poly(160, 0, h - 1, thickness=8))]
        res = analyze(dets, (h, w, 3), {4}, band=0.35, mode="line", lane_half_width=0.30)
        self.assertIsNotNone(res)
        self.assertLess(abs(res["err"]), 0.08)

    def test_straight_pattern(self):
        mask = blank()
        mask[:, 70:82] = 255
        mask[:, 238:250] = 255
        pattern, curv = road_pattern(mask)
        self.assertEqual(pattern, "STRAIGHT")
        self.assertIsNotNone(curv)
        self.assertLess(abs(curv), 0.03)

    def test_right_curve_pattern(self):
        h, w = 240, 320
        mask = blank(h, w)
        for y in range(h):
            shift = int(40 * ((h - 1 - y) / (h - 1)) ** 2)
            mask[y, 70 + shift:82 + shift] = 255
            mask[y, 238 + shift:250 + shift] = 255
        pattern, curv = road_pattern(mask)
        self.assertEqual(pattern, "RIGHT CURVE")
        self.assertGreater(curv, 0.03)

    def test_left_curve_pattern(self):
        h, w = 240, 320
        mask = blank(h, w)
        for y in range(h):
            shift = int(40 * ((h - 1 - y) / (h - 1)) ** 2)
            mask[y, 70 - shift:82 - shift] = 255
            mask[y, 238 - shift:250 - shift] = 255
        pattern, curv = road_pattern(mask)
        self.assertEqual(pattern, "LEFT CURVE")
        self.assertLess(curv, -0.03)

    def test_pid_and_wheel_mix_turn_toward_target(self):
        pid = PID()
        u = pid.step(0.40, kp=0.80, ki=0.0, kd=0.05, now=1.0)
        left, right = mix_wheels(u, 0.40, base=100, slow_k=0.50)
        self.assertGreater(left, right)


if __name__ == "__main__":
    unittest.main(verbosity=2)
