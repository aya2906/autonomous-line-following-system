import sys
from pathlib import Path
import numpy as np
import cv2
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from autonomy.obstacle import ReactiveObstacleAvoider


def test_no_obstacle_returns_clear_state():
    frame = np.full((240, 320, 3), 230, dtype=np.uint8)
    decision = ReactiveObstacleAvoider().update(frame)
    assert decision.detected is False
    assert decision.state == "CLEAR"
    assert decision.steering_bias == 0.0


def test_red_marker_triggers_bounded_avoidance():
    frame = np.full((240, 320, 3), 230, dtype=np.uint8)
    cv2.circle(frame, (235, 180), 18, (0, 0, 235), -1)
    decision = ReactiveObstacleAvoider().update(frame)
    assert decision.detected is True
    assert decision.state == "AVOID_LEFT"
    assert -1.0 <= decision.steering_bias <= 1.0
