
import cv2
import pyautogui

from src.app_controller import VirtualMouseController
from src.database import get_session_history


app = VirtualMouseController()

print("Virtual Mouse Application Test")
print("--------------------------------")
print("Move your index finger to control the cursor.")
print("Pinch your thumb and index finger to left-click.")
print("Press Q in the camera preview to stop.")
print("Emergency stop: move the physical mouse to the top-left corner.")

app.start()

try:

    while True:

        frame, status = app.process_latest_frame()

        if frame is not None:

            cv2.imshow(
                "Virtual Mouse - Application Test",
                frame
            )

        error = app.get_error()

        if error:

            print("Tracking error:", error)
            break

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

except pyautogui.FailSafeException:

    print("Emergency stop activated.")

except KeyboardInterrupt:

    print("Program interrupted.")

finally:

    app.stop()
    cv2.destroyAllWindows()

    print("\nSession finished.")
    print("Total clicks:", app.get_total_clicks())

    print("\nSaved session history:")

    for session in get_session_history():

        print(session)
