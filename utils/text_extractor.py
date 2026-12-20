import os
import pymupdf
from docx import Document


def extract_text(file_path):
    extension = os.path.splitext(file_path)[1].lower()

    # Extract text from PDF
    if extension == ".pdf":
        text = ""

        pdf = pymupdf.open(file_path)

        for page in pdf:
            text += page.get_text() + "\n"

        pdf.close()

        return text

    # Extract text from TXT
    elif extension == ".txt":
        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()

    # Extract text from DOCX
    elif extension == ".docx":
        document = Document(file_path)

        text = ""

        for paragraph in document.paragraphs:
            text += paragraph.text + "\n"

        return text

    else:
        return "Unsupported file format."