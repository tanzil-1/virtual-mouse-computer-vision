
from pathlib import Path


# ==========================================
# 1. APPLICATION INFORMATION
# ==========================================

APP_NAME = "Virtual Mouse"
APP_VERSION = "1.0.0"


# ==========================================
# 2. PROJECT PATHS
# ==========================================

# Get the main project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Model file location
MODEL_PATH = BASE_DIR / "models" / "hand_landmarker.task"

# Data directory
DATA_DIR = BASE_DIR / "data"

# SQLite database location
DATABASE_PATH = DATA_DIR / "virtual_mouse.db"

# Screenshot directory
SCREENSHOT_DIR = BASE_DIR / "assets" / "screenshots"


# ==========================================
# 3. CAMERA CONFIGURATION
# ==========================================

CAMERA_INDEX = 0

CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480


# ==========================================
# 4. HAND TRACKING CONFIGURATION
# ==========================================

MAX_HANDS = 1

MIN_DETECTION_CONFIDENCE = 0.5
MIN_HAND_PRESENCE_CONFIDENCE = 0.5
MIN_TRACKING_CONFIDENCE = 0.5


# ==========================================
# 5. MOUSE CONFIGURATION
# ==========================================

# Controls how much cursor movement is smoothed.
# Higher values make movement respond faster.
# Lower values make movement smoother but slower.

SMOOTHING_ALPHA = 0.25

# Default cursor sensitivity
CURSOR_SENSITIVITY = 1.0

# Distance threshold for thumb-index pinch detection.
# We will calibrate this during gesture testing.

PINCH_THRESHOLD = 0.05


# ==========================================
# 6. APPLICATION SETTINGS
# ==========================================

DEFAULT_SETTINGS = {
    "camera_index": CAMERA_INDEX,
    "camera_width": CAMERA_WIDTH,
    "camera_height": CAMERA_HEIGHT,
    "cursor_sensitivity": CURSOR_SENSITIVITY,
    "smoothing_alpha": SMOOTHING_ALPHA,
    "pinch_threshold": PINCH_THRESHOLD
}
