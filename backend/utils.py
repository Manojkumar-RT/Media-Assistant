import io
import os
import fitz
import pytesseract

from PIL import Image
from pypdf import PdfReader


# Windows Tesseract path
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


# ---------------------------------
# Normal PDF Text
# ---------------------------------
def extract_pdf_text_basic(file):
    reader = PdfReader(file.file)

    pages = []

    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text)

    return "\n".join(pages)


# ---------------------------------
# OCR Images inside PDF
# ---------------------------------
def extract_pdf_images_ocr(file_bytes):
    doc = fitz.open(stream=file_bytes, filetype="pdf")

    all_text = []

    for page_index in range(len(doc)):
        page = doc[page_index]

        image_list = page.get_images(full=True)

        for img in image_list:
            xref = img[0]
            base = doc.extract_image(xref)

            image_bytes = base["image"]

            image = Image.open(io.BytesIO(image_bytes))

            try:
                text = pytesseract.image_to_string(image)
                if text.strip():
                    all_text.append(text)
            except:
                pass

    return "\n".join(all_text)


# ---------------------------------
# Final Combined PDF Extractor
# ---------------------------------
def extract_pdf_text(file):
    file_bytes = file.file.read()

    # Reset pointer for pypdf
    file.file.seek(0)

    normal_text = extract_pdf_text_basic(file)
    image_text = extract_pdf_images_ocr(file_bytes)

    final = f"""
PDF TEXT:
{normal_text}

IMAGE OCR TEXT:
{image_text}
"""

    return final.strip()