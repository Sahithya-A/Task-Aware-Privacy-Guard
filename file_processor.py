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

    image = cv2.imread(file_path)

    if image is None:
        return []

    h, w = image.shape[:2]

    scale = min(3.0, max(1.0, 1800 / max(h, w)))

    enlarged = cv2.resize(
        image, None, fx=scale, fy=scale,
        interpolation=cv2.INTER_CUBIC
    )

    gray = cv2.cvtColor(enlarged, cv2.COLOR_BGR2GRAY)
    gray = cv2.equalizeHist(gray)

    cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades +
        "haarcascade_frontalface_default.xml"
    )

    if cascade.empty():
        raise RuntimeError("Face detector could not be loaded")

    faces = cascade.detectMultiScale(
        gray,
        scaleFactor=1.05,
        minNeighbors=4,
        minSize=(max(20, int(22 * scale)),
                 max(20, int(22 * scale)))
    )

    sx = enlarged.shape[1] / w
    sy = enlarged.shape[0] / h

    results = []

    for x, y, fw, fh in faces:

        pad = int(0.15 * max(fw, fh))

        x1 = max(0, int((x - pad) / sx))
        y1 = max(0, int((y - pad) / sy))
        x2 = min(w, int((x + fw + pad) / sx) + 1)
        y2 = min(h, int((y + fh + pad) / sy) + 1)

        results.append({
            "x": x1,
            "y": y1,
            "width": x2 - x1,
            "height": y2 - y1
        })

    print("Faces detected:", len(results))

    return results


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
