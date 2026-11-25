import cv2 as cv
import sys

camera = cv.VideoCapture(0,cv.CAP_DSHOW)

if not camera.isOpened():
    print("Could not access webcam")
    sys.exit()



print("Image preprocessing started!")
print("Press I to inspect image information.")
print("Press Q to quit.")

while True:
    success,frame = camera.read()

    if not success:
        print('error! could not read frame')
        break

    frame = cv.flip(frame,1)

    height,width = frame.shape[:2]

    resized_frame = cv.resize(
        frame,
        (480,360),
        interpolation=cv.INTER_AREA
    )

    x1 = width // 4
    y1 = height // 4
    x2 = 3 * width // 4
    y2 = 3 * height // 4

    # 7. Crop the selected region
    roi = frame[y1:y2, x1:x2]

    # 8. Apply Gaussian blur
    blurred_frame = cv.GaussianBlur(
        frame,
        (3, 3),
        0
    )

      # 9. Convert BGR to RGB
    rgb_frame = cv.cvtColor(
        frame,
        cv.COLOR_BGR2RGB
    )

    # 10. Draw ROI boundary on original frame
    cv.rectangle(
        frame,
        (x1, y1),
        (x2, y2),
        (0, 255, 0),
        2
    )

    # 11. Display the results
    cv.imshow("Original with ROI", frame)
    cv.imshow("Resized Frame", resized_frame)
    cv.imshow("Cropped ROI", roi)
    cv.imshow("Gaussian Blur", blurred_frame)

    # 12. Keyboard controls
    key = cv.waitKey(1) & 0xFF

    if key == ord('i'):
        print("Original dimensions:", width, "x", height)
        print("Resized dimensions:", resized_frame.shape)
        print("ROI dimensions:", roi.shape)
        print("RGB dimensions:", rgb_frame.shape)
        print("RGB first pixel:", rgb_frame[0, 0])

    if key == ord('q'):
        break

# 13. Release resources
camera.release()
cv.destroyAllWindows()

print("Image preprocessing completed!")



