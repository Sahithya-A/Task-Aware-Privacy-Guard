import re
import os
import fitz
import cv2
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

from PIL import Image
from docx import Document
from pii_detector import detect_pii


def extract_text(file_path):
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".txt":
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()

    elif ext == ".pdf":
        doc = fitz.open(file_path)
        text = ""

        for page in doc:
            page_text = page.get_text()

            if len(page_text.strip()) < 20:
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                img = Image.frombytes(
                    "RGB", [pix.width, pix.height], pix.samples
                )
                page_text = pytesseract.image_to_string(img)

            text += page_text + "\n"

        return text

    elif ext == ".docx":
        doc = Document(file_path)
        text = "\n".join(p.text for p in doc.paragraphs)

        for table in doc.tables:
            for row in table.rows:
                text += "\n" + " ".join(cell.text for cell in row.cells)

        return text

    elif ext in [".jpg", ".jpeg", ".png"]:
        img = cv2.imread(file_path)

        # Enlarge image
        img = cv2.resize(img, None, fx=3, fy=3,
                     interpolation=cv2.INTER_CUBIC)

        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # Improve text contrast
        gray = cv2.threshold(
            gray, 0, 255,
            cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )[1]

        text = pytesseract.image_to_string(
            gray, config="--psm 6"
        )

        text = re.sub(r"(?m)^[^\w]*", "", text)

        return text

    else:
        raise ValueError("Unsupported file format")


def detect_faces(file_path):
    print("\nDEBUG: Face detection started")
    print("File:", os.path.abspath(file_path))

    image = cv2.imread(file_path)

    if image is None:
        print("ERROR: Image could not be loaded")
        return []

    print("Image dimensions:", image.shape)

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray = cv2.equalizeHist(gray)

    cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    cascade = cv2.CascadeClassifier(cascade_path)

    print("Cascade loaded:", not cascade.empty())

    faces = cascade.detectMultiScale(
        gray, scaleFactor=1.05, minNeighbors=5, minSize=(80, 80)
    )

    print("Faces found:", len(faces))

    return [
        {"x": int(x), "y": int(y), "width": int(w), "height": int(h)}
        for x, y, w, h in faces
    ]

def process_file(file_path):
    text = extract_text(file_path)
    entities = detect_pii(text)

    ext = os.path.splitext(file_path)[1].lower()
    faces = []

    if ext in [".jpg", ".jpeg", ".png"]:
        faces = detect_faces(file_path)

    return {
        "text": text,
        "entities": entities,
        "faces": faces
    }
