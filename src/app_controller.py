
import cv2

from src.hand_tracking import HandTracker
from src.gesture_control import GestureController
from src.mouse_control import MouseController

from src.database import (
    initialize_database,
    start_session,
    end_session,
    get_all_settings,
    save_setting
)


class VirtualMouseController:

    def __init__(self):

        initialize_database()

        # Load saved settings from SQLite
        self.settings = get_all_settings()

        # Create components using saved settings
        self.tracker = HandTracker()

        self.gesture = GestureController(
            pinch_threshold=self.settings["pinch_threshold"]
        )

        self.mouse = MouseController(
            smoothing_alpha=self.settings["smoothing_alpha"],
            sensitivity=self.settings["cursor_sensitivity"]
        )

        self.session_id = None
        self.total_clicks = 0
        self.started = False

    # 1. START THE VIRTUAL MOUSE
    def start(self):

        if self.started:
            return

        self.total_clicks = 0
        self.session_id = None

        self.gesture.reset()
        self.mouse.reset()

        self.tracker.start()

        self.started = True

    def draw_hand_landmarks(self, frame, landmarks):
        height, width, _ = frame.shape

        # Convert normalized coordinates into pixel coordinates
        points = []

        for x, y, z in landmarks:
            point_x = int(x * width)
            point_y = int(y * height)
            points.append((point_x, point_y))

        # Connections between hand landmarks
        connections = [
            (0, 1), (1, 2), (2, 3), (3, 4),
            (0, 5), (5, 6), (6, 7), (7, 8),
            (5, 9), (9, 10), (10, 11), (11, 12),
            (9, 13), (13, 14), (14, 15), (15, 16),
            (13, 17), (17, 18), (18, 19), (19, 20),
            (0, 17)
        ]

        # Draw connections
        for start, end in connections:
            cv2.line(
                frame,
                points[start],
                points[end],
                (0, 255, 0),
                2
            )

        # Draw all 21 landmarks
        for index, point in enumerate(points):
            if index == 8:
                # Highlight index fingertip
                cv2.circle(frame, point, 8, (255, 0, 255), cv2.FILLED)
            else:
                cv2.circle(frame, point, 5, (0, 255, 255), cv2.FILLED)

        return frame

    # 2. PROCESS THE LATEST CAMERA FRAME
    def process_latest_frame(self):



        frame, hands = self.tracker.get_latest_data()

        if frame is None:

            error = self.tracker.get_error()

            if error:
                return None, "Camera Error: " + error

            return None, "Starting camera..."

        # Create a database session after camera starts
        if self.tracker.is_running() and self.session_id is None:

            self.session_id = start_session()

        status = "No Hand Detected"
        color = (0, 0, 255)

        if hands:

            landmarks = hands[0]

            # Index fingertip
            index_x, index_y, _ = landmarks[8]

            self.mouse.move_cursor(index_x, index_y)

            gesture_result = self.gesture.process(landmarks)

            if gesture_result["left_click"]:

                self.mouse.left_click()
                self.total_clicks += 1

            height, width, _ = frame.shape

            frame = self.draw_hand_landmarks(frame, landmarks)

            if gesture_result["pinching"]:

                status = "Left Click Gesture"
                color = (0, 255, 0)

            else:

                status = "Tracking Active"
                color = (255, 255, 0)

        else:

            self.gesture.reset()

        # Display tracking status
        cv2.putText(
            frame,
            status,
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            color,
            2
        )

        # Display click count
        cv2.putText(
            frame,
            f"Clicks: {self.total_clicks}",
            (20, 75),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        return frame, status

    # 3. UPDATE AND SAVE APPLICATION SETTINGS
    def update_settings(
        self,
        cursor_sensitivity=None,
        smoothing_alpha=None,
        pinch_threshold=None
    ):

        if cursor_sensitivity is not None:

            self.mouse.update_settings(
                smoothing_alpha=self.mouse.smoothing_alpha,
                sensitivity=cursor_sensitivity
            )

            self.settings["cursor_sensitivity"] = (
                self.mouse.sensitivity
            )

            save_setting(
                "cursor_sensitivity",
                self.mouse.sensitivity
            )

        if smoothing_alpha is not None:

            self.mouse.update_settings(
                smoothing_alpha=smoothing_alpha,
                sensitivity=self.mouse.sensitivity
            )

            self.settings["smoothing_alpha"] = (
                self.mouse.smoothing_alpha
            )

            save_setting(
                "smoothing_alpha",
                self.mouse.smoothing_alpha
            )

        if pinch_threshold is not None:

            self.gesture.update_settings(pinch_threshold)

            self.settings["pinch_threshold"] = (
                self.gesture.pinch_threshold
            )

            save_setting(
                "pinch_threshold",
                self.gesture.pinch_threshold
            )

    # 4. GET CURRENT SETTINGS
    def get_settings(self):

        return self.settings.copy()

    # 5. STOP THE VIRTUAL MOUSE
    def stop(self):

        if not self.started:
            return

        self.tracker.stop()

        if self.session_id is not None:

            end_session(
                self.session_id,
                self.total_clicks
            )

            self.session_id = None

        self.gesture.reset()
        self.mouse.reset()

        self.started = False

    # 6. CHECK FOR TRACKING ERRORS
    def get_error(self):

        return self.tracker.get_error()

    # 7. GET CLICK COUNT
    def get_total_clicks(self):

        return self.total_clicks

    # 8. CHECK APPLICATION STATUS
    def is_running(self):

        return self.started and self.tracker.is_running()

    
