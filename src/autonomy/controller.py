from .config import PIDConfig

class PIDController:
    def __init__(self, config: PIDConfig | None = None):
        self.config = config or PIDConfig()
        self.integral = 0.0
        self.previous_error = 0.0
        self.initialized = False

    def reset(self):
        self.integral = self.previous_error = 0.0
        self.initialized = False

    def update(self, error: float, dt: float) -> float:
        if dt <= 0:
            raise ValueError("dt must be positive")
        c = self.config
        self.integral += error * dt
        derivative = 0.0 if not self.initialized else (error - self.previous_error) / dt
        output = c.kp * error + c.ki * self.integral + c.kd * derivative
        self.previous_error, self.initialized = error, True
        return max(-c.output_limit, min(c.output_limit, output))


def differential_drive(command: float, base_speed: float, max_speed: float = 1.0):
    """Convert steering correction into bounded left/right wheel commands."""
    left = base_speed + command
    right = base_speed - command
    return (max(-max_speed, min(max_speed, left)),
            max(-max_speed, min(max_speed, right)))
