import cv2
import numpy as np
from scipy.ndimage import gaussian_filter
import matplotlib
matplotlib.use('Agg') # Use Agg backend to avoid GUI issues in background threads
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

import threading
heatmap_lock = threading.Lock()

ZONE_COLS, ZONE_ROWS = 16, 12
MAX_PER_ZONE = 20

class HeatmapTracker:
    def __init__(self, frame_w, frame_h, decay=0.95):
        self.w, self.h = frame_w, frame_h
        self.decay = decay
        self.grid = np.zeros((frame_h, frame_w), dtype=np.float32)

    def update(self, detections):
        """
        detections: list of tuples (x1, y1, x2, y2)
        """
        # decay old heat so movement shows
        self.grid *= self.decay
        for (x1, y1, x2, y2) in detections:
            cx = int((x1 + x2) / 2)
            cy = int(y2)          # foot-point
            cx = np.clip(cx, 0, self.w - 1)
            cy = np.clip(cy, 0, self.h - 1)
            self.grid[cy, cx] += 1.0

    def get_overlay(self, alpha=0.5):
        smoothed = gaussian_filter(self.grid, sigma=25)
        norm = cv2.normalize(smoothed, None, 0, 255, cv2.NORM_MINMAX)
        heat_uint8 = norm.astype(np.uint8)
        colored = cv2.applyColorMap(heat_uint8, cv2.COLORMAP_JET)
        return colored, alpha

def render_3d_heatmap(density_grid, save_path="heatmap_3d.png"):
    if density_grid is None:
        return
    fig = plt.figure(figsize=(10,6), facecolor='#0d1117')
    ax = fig.add_subplot(111, projection='3d')
    ax.set_facecolor('#0d1117')

    X = np.arange(0, ZONE_COLS)
    Y = np.arange(0, ZONE_ROWS)
    X, Y = np.meshgrid(X, Y)

    surf = ax.plot_surface(X, Y, density_grid,
                           cmap='hot', edgecolor='none',
                           alpha=0.9)
    ax.set_xlabel('X Zone')
    ax.set_ylabel('Y Zone')
    ax.set_zlabel('Person Count')
    ax.set_title('Crowd Density Surface', color='white')
    fig.colorbar(surf, ax=ax, shrink=0.4)
    plt.tight_layout()
    with heatmap_lock:
        plt.savefig(save_path, dpi=120, bbox_inches='tight')
    plt.close(fig)

def get_zone_grid(detections, frame_w, frame_h):
    grid = np.zeros((ZONE_ROWS, ZONE_COLS))
    for (x1, y1, x2, y2) in detections:
        cx = int(((x1 + x2) / 2) / frame_w * ZONE_COLS)
        cy = int(y2 / frame_h * ZONE_ROWS)
        cx = min(max(cx, 0), ZONE_COLS - 1)
        cy = min(max(cy, 0), ZONE_ROWS - 1)
        grid[cy, cx] += 1
    return grid

def compute_zone_scores(grid, max_per_zone=MAX_PER_ZONE):
    scores = grid / max_per_zone           # 0.0 -> 1.0+
    crowded_zones = np.argwhere(scores > 0.7)
    hottest_zone = np.unravel_index(np.argmax(scores), scores.shape)
    hottest_score = scores[hottest_zone]
    return scores, crowded_zones, hottest_zone, hottest_score
