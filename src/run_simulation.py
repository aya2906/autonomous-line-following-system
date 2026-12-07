import argparse
import math
import cv2

from autonomy.simulator import TrackSimulator
from autonomy.vision import LineDetector
from autonomy.obstacle import ReactiveObstacleAvoider
from autonomy.controller import PIDController, differential_drive
from autonomy.config import RobotConfig
from autonomy.telemetry import TelemetryLogger


def main():
    parser = argparse.ArgumentParser(
        description="2D robot line-following and obstacle-avoidance simulation"
    )
    parser.add_argument("--frames", type=int, default=600)
    parser.add_argument("--no-display", action="store_true")
    parser.add_argument("--no-obstacles", action="store_true")
    parser.add_argument("--log", default="outputs/simulation.csv")
    args = parser.parse_args()

    if args.frames < 1:
        parser.error("--frames must be at least 1")

    sim = TrackSimulator(noise=2, obstacles=not args.no_obstacles)
    detector = LineDetector()
    avoider = ReactiveObstacleAvoider()
    pid = PIDController()
    robot = RobotConfig()
    log = TelemetryLogger(args.log)

    robot_x = 0.0
    robot_y = 0.0
    heading = 0.0
    speed_scale = 0.35
    obstacle_frames = 0

    try:
        for i in range(args.frames):
            frame = sim.frame()
            result = detector.process(frame)
            decision = avoider.update(frame)

            error = result["error"]
            pid_command = (
                pid.update(error, robot.dt)
                if error is not None else 0.0
            )

            steering = max(
                -1.0,
                min(1.0, pid_command + decision.steering_bias)
            )

            left, right = differential_drive(
                steering, robot.base_speed, robot.max_speed
            )

            left_velocity = left * speed_scale
            right_velocity = right * speed_scale
            velocity = (left_velocity + right_velocity) / 2.0
            angular_velocity = (
                (left_velocity - right_velocity) / robot.wheel_base
            )

            heading += angular_velocity * robot.dt
            robot_x += velocity * math.sin(heading) * robot.dt
            robot_y += velocity * math.cos(heading) * robot.dt

            obstacle_frames += int(decision.detected)

            log.log(
                time_s=i * robot.dt,
                line_found=result["found"],
                error=error,
                steering=steering,
                left_speed=left,
                right_speed=right,
                obstacle_detected=decision.detected,
                avoidance_state=decision.state,
                avoidance_bias=decision.steering_bias,
                robot_x=robot_x,
                robot_y=robot_y,
                robot_heading=heading
            )

            if not args.no_display:
                display = result["frame"]

                if decision.nearest_box:
                    x, y, w, h = decision.nearest_box
                    cv2.rectangle(
                        display, (x, y), (x + w, y + h),
                        (0, 0, 255), 2
                    )

                status = (
                    f"Obstacle: {decision.state} | "
                    f"Bias: {decision.steering_bias:+.2f}"
                )
                cv2.putText(
                    display, status, (18, 62),
                    cv2.FONT_HERSHEY_SIMPLEX, .62,
                    (0, 0, 180) if decision.detected else (30, 130, 30),
                    2
                )
                cv2.imshow("Robot camera - press q to stop", display)

                if cv2.waitKey(20) & 0xFF == ord("q"):
                    break

    finally:
        log.close()
        cv2.destroyAllWindows()

    print(f"Simulation complete. Telemetry saved to {args.log}")
    print(f"Frames with detected obstacles: {obstacle_frames}/{args.frames}")
    print(f"Final robot position: x={robot_x:.2f}, y={robot_y:.2f}")


if __name__ == "__main__":
    main()
