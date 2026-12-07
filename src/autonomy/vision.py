import cv2
import numpy as np
from .config import VisionConfig

class LineDetector:
    """Detect a dark track line and estimate normalized lateral image error."""
    def __init__(self, config: VisionConfig | None = None):
        self.config = config or VisionConfig()

    def process(self, frame):
        if frame is None or frame.size == 0:
            raise ValueError("Input frame is empty")
        h, w = frame.shape[:2]
        y0 = int(h * self.config.roi_top_ratio)
        roi = frame[y0:, :]
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, np.array(self.config.lower_hsv), np.array(self.config.upper_hsv))
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        contours = [c for c in contours if cv2.contourArea(c) >= self.config.min_area]
        annotated = frame.copy()
        cv2.rectangle(annotated, (0, y0), (w - 1, h - 1), (255, 170, 0), 2)
        if not contours:
            cv2.putText(annotated, "TRACK LOST", (18, 32), cv2.FONT_HERSHEY_SIMPLEX, .8, (0,0,255), 2)
            return {"found": False, "error": None, "centroid": None, "mask": mask, "frame": annotated, "area": 0.0}
        contour = max(contours, key=cv2.contourArea)
        moments = cv2.moments(contour)
        if moments["m00"] == 0:
            return {"found": False, "error": None, "centroid": None, "mask": mask, "frame": annotated, "area": 0.0}
        cx = int(moments["m10"] / moments["m00"])
        cy = int(moments["m01"] / moments["m00"])
        error = (cx - w / 2) / max(w / 2, 1)
        cv2.drawContours(annotated[y0:, :], [contour], -1, (0,255,0), 2)
        cv2.circle(annotated, (cx, y0 + cy), 7, (0,0,255), -1)
        cv2.line(annotated, (w//2, y0), (w//2, h-1), (255,0,0), 2)
        cv2.putText(annotated, f"Error: {error:+.3f}", (18,32), cv2.FONT_HERSHEY_SIMPLEX, .7, (0,255,0), 2)
        return {"found": True, "error": float(error), "centroid": (cx, y0+cy), "mask": mask, "frame": annotated, "area": float(cv2.contourArea(contour))}
