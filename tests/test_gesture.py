import cv2

from src.hand_tracking import HandTracker
from src.gesture_control import GestureController


tracker = HandTracker()
gesture = GestureController()

print("Starting gesture recognition...")
print("Bring your thumb and index fingertip together.")
print("Press Q in the camera preview to stop.")

tracker.start()

try:

    while True:

        frame, hands = tracker.get_latest_data()

        if frame is not None:

            if hands:

                result = gesture.process(hands[0])

                if result["pinching"]:

                    status = "PINCH DETECTED"

                    color = (0, 255, 0)

                else:

                    status = "No Gesture"

                    color = (0, 0, 255)

            else:

                gesture.reset()

                status = "No Hand Detected"

                color = (0, 0, 255)

            cv2.putText(
                frame,
                status,
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                color,
                2
            )

            cv2.imshow("Virtual Mouse - Gesture Test", frame)

        error = tracker.get_error()

        if error:
            print("Tracking error:", error)
            break

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:

    tracker.stop()
    cv2.destroyAllWindows()

print("Gesture recognition stopped.")