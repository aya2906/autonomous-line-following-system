import csv
from pathlib import Path

FIELDS = [
    "time_s", "line_found", "error", "steering",
    "left_speed", "right_speed", "obstacle_detected",
    "avoidance_state", "avoidance_bias",
    "robot_x", "robot_y", "robot_heading"
]


class TelemetryLogger:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.file = self.path.open("w", newline="", encoding="utf-8")
        self.writer = csv.DictWriter(self.file, fieldnames=FIELDS)
        self.writer.writeheader()

    def log(self, **row):
        self.writer.writerow({k: row.get(k, "") for k in FIELDS})
        self.file.flush()

    def close(self):
        self.file.close()
