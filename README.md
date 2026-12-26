python -m pip check
python -m pytest tests/ -v# Task-Aware Privacy Guard with Residual Leakage Verification

## Overview

Task-Aware Privacy Guard is a multimodal privacy protection system that selectively protects sensitive personal information while preserving information relevant to the user's intended task.

Unlike conventional approaches that attempt to remove all detected personal information, the system uses task relevance analysis to determine which detected entities should be retained and which should be protected.

The protected output is subsequently analysed to identify detectable residual privacy leakage.

## Key Features

- Multimodal support for text, images and documents
- Automatic Personally Identifiable Information (PII) detection
- Rule-based task relevance analysis
- Selective masking and redaction
- Document-aware sensitive field detection
- Multi-pass OCR with image preprocessing
- Face detection and blurring
- Automatic masking of detected QR codes
- Original and protected content comparison
- Sensitive entity and protection decision tables
- Entity distribution charts
- OCR confidence reporting
- Residual leakage verification
- Downloadable protected outputs
- Streamlit dashboard with a muted purple-blue theme

## Supported Input Formats

| Input Type | Supported Formats |
|------------|-------------------|
| Text | Direct text input |
| Images | JPG, JPEG, PNG |
| Documents | TXT, PDF, DOCX |

PDF processing currently supports text-based documents.

## System Architecture

```mermaid
flowchart TD
    A[User Input and Task Description] --> B[Input Processing]
    B --> C[Sensitive Information Detection]
    C --> D[Task Relevance Analysis]
    D --> E[Selective Privacy Protection]
    E --> F[Residual Leakage Verification]
    F --> G[Results and Protected Output]
```

## Processing Pipeline

### 1. Input Processing

Accepts text, image uploads and documents. Image inputs are processed using Optical Character Recognition to extract readable text and its corresponding spatial coordinates.

### 2. Sensitive Information Detection

Microsoft Presidio, spaCy, regular expressions and document-specific rules identify sensitive entities.

Examples include:

- Personal names
- Parent names
- Phone numbers
- Email addresses
- Dates of birth
- Residential addresses
- PAN numbers
- Aadhaar numbers

Detection coverage depends on input quality and the configured recognition rules.

### 3. Task Relevance Analysis

A rule-based decision engine analyses the user-provided task description and assigns a protection action to detected entities.

- RETAIN: Information considered necessary for the task
- MASK: Information not established as necessary for the task

The task description controls privacy decisions. The system does not independently perform tasks such as summarization.

### 4. Selective Privacy Protection

The system applies text replacements, document redactions and image-region masking according to protection decisions.

Detected faces are blurred, and detected QR codes are covered to reduce additional privacy risks.

### 5. Residual Leakage Verification

The protected output is analysed again to identify:

- Potential residual sensitive entities
- Intentionally retained entities that are re-detected
- Cases requiring manual review

Zero detectable residual PII does not guarantee complete privacy.

### 6. Output Presentation

The Streamlit frontend provides:

- Original and protected content comparison
- Detected entities
- Protection decisions and explanations
- Protection statistics
- Verification results
- Downloadable protected outputs

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Core implementation |
| Streamlit | Web application |
| Microsoft Presidio | PII detection |
| spaCy | Named entity recognition |
| Tesseract OCR | Image text extraction |
| OpenCV | Image preprocessing, face and QR detection |
| Regular Expressions | Structured identifier detection |
| Pillow | Image processing |
| PyMuPDF | PDF processing |
| python-docx | Word document processing |
| Pandas | Results visualization |
| Scikit-learn | Evaluation metrics |
| Pytest | Automated testing |

## Project Structure

```text
Task-Aware-Privacy-Guard/
|
|-- app.py
|-- interface.py
|-- pii_detector.py
|-- patterns.py
|-- file_processor.py
|-- file_protection.py
|-- relevance.py
|-- privacy_protection.py
|-- verification.py
|-- pipeline.py
|-- evaluation.py
|-- requirements.txt
|-- README.md
|-- test_detector.py
|-- test_processor.py
|
|-- tests/
|   |-- test_evaluation.py
|   |-- test_pipeline.py
|   |-- test_privacy_protection.py
|   |-- test_relevance.py
|   |-- test_verification.py
|
|-- .streamlit/
    |-- config.toml
```

## Installation

The project has been tested locally on Windows with Python 3.14.

### Clone the repository

```powershell
git clone https://github.com/Sahithya-A/Task-Aware-Privacy-Guard.git
cd Task-Aware-Privacy-Guard
```

### Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Install Python dependencies

```powershell
python -m pip install -r requirements.txt
```

### Install Tesseract OCR on Windows

```powershell
winget install --id UB-Mannheim.TesseractOCR -e
```

The current file processor expects Tesseract at:

```text
C:\Program Files\Tesseract-OCR\tesseract.exe
```

Adjust the configured path in file_processor.py if Tesseract is installed elsewhere.

### Launch the application

```powershell
python -m streamlit run app.py
```

Open:

http://localhost:8501

## Example Usage

1. Select Text, Image or Document mode.
2. Enter or upload synthetic test data.
3. Describe the intended task.
4. Click Analyse & Protect.
5. Review detected information and protection decisions.
6. Inspect the verification report.
7. Download and manually review the protected output.

Example task descriptions:

- Extract the student's name.
- Extract the date of birth.
- Extract the email address.
- Summarize information without personal identifiers.

## Testing and Evaluation

Run the automated test suite using:

```powershell
python -m pytest tests/ -v
```

### Recorded Regression Test Results

| Metric | Result |
|--------|--------|
| Total automated tests | 15 |
| Tests passed | 15 |
| Tests failed | 0 |
| Test pass rate | 100% |

The test pass rate represents the outcome of the existing automated test suite. It is not a measurement of PII detection accuracy or overall privacy effectiveness.

## Limitations

- Text detection currently focuses on English.
- Blurry images may produce inaccurate OCR results.
- Sensitive entities may be missed or incorrectly classified.
- Face and QR code detection may produce false positives or false negatives.
- Scanned PDFs are not supported by the document protection workflow.
- Document headers, embedded images and metadata are not comprehensively protected.
- DOCX formatting may change during text replacement.
- Task relevance analysis is rule-based and may misinterpret complex requests.
- Residual verification depends on the configured detector.
- Application debug output may contain detected sensitive values.

This is an academic prototype. Use synthetic data for demonstrations and testing, and manually inspect protected outputs before sharing.

## Future Enhancements

- Multilingual sensitive information detection
- Advanced OCR and document layout analysis
- Improved face and QR code detection
- Semantic task relevance analysis
- Comprehensive document verification
- Expanded evaluation datasets
- Independent privacy leakage detection

## Team Contributions

### Frontend and Integration

- Streamlit frontend development
- Multimodal input and output interfaces
- Backend integration
- Interactive visualization
- End-to-end application testing

### Sensitive Information Detection

- Presidio and spaCy integration
- Custom regex recognizers
- OCR and face detection
- Sensitive information localization

### Privacy Protection and Verification

- Task relevance analysis
- Selective masking and redaction
- Residual leakage verification
- Evaluation and testing

The final integration includes collaborative improvements across the frontend and backend modules.

## Project Status

Working academic prototype with integrated text, image and document privacy protection workflows.

Developed as part of the Mini Project Work (MPW) course in Artificial Intelligence and Machine Learning at BMS College of Engineering.
