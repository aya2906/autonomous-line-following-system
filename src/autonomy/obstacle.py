"""Heuristic obstacle marker detection and reactive avoidance for the simulator.

This is an educational visual prototype, not a safety-rated collision avoidance system.
"""
from dataclasses import dataclass
import cv2
import numpy as np


@dataclass
class AvoidanceDecision:
    detected: bool
    state: str
    steering_bias: float
    nearest_box: tuple[int, int, int, int] | None = None


class ReactiveObstacleAvoider:
    """Detect red demo markers and apply a bounded steering bias.

    The demo policy selects a side based on marker position in the image:
    marker right of centre -> bias left; marker left of centre -> bias right.
    A centred marker alternates its chosen side to keep the demo deterministic.
    """
    def __init__(self, min_area: int = 350, bias: float = 0.38):
        if min_area < 1:
            raise ValueError("min_area must be positive")
        if not 0 < bias <= 1:
            raise ValueError("bias must be in (0, 1]")
        self.min_area = min_area
        self.bias = bias
        self._last_center_choice = -1

    def detect(self, frame):
        if frame is None or frame.size == 0:
            raise ValueError("Input frame is empty")
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        low_red = cv2.inRange(hsv, np.array([0, 90, 75]), np.array([14, 255, 255]))
        high_red = cv2.inRange(hsv, np.array([165, 90, 75]), np.array([180, 255, 255]))
        mask = cv2.bitwise_or(low_red, high_red)
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        boxes = [cv2.boundingRect(c) for c in contours if cv2.contourArea(c) >= self.min_area]
        return boxes, mask

    def update(self, frame) -> AvoidanceDecision:
        boxes, _ = self.detect(frame)
        if not boxes:
            return AvoidanceDecision(False, "CLEAR", 0.0, None)
        # Prioritize the largest detected marker in this controlled simulation.
        box = max(boxes, key=lambda b: b[2] * b[3])
        x, _, width, _ = box
        marker_x = x + width / 2
        image_center = frame.shape[1] / 2
        if marker_x > image_center + frame.shape[1] * 0.06:
            state, sign = "AVOID_LEFT", -1.0
        elif marker_x < image_center - frame.shape[1] * 0.06:
            state, sign = "AVOID_RIGHT", 1.0
        else:
            self._last_center_choice *= -1
            sign = float(self._last_center_choice)
            state = "AVOID_LEFT" if sign < 0 else "AVOID_RIGHT"
        return AvoidanceDecision(True, state, sign * self.bias, box)


def detect_bright_obstacles(frame, min_area=500):
    """Backward-compatible helper returning bounding boxes and the red mask."""
    detector = ReactiveObstacleAvoider(min_area=min_area)
    boxes, mask = detector.detect(frame)
    return boxes, mask
