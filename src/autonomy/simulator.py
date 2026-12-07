import numpy as np
import cv2


class TrackSimulator:
    """Generate synthetic curved-track frames with optional red obstacle markers."""
    def __init__(self, width=640, height=480, noise=0.0, obstacles=True):
        self.width, self.height, self.noise = width, height, noise
        self.obstacles = obstacles
        self.step = 0

    def frame(self):
        w, h = self.width, self.height
        image = np.full((h, w, 3), 235, dtype=np.uint8)
        y = np.arange(h)
        phase = self.step * 0.035
        center = w/2 + 95*np.sin(y/115 + phase) + 25*np.sin(y/48 + phase*.6)
        pts = np.column_stack((center.astype(np.int32), y.astype(np.int32))).reshape(-1,1,2)
        cv2.polylines(image, [pts], False, (25,25,25), 34)
        # Place a red marker periodically near the track in the lower camera ROI.
        if self.obstacles and self.step % 180 in range(35, 75):
            obstacle_y = int(h * 0.78)
            obstacle_x = int(w/2 + 70*np.sin(obstacle_y/115 + phase) + 18*np.sin(obstacle_y/48 + phase*.6))
            cv2.circle(image, (obstacle_x, obstacle_y), 19, (0, 0, 235), -1)
        if self.noise:
            grain = np.random.normal(0, self.noise, image.shape).astype(np.int16)
            image = np.clip(image.astype(np.int16)+grain, 0, 255).astype(np.uint8)
        self.step += 1
        return image
