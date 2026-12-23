
import cv2
import mediapipe as mp
import time

# -----------------------------
# 1. Model configuration
# -----------------------------

MODEL_PATH = "models/hand_landmarker.task"

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL_PATH),
    running_mode=RunningMode.VIDEO,
    num_hands=1,
    min_hand_detection_confidence=0.5,
    min_hand_presence_confidence=0.5,
    min_tracking_confidence=0.5
)

# -----------------------------
# 2. Start webcam
# -----------------------------

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    print("Error: Could not access webcam.")
    exit()

# -----------------------------
# 3. Start hand detection
# -----------------------------

with HandLandmarker.create_from_options(options) as landmarker:

    while True:
        success, frame = camera.read()

        if not success:
            print("Error: Could not read webcam frame.")
            break

        # Mirror the webcam image
        frame = cv2.flip(frame, 1)

        # Get frame dimensions
        height, width, _ = frame.shape

        # OpenCV uses BGR; MediaPipe input uses RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Convert the frame into a MediaPipe image
        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb_frame
        )

        # VIDEO mode requires an increasing timestamp
        timestamp_ms = int(time.monotonic() * 1000)

        # Detect hand landmarks
        result = landmarker.detect_for_video(
            mp_image,
            timestamp_ms
        )

        # -----------------------------
        # 4. Draw detected landmarks
        # -----------------------------

        if result.hand_landmarks:
            for hand_landmarks in result.hand_landmarks:

                # Draw all 21 landmark points
                for landmark in hand_landmarks:
                    x = int(landmark.x * width)
                    y = int(landmark.y * height)

                    cv2.circle(
                        frame,
                        (x, y),
                        5,
                        (0, 255, 0),
                        cv2.FILLED
                    )

                # Highlight index fingertip (landmark 8)
                index_tip = hand_landmarks[8]
                index_x = int(index_tip.x * width)
                index_y = int(index_tip.y * height)

                cv2.circle(
                    frame,
                    (index_x, index_y),
                    12,
                    (255, 0, 255),
                    cv2.FILLED
                )

                cv2.putText(
                    frame,
                    "Hand Detected",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 255, 0),
                    2
                )

        else:
            cv2.putText(
                frame,
                "No Hand Detected",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 0, 255),
                2
            )

        cv2.imshow("Virtual Mouse - Hand Tracking", frame)

        # Press Q to quit
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

# -----------------------------
# 5. Release resources
# -----------------------------

camera.release()
cv2.destroyAllWindows()

print("Hand tracking program closed.")
