import cv2
import pyautogui

from src.hand_tracking import HandTracker
from src.gesture_control import GestureController
from src.mouse_control import MouseController


# INITIALIZE ALL THREE COMPONENTS
tracker = HandTracker()
gesture = GestureController()
mouse = MouseController()

print("Virtual Mouse integration test")
print("-------------------------------")
print("Move your index finger to control the cursor.")
print("Pinch thumb and index finger to left-click.")
print("Press Q inside the camera preview to stop.")
print("Move the physical mouse to the top-left corner for emergency stop.")

tracker.start()

try:

    while True:

        frame, hands = tracker.get_latest_data()

        if frame is not None:

            if hands:

                # USE THE FIRST DETECTED HAND
                landmarks = hands[0]

                # GET INDEX FINGERTIP COORDINATES
                index_tip = landmarks[8]

                index_x = index_tip[0]
                index_y = index_tip[1]

                # MOVE THE COMPUTER CURSOR
                mouse.move_cursor(index_x, index_y)

                # RECOGNIZE HAND GESTURES
                gesture_result = gesture.process(landmarks)

                # PERFORM A LEFT CLICK WHEN A NEW PINCH BEGINS
                if gesture_result["left_click"]:

                    mouse.left_click()

                # DISPLAY INDEX FINGERTIP ON CAMERA PREVIEW
                height, width, _ = frame.shape

                point_x = int(index_x * width)
                point_y = int(index_y * height)

                cv2.circle(
                    frame,
                    (point_x, point_y),
                    12,
                    (255, 0, 255),
                    cv2.FILLED
                )

                if gesture_result["pinching"]:

                    status = "LEFT CLICK GESTURE"
                    color = (0, 255, 0)

                else:

                    status = "Tracking Active"
                    color = (255, 255, 0)

            else:

                gesture.reset()

                status = "No Hand Detected"
                color = (0, 0, 255)

            # DISPLAY STATUS
            cv2.putText(
                frame,
                status,
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                color,
                2
            )

            cv2.imshow(
                "Virtual Mouse - Integration Test",
                frame
            )

        # CHECK FOR TRACKING ERRORS
        error = tracker.get_error()

        if error:
            print("Tracking error:", error)
            break

        # QUIT USING Q IN THE OPENCV WINDOW
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:

    tracker.stop()
    cv2.destroyAllWindows()

    print("Virtual Mouse integration test stopped.")