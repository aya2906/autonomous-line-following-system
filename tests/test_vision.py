import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from autonomy.vision import LineDetector

def test_detector_handles_blank_frame():
    result = LineDetector().process(np.full((240, 320, 3), 230, dtype=np.uint8))
    assert result["found"] is False
    assert result["error"] is None

def test_detector_finds_dark_line():
    frame = np.full((240, 320, 3), 230, dtype=np.uint8)
    frame[130:239, 145:175] = 20
    result = LineDetector().process(frame)
    assert result["found"] is True
    assert abs(result["error"]) < .1
