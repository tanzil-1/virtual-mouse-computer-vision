
import cv2

# Open the default webcam
camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

# Check whether camera opened successfully
if not camera.isOpened():
    print("Error: Could not access webcam.")
    exit()

print("Webcam connected successfully!")
print("Press Q to close the webcam.")

while True:

    # Capture a frame
    success, frame = camera.read()

    if not success:
        print("Error: Could not read frame.")
        break

    # Mirror the webcam image
    frame = cv2.flip(frame, 1)

    # Display the video
    cv2.imshow("My First OpenCV Video", frame)

    # Exit when Q is pressed
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release camera resources
camera.release()
cv2.destroyAllWindows()

print("Webcam closed successfully!")
