import cv2
import numpy as np
from number_plate import read_number_plate

# Create sample number plate
image = np.ones((150, 600, 3), dtype=np.uint8) * 255

cv2.putText(
    image,
    "TN09AB1234",
    (30, 100),
    cv2.FONT_HERSHEY_SIMPLEX,
    2,
    (0, 0, 0),
    4
)

cv2.imwrite("sample_plate.png", image)

# Read number plate
result = read_number_plate(image)

print("DETECTED NUMBER:", result)

cv2.imshow("Sample Number Plate", image)
cv2.waitKey(0)
cv2.destroyAllWindows()