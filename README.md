# Autonomous Line Following System

A modular robotics portfolio project combining computer vision, PID steering, differential-drive command generation, synthetic simulation, obstacle-region detection and telemetry analytics.

> **Scope:** this repository is a software prototype and educational simulator. It does not directly drive motors, provide certified obstacle avoidance, or replace hardware safety systems.

## Highlights

- Real-time track-line segmentation using HSV thresholding and morphological filtering
- Region-of-interest processing, contour selection and centroid-based tracking error
- PID controller with bounded steering output
- Differential-drive left/right wheel command estimation
- Synthetic curved-track generator for repeatable experiments without hardware
- Reactive red-marker obstacle detector and bounded avoidance steering bias in the synthetic demo
- CSV telemetry logging and Streamlit analysis dashboard
- Automated tests for the vision and control modules

## Architecture

```text
Camera / Synthetic Track
          |
          v
   Image Processing ----> Obstacle Marker Detector
          |
          v
     Line Detector
          |
          v
   Tracking Error
          |
          v
    PID Controller
          |
          v
 Differential Drive Commands
          |
          v
   Telemetry (CSV) ---> Streamlit Dashboard
```

## Repository structure

```text
src/
  autonomy/
    config.py       # vision, robot and PID settings
    vision.py       # line segmentation and tracking
    controller.py   # PID and differential-drive calculations
    simulator.py    # synthetic curved track generator
    obstacle.py     # simple coloured-marker detector
    telemetry.py    # CSV logging
  run_camera.py     # camera/video entry point
  run_simulation.py # hardware-free simulation
  dashboard.py      # telemetry dashboard
config/default.json
tests/
docs/
outputs/
```

## Installation

Python 3.10 or newer is recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS:
source .venv/bin/activate
pip install -r requirements.txt
```

## Quick start: simulation

No robot or camera is required:

```bash
python src/run_simulation.py --frames 600
```

Run without opening display windows:

```bash
python src/run_simulation.py --frames 1000 --no-display
```

Telemetry is written to `outputs/simulation.csv`, including obstacle detection state and avoidance steering bias. Use `--no-obstacles` to compare a run without synthetic markers.

## Run with a camera or video

```bash
python src/run_camera.py --source 0
python src/run_camera.py --source path/to/track_video.mp4 --log outputs/video_run.csv
```

Press `q` to exit. The default detector expects a dark line on a light floor. HSV limits and minimum contour area can be tuned in `src/autonomy/config.py`.

## Dashboard

After generating a CSV file:

```bash
streamlit run src/dashboard.py
```

Enter the telemetry CSV path in the sidebar. The dashboard displays detection rate, mean absolute tracking error, steering output and wheel command history.

## Tests

```bash
pytest -q
```

## Core mathematics

Normalized image tracking error:

\[
e = \frac{x_c - W/2}{W/2}
\]

where `x_c` is the detected line centroid and `W` is image width.

PID steering correction:

\[
u(t)=K_p e(t)+K_i\int e(t)dt+K_d\frac{de(t)}{dt}
\]

Differential-drive command estimate:

\[
v_L=v_0+u,\qquad v_R=v_0-u
\]

Commands are clamped to the configured speed limit. These are normalized software commands, not calibrated physical wheel velocities.

## Known limitations

- HSV thresholds depend on floor colour, illumination and camera exposure.
- The largest qualifying contour is treated as the track.
- Intersections, occlusion, severe shadows and abrupt lighting changes need additional logic.
- The synthetic simulator validates the software pipeline, not real-world robot dynamics.
- The obstacle module detects red markers in a controlled synthetic scene and applies a simple reactive steering bias. It is not a general obstacle-recognition or safety-rated collision-avoidance system. The simulator visualizes command changes; it does not model full robot-body motion around obstacles.

## Roadmap

- [ ] Perspective transform and bird's-eye view
- [ ] Adaptive thresholding for changing illumination
- [ ] Curvature estimation and speed scheduling
- [ ] Track-loss recovery and intersection handling
- [ ] More realistic differential-drive dynamics
- [ ] Camera calibration and recorded evaluation datasets
- [ ] Hardware interface behind a separately tested safety layer

## Suggested evaluation metrics

Detection success rate, mean absolute tracking error, root mean square error, steering saturation percentage and processing frame rate.

## Author

Add your name, academic programme and contact/profile links here. Update the README with your own screenshots and measured results after running the project.

## License

MIT — see `LICENSE`.

## Obstacle-avoidance demo

The synthetic simulator periodically draws red marker obstacles near the generated track. The reactive demo detector identifies those red regions and selects a bounded left/right steering bias. Run:

```bash
python src/run_simulation.py --frames 600
```

To compare against a run with no obstacle markers:

```bash
python src/run_simulation.py --frames 600 --no-obstacles --log outputs/no_obstacles.csv
```

The dashboard now includes obstacle-frame counts, avoidance-state counts and the avoidance-bias history. This is a deterministic educational demonstration only: it does not calculate a collision-free geometric path, simulate full robot-body motion, or guarantee safe clearance. Do not connect its commands to physical motors without a separately designed and tested safety system.

New automated tests cover clear-scene behavior and red-marker detection.
