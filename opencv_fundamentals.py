import cv2

#open the default webcam
camera = cv2.VideoCapture(0,cv2.CAP_DSHOW)

if not camera.isOpened():
      print("Could not access webcam.")
      exit()

print("OpenCV fundamentals started!")
print("Press G for grayscale.")
print("Press C for color.")
print("Press Q to quit.")

while True:

      # 2. Capture a frame
      success,frame=camera.read()

      if not success:
             print("Could not read frame.")
             break
      
      #3. Mirror the frame       
      frame = cv2.flip(frame,1)

      # 4. Get image dimensions
      height, width, channels = frame.shape

       # 5. Draw a rectangle
      cv2.rectangle(
            frame,
            (20,20),
            (width-20,height-20),
            (0,255,0),
            2
      )

        # 6. Draw a circle at the center
      center_x = width // 2
      center_y = height // 2

      cv2.circle(
            frame,
            (center_x, center_y),
            50,
            (255, 0, 0),
            2
        )

        # 7. Draw a horizontal line
      cv2.line(
            frame,
            (0, center_y),
            (width, center_y),
            (0, 255, 255),
            2
        )

        # 8. Display image dimensions
      cv2.putText(
            frame,
            f"Width: {width} Height: {height}",
            (30, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

       # 9. Display color or grayscale
      key = cv2.waitKey(1) & 0xFF

      if key == ord('g'):
        gray_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY
        )
        cv2.imshow("OpenCV Fundamentals", gray_frame)

      else:
        cv2.imshow("OpenCV Fundamentals", frame)

    # 10. Quit
      if key == ord('q'):
        break



# 11. Release resources
camera.release()
cv2.destroyAllWindows()

print("Program closed successfully!")