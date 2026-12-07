# Project Report — Autonomous Line Following System

## 1. Abstract
This project implements a modular software pipeline for a line-following mobile robot. A vision module extracts a dark track from camera frames, estimates its lateral displacement, and passes the tracking error to a PID controller. A differential-drive mapping converts the correction into left and right wheel command estimates. A synthetic track generator and telemetry dashboard support repeatable testing without physical hardware.

## 2. Objectives
- Build a reusable computer-vision pipeline.
- Estimate the lateral position of a track in the camera image.
- Implement a bounded PID steering controller.
- Generate repeatable synthetic input for development.
- Record and analyse system behaviour.

## 3. Method
Frames are cropped to a lower image region, converted to HSV, thresholded, and cleaned with morphological operations. The largest contour above a minimum area is selected. Its centroid is compared with the image centre to obtain a normalized tracking error. The PID controller computes a steering correction, which is mapped to differential wheel commands.

## 4. Validation plan
Run the synthetic simulation with several track curves and lighting/noise settings. Record the CSV telemetry. Report detection success rate, mean absolute error, root mean square error, command saturation and frame rate. Then evaluate recorded camera footage before attempting any physical integration.

## 5. Safety and limitations
This is a non-safety-rated educational prototype. Software wheel commands are estimates and are not sent to hardware. Any physical robot integration requires low-speed supervised testing, emergency stop, motor-driver limits, independent obstacle sensing and a hardware-specific safety review.

## 6. Future work
Perspective correction, adaptive segmentation, curvature-aware speed control, intersection classification, realistic robot kinematics and hardware abstraction.
