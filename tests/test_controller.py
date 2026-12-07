import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from autonomy.controller import PIDController, differential_drive

def test_pid_output_is_bounded():
    pid = PIDController()
    assert -1 <= pid.update(100, .05) <= 1

def test_pid_rejects_nonpositive_dt():
    pid = PIDController()
    try: pid.update(.2, 0)
    except ValueError: pass
    else: raise AssertionError("Expected ValueError")

def test_wheel_commands_are_bounded():
    left, right = differential_drive(1, .6, 1)
    assert -1 <= left <= 1 and -1 <= right <= 1
