from docx import Document
import os
import cv2
import pytesseract

from pytesseract import Output
from file_processor import detect_faces

from pipeline import analyse_text
from pii_detector import detect_pii
from verification import verify_protected_text

def protect_txt_file(file_path, task_description, output_path=None):
    """
    Protect a TXT file using the existing task-aware text pipeline.
    """

    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    if not file_path.lower().endswith(".txt"):
        raise ValueError("Only TXT files are supported by this function")

    with open(file_path, "r", encoding="utf-8") as file:
        original_text = file.read()

    result = analyse_text(original_text, task_description)

    if output_path is None:
        name, ext = os.path.splitext(file_path)
        output_path = f"{name}_protected{ext}"

    with open(output_path, "w", encoding="utf-8") as file:
        file.write(result["protected_text"])

    return {
        "input_file": file_path,
        "output_file": output_path,
        "protected_text": result["protected_text"],
        "entities": result["entities"],
        "decisions": result["decisions"],
        "verification": result["verification"]
    }

def protect_docx_file(file_path, task_description, output_path=None):
    """
    Apply task-aware PII protection to DOCX paragraphs and tables.
    """

    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    if not file_path.lower().endswith(".docx"):
        raise ValueError("Only DOCX files are supported")

    doc = Document(file_path)

    if output_path is None:
        name, ext = os.path.splitext(file_path)
        output_path = f"{name}_protected{ext}"

    processed_results = []

    def protect_paragraph(paragraph):
        original_text = paragraph.text

        if not original_text.strip():
            return

        result = analyse_text(original_text, task_description)

        # Replace paragraph content with protected text.
        paragraph.text = result["protected_text"]

        processed_results.append({
            "original_text": original_text,
            "protected_text": result["protected_text"],
            "entities": result["entities"],
            "decisions": result["decisions"],
            "verification": result["verification"]
        })

    # Process normal paragraphs.
    for paragraph in doc.paragraphs:
        protect_paragraph(paragraph)

    # Process paragraphs inside tables.
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    protect_paragraph(paragraph)

    doc.save(output_path)

    return {
        "input_file": file_path,
        "output_file": output_path,
        "processed_paragraphs": len(processed_results),
        "results": processed_results
    }

def protect_pdf_file(file_path, task_description, output_path=None):
    """
    Apply task-aware PII redaction to a text-based PDF.
    """

    import fitz

    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    if not file_path.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are supported")

    if output_path is None:
        name, ext = os.path.splitext(file_path)
        output_path = f"{name}_protected{ext}"

    doc = fitz.open(file_path)
    processed_results = []

    try:
        for page in doc:
            page_text = page.get_text()

            if not page_text.strip():
                continue

            result = analyse_text(page_text, task_description)

            for entity in result["decisions"]:
                if entity["action"] != "MASK":
                    continue

                search_text = entity["entity"]
                rectangles = page.search_for(search_text)

                for rect in rectangles:
                    page.add_redact_annot(
                        rect,
                        text=f"[{entity['type']}]",
                        fill=(0, 0, 0)
                    )

            processed_results.append({
                "text": page_text,
                "protected_text": result["protected_text"],
                "decisions": result["decisions"],
                "verification": result["verification"]
            })

            page.apply_redactions()

        doc.save(output_path, garbage=4, deflate=True)

    finally:
        doc.close()

    return {
        "input_file": file_path,
        "output_file": output_path,
        "processed_pages": len(processed_results),
        "results": processed_results
    }

def protect_image_file(file_path, task_description, output_path=None):
    """
    Apply task-aware PII masking and face blurring to an image.
    """

    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    if not file_path.lower().endswith((".jpg", ".jpeg", ".png")):
        raise ValueError("Only JPG, JPEG and PNG files are supported")

    if output_path is None:
        name, ext = os.path.splitext(file_path)
        output_path = f"{name}_protected{ext}"

    image = cv2.imread(file_path)

    if image is None:
        raise ValueError("Unable to read image")



    def read_ocr(img):

        import math

        h, w = img.shape[:2]
        scale = min(4.0, max(1.0, 4200 / max(h, w)))

        enlarged = cv2.resize(
            img, None, fx=scale, fy=scale,
            interpolation=cv2.INTER_CUBIC
        )

        sx = enlarged.shape[1] / w
        sy = enlarged.shape[0] / h

        gray = cv2.cvtColor(enlarged, cv2.COLOR_BGR2GRAY)

        # Contrast enhancement.
        clahe = cv2.createCLAHE(
            clipLimit=2.0,
            tileGridSize=(8, 8)
        )

        enhanced = clahe.apply(gray)

        # Noise reduction and sharpening.
        denoised = cv2.bilateralFilter(enhanced, 5, 35, 35)
        smooth = cv2.GaussianBlur(denoised, (0, 0), 1.2)

        sharpened = cv2.addWeighted(
            denoised, 1.6, smooth, -0.6, 0
        )

        # Adaptive thresholding.
        binary = cv2.adaptiveThreshold(
            sharpened,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            41,
            11
        )

        candidates = [
            ("Grayscale", gray, 11),
            ("Enhanced and sharpened", sharpened, 11),
            ("Adaptive threshold", binary, 6)
        ]

        def process_candidate(name, processed, psm):

            data = pytesseract.image_to_data(
                processed,
                lang="eng",
                config=f"--oem 3 --psm {psm}",
                output_type=Output.DICT
            )

            parts = []
            spans = []
            confidences = []
            position = 0
            previous_line = None
            score = 0.0

            for i, value in enumerate(data["text"]):

                word = value.strip()

                if not word:
                    continue

                confidence = float(data["conf"][i])

                if confidence >= 0:
                    confidences.append(confidence)

                score += min(len(word), 24) * max(
                    0, (confidence - 35) / 65
                )

                current_line = (
                    data["block_num"][i],
                    data["par_num"][i],
                    data["line_num"][i]
                )

                if parts:
                    separator = (
                        "\n" if current_line != previous_line
                        else " "
                    )
                    parts.append(separator)
                    position += len(separator)

                start = position
                parts.append(word)
                position += len(word)

                left = data["left"][i]
                top = data["top"][i]
                width = data["width"][i]
                height = data["height"][i]

                x1 = math.floor(left / sx)
                y1 = math.floor(top / sy)
                x2 = math.ceil((left + width) / sx)
                y2 = math.ceil((top + height) / sy)

                spans.append({
                    "start": start,
                    "end": position,
                    "word": {
                        "text": word,
                        "x": x1,
                        "y": y1,
                        "width": x2 - x1,
                        "height": y2 - y1
                    }
                })

                previous_line = current_line

            mean_confidence = (
                sum(confidences) / len(confidences)
                if confidences else 0
            )

            return "".join(parts), spans, {
                "method": name,
                "confidence": round(mean_confidence, 2),
                "score": score,
                "word_count": len(spans)
            }

        results = [
            process_candidate(name, processed, psm)
            for name, processed, psm in candidates
        ]

        best = max(results, key=lambda item: item[2]["score"])

        print("Selected OCR method:", best[2]["method"])
        print("Mean OCR confidence:", best[2]["confidence"])

        return best

    ocr_text, word_spans, original_quality = read_ocr(image)

    if not ocr_text.strip():

        raise ValueError(
            "No readable text detected in the image."
        )

    # Run the existing task-aware text pipeline.
    result = analyse_text(ocr_text, task_description)

    masked_boxes = []

    for decision in result["decisions"]:
        if decision["action"] != "MASK":
            continue

        entity_start = decision["start"]
        entity_end = decision["end"]

        for span in word_spans:
            # Select OCR words overlapping the detected entity.
            if (
                span["start"] < entity_end
                and span["end"] > entity_start
            ):
                word = span["word"]

                x1 = max(0, word["x"])
                y1 = max(0, word["y"])
                x2 = min(image.shape[1], x1 + word["width"])
                y2 = min(image.shape[0], y1 + word["height"])

                if x2 > x1 and y2 > y1:
                    cv2.rectangle(
                        image,
                        (x1, y1),
                        (x2, y2),
                        (0, 0, 0),
                        -1
                    )

                    masked_boxes.append({
                        "x": x1,
                        "y": y1,
                        "width": x2 - x1,
                        "height": y2 - y1
                    })

    # Detect faces using the existing face detector.
    faces = detect_faces(file_path)

    # Blur each detected face in the image being protected.
    for face in faces:
        x = face["x"]
        y = face["y"]
        w = face["width"]
        h = face["height"]

        roi = image[y:y+h, x:x+w]

        if roi.size > 0:
            blurred = cv2.GaussianBlur(
                roi,
                (99, 99),
                30
            )

            image[y:y+h, x:x+w] = blurred


    # Detect QR codes on the original image, without decoding them.
    original = cv2.imread(file_path)
    qr_detector = cv2.QRCodeDetector()
    qr_regions = []

    for scale in (1, 2):

        qr_input = cv2.resize(
            original, None, fx=scale, fy=scale,
            interpolation=cv2.INTER_CUBIC
        )

        try:
            found, points = qr_detector.detectMulti(qr_input)

            if not found:
                found, points = qr_detector.detect(qr_input)

            if found and points is not None:

                for polygon in points.reshape(-1, 4, 2):

                    polygon = (polygon / scale).astype("float32")
                    x, y, w, h = cv2.boundingRect(polygon)

                    pad = max(3, int(0.1 * max(w, h)))

                    x1 = max(0, x - pad)
                    y1 = max(0, y - pad)
                    x2 = min(image.shape[1], x + w + pad)
                    y2 = min(image.shape[0], y + h + pad)

                    duplicate = False

                    for a, b, c, d in qr_regions:

                        intersection = (
                            max(0, min(c, x2) - max(a, x1))
                            * max(0, min(d, y2) - max(b, y1))
                        )

                        if intersection > 0.5 * min(
                            (c-a)*(d-b), (x2-x1)*(y2-y1)
                        ):
                            duplicate = True
                            break

                    if not duplicate and x2 > x1 and y2 > y1:
                        qr_regions.append((x1, y1, x2, y2))

        except cv2.error:
            continue

    for x1, y1, x2, y2 in qr_regions:

        cv2.rectangle(
            image,
            (x1, y1),
            (x2-1, y2-1),
            (0, 0, 0),
            -1
        )

        masked_boxes.append({
            "x": x1,
            "y": y1,
            "width": x2-x1,
            "height": y2-y1
        })

    print("QR codes masked:", len(qr_regions))

    # Save the protected image.
    success = cv2.imwrite(output_path, image)

    # Verify the actual protected image
    protected_image = cv2.imread(output_path)

    if protected_image is None:
       raise RuntimeError("Could not read the protected image for verification.")

    final_ocr_text, _, protected_quality = read_ocr(protected_image)

    # Detect PII remaining in the protected image.
    verification = verify_protected_text(
        final_ocr_text,
        detect_pii,
        result["decisions"]
    )


    verification["original_ocr_quality"] = original_quality
    verification["protected_ocr_quality"] = protected_quality
    verification["manual_review_required"] = True

    if verification["residual_count"] == 0:
        verification["verification_status"] = "REVIEW_REQUIRED"

    # Record entities originally retained by task-aware decisions.
    verification["originally_retained_entities"] = [
        {
            "entity": item["entity"],
            "type": item["type"]
        }
        for item in result["decisions"]
        if item["action"] == "RETAIN"
    ]


    print("\nFINAL IMAGE VERIFICATION")
    print("Residual PII:", verification["residual_count"])
    print("Residual entities:", verification["residual_entities"])
    print("Intentionally retained:", verification["intentionally_retained_count"])
    
    if not success:
        raise IOError("Could not save protected image")

    return {
        "input_file": file_path,
        "output_file": output_path,
        "ocr_text": ocr_text,
        "entities": result["entities"],
        "decisions": result["decisions"],
        "masked_regions": masked_boxes,
        "faces_detected": len(faces),
        "qr_codes_masked": len(qr_regions),
        "verification": verification,
        "final_ocr_text": final_ocr_text
    }

    