import argparse
import cv2
from autonomy.vision import LineDetector
from autonomy.controller import PIDController, differential_drive
from autonomy.config import RobotConfig
from autonomy.telemetry import TelemetryLogger

def main():
    p = argparse.ArgumentParser(description="Run line following from a camera/video source")
    p.add_argument("--source", default="0", help="Camera index or video path")
    p.add_argument("--log", default="outputs/telemetry.csv")
    args = p.parse_args()
    source = int(args.source) if args.source.isdigit() else args.source
    cap = cv2.VideoCapture(source)
    if not cap.isOpened(): raise SystemExit(f"Cannot open source: {args.source}")
    detector, pid, robot = LineDetector(), PIDController(), RobotConfig()
    log = TelemetryLogger(args.log)
    index = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok: break
            result = detector.process(frame)
            error = result["error"]
            steering = pid.update(error, robot.dt) if error is not None else 0.0
            left, right = differential_drive(steering, robot.base_speed, robot.max_speed)
            log.log(time_s=index*robot.dt, line_found=result["found"], error=error,
                    steering=steering, left_speed=left, right_speed=right)
            cv2.imshow("Autonomous Line Following", result["frame"])
            cv2.imshow("Threshold mask", result["mask"])
            if cv2.waitKey(1) & 0xFF == ord('q'): break
            index += 1
    finally:
        log.close(); cap.release(); cv2.destroyAllWindows()
if __name__ == "__main__": main()
