import cv2
import mediapipe as mp
import time
import threading

from src.config import (
    MODEL_PATH,
    CAMERA_INDEX,
    CAMERA_WIDTH,
    CAMERA_HEIGHT,
    MAX_HANDS,
    MIN_DETECTION_CONFIDENCE,
    MIN_HAND_PRESENCE_CONFIDENCE,
    MIN_TRACKING_CONFIDENCE
)


class HandTracker:

    def __init__(self):

        self.camera = None

        self._thread = None
        self._stop_event = threading.Event()
        self._lock = threading.Lock()

        self._latest_frame = None
        self._latest_landmarks = []

        self._running = False
        self._error = None

    # START HAND TRACKING
    def start(self):

        if self._thread is not None and self._thread.is_alive():
            return

        self._stop_event.clear()
        self._error = None

        self._thread = threading.Thread(
            target=self._tracking_loop,
            daemon=True
        )

        self._thread.start()

    # BACKGROUND TRACKING LOOP
    def _tracking_loop(self):

        self.camera = cv2.VideoCapture(
            CAMERA_INDEX,
            cv2.CAP_DSHOW
        )

        if not self.camera.isOpened():
            self._error = "Could not access webcam."
            self.camera.release()
            self.camera = None
            return

        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)

        self._running = True

        try:

            BaseOptions = mp.tasks.BaseOptions
            HandLandmarker = mp.tasks.vision.HandLandmarker
            HandLandmarkerOptions = (
                mp.tasks.vision.HandLandmarkerOptions
            )
            RunningMode = mp.tasks.vision.RunningMode

            options = HandLandmarkerOptions(
                base_options=BaseOptions(
                    model_asset_path=str(MODEL_PATH)
                ),
                running_mode=RunningMode.VIDEO,
                num_hands=MAX_HANDS,
                min_hand_detection_confidence=MIN_DETECTION_CONFIDENCE,
                min_hand_presence_confidence=MIN_HAND_PRESENCE_CONFIDENCE,
                min_tracking_confidence=MIN_TRACKING_CONFIDENCE
            )

            with HandLandmarker.create_from_options(options) as landmarker:

                last_timestamp = 0

                while not self._stop_event.is_set():

                    success, frame = self.camera.read()

                    if not success:
                        self._error = "Could not read webcam frame."
                        break

                    # Mirror the webcam image
                    frame = cv2.flip(frame, 1)

                    # Convert BGR to RGB
                    rgb_frame = cv2.cvtColor(
                        frame,
                        cv2.COLOR_BGR2RGB
                    )

                    mp_image = mp.Image(
                        image_format=mp.ImageFormat.SRGB,
                        data=rgb_frame
                    )

                    # MediaPipe requires increasing timestamps
                    timestamp_ms = time.monotonic_ns() // 1_000_000
                    timestamp_ms = max(
                        timestamp_ms,
                        last_timestamp + 1
                    )
                    last_timestamp = timestamp_ms

                    result = landmarker.detect_for_video(
                        mp_image,
                        timestamp_ms
                    )

                    # Convert landmarks into simple coordinate tuples
                    detected_landmarks = []

                    if result.hand_landmarks:

                        for hand in result.hand_landmarks:

                            hand_points = [
                                (point.x, point.y, point.z)
                                for point in hand
                            ]

                            detected_landmarks.append(hand_points)

                    # Safely share the newest result with the GUI
                    with self._lock:

                        self._latest_frame = frame.copy()
                        self._latest_landmarks = detected_landmarks

        except Exception as error:

            self._error = str(error)

        finally:

            if self.camera is not None:
                self.camera.release()
                self.camera = None

            self._running = False

    # GET THE LATEST CAMERA FRAME AND LANDMARKS
    def get_latest_data(self):

        with self._lock:

            if self._latest_frame is None:
                return None, []

            return (
                self._latest_frame.copy(),
                self._latest_landmarks.copy()
            )

    # CHECK WHETHER TRACKING IS ACTIVE
    def is_running(self):

        return self._running

    # GET ANY ERROR
    def get_error(self):

        return self._error

    # STOP HAND TRACKING
    def stop(self):

        self._stop_event.set()

        if self._thread is not None:
            self._thread.join(timeout=3)

        self._running = False