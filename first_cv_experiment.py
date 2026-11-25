import cv2
import numpy as np

# Create a blank image
image = np.zeros((500, 700, 3), dtype=np.uint8)
# Draw a rectangle
cv2.rectangle(
image,
(100, 100),
(400, 300),
(0, 255, 0),
3
)
# Add text
cv2.putText(
image,
"My First Computer Vision Project",
(50, 400),
cv2.FONT_HERSHEY_SIMPLEX,
0.8,
(255, 255, 255),
2
)
# Save the image
cv2.imwrite("first_experiment.png", image)

print("Image processing completed!")
print("Image saved successfully.")