import cv2

from src.hand_tracking import HandTracker


tracker = HandTracker()

print("Starting hand tracking...")

tracker.start()

try:

    while True:

        frame, hands = tracker.get_latest_data()

        if frame is not None:

            height, width, _ = frame.shape

            if hands:

                for hand in hands:

                    for x, y, z in hand:

                        point_x = int(x * width)
                        point_y = int(y * height)

                        cv2.circle(
                            frame,
                            (point_x, point_y),
                            5,
                            (0, 255, 0),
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

            cv2.imshow("Virtual Mouse - Tracker Test", frame)

        error = tracker.get_error()

        if error:
            print("Tracking error:", error)
            break

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:

    tracker.stop()
    cv2.destroyAllWindows()

print("Tracking stopped.")