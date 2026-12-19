import cv2
import pytesseract
import re

# Tesseract installation path
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

def read_number_plate(plate_image):

    gray = cv2.cvtColor(plate_image, cv2.COLOR_BGR2GRAY)

    # Improve image quality
    gray = cv2.resize(gray, None, fx=2, fy=2)

    gray = cv2.bilateralFilter(gray, 11, 17, 17)

    _, thresh = cv2.threshold(
        gray, 0, 255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    # Read number plate text
    config = (
        "--oem 3 --psm 7 "
        "-c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    )

    text = pytesseract.image_to_string(
        thresh, config=config
    )

    plate_number = re.sub(
        r"[^A-Z0-9]", "", text.upper()
    )

    return plate_number