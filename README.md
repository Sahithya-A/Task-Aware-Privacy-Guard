# Task-Aware Privacy Guard with Residual Leakage Verification

## Overview

A multimodal privacy protection framework that selectively
protects sensitive information while preserving information
relevant to the user's intended task.

## Supported Input Types

- Images: JPG, JPEG, PNG
- Documents: PDF, DOCX
- Plain text

## Frontend Features

- Muted purple-blue dashboard
- Image and document uploads
- Synthetic sample generation
- Image preview and bounding box visualization
- Original and protected output comparison
- Sensitive entity tables
- Task relevance and protection decisions
- Protection statistics and charts
- Residual leakage verification dashboard
- Protected sample output downloads

## Proposed Processing Pipeline

1. Input Processing
2. Sensitive Information Detection
3. Task Relevance Analysis
4. Selective Privacy Protection
5. Residual Leakage Verification
6. Protected Output

## Technologies

Frontend:
- Python 3.14
- Streamlit
- Pandas
- Pillow
- PyMuPDF
- python-docx

Planned Backend:
- Microsoft Presidio
- spaCy
- Tesseract OCR
- OpenCV
- Regular Expressions
- Rule-based task relevance analysis

## Team Responsibilities

Person 1 - Frontend and Integration
- app.py
- interface.py

Person 2 - Sensitive Information Detection
- PII detection
- OCR
- Face detection
- Sensitive region coordinates

Person 3 - Privacy Protection and Verification
- Task relevance analysis
- Selective masking and redaction
- Residual leakage verification
- Evaluation

## Run the Application

    pip install -r requirements.txt
    streamlit run app.py

## Current Status

Multimodal frontend prototype completed.

The sample workflows demonstrate the intended system behaviour.
Automatic sensitive information detection, task relevance,
protection and leakage verification are pending backend integration.

Use synthetic data only until the backend is integrated and tested.
