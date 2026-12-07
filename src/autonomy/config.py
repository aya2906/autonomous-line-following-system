from dataclasses import dataclass

@dataclass
class VisionConfig:
    lower_hsv: tuple[int, int, int] = (0, 0, 0)
    upper_hsv: tuple[int, int, int] = (180, 255, 75)
    roi_top_ratio: float = 0.52
    min_area: int = 180

@dataclass
class PIDConfig:
    kp: float = 0.85
    ki: float = 0.015
    kd: float = 0.18
    output_limit: float = 1.0

@dataclass
class RobotConfig:
    base_speed: float = 0.55
    max_speed: float = 1.0
    wheel_base: float = 0.22
    dt: float = 0.05
