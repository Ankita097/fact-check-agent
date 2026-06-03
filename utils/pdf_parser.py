import fitz  # PyMuPDF
import logging
from typing import Union, BinaryIO

def extract_text_from_pdf(pdf_file) -> str:
    """
    Extract text from an uploaded PDF file using PyMuPDF.

    Args:
        pdf_file: Uploaded file object from Streamlit (can be bytes or file-like)

    Returns:
        str: Extracted text from the PDF

    Raises:
        Exception: If PDF processing fails
    """
    try:
        # Handle different input types
        if hasattr(pdf_file, 'read'):
            # File-like object (Streamlit UploadedFile)
            pdf_bytes = pdf_file.read()

        elif isinstance(pdf_file, str):
            with open(pdf_file, "rb") as f:
                pdf_bytes = f.read()
        else:
            # Assume it's already bytes
            pdf_bytes = pdf_file

        # Open PDF from bytes
        # doc = fitz.open(stream=pdf_bytes, filetype="pdf")

        if isinstance(pdf_bytes, bytes):
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        else:
            raise Exception(f"Expected bytes, got {type(pdf_bytes)}")

        # Extract text from all pages
        text = ""
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text += page.get_text()
            text += "\n"  # Add newline between pages

        doc.close()
        return text.strip()

    except Exception as e:
        raise Exception(f"Failed to extract text from PDF: {str(e)}")

# Alternative function for file path
def extract_text_from_pdf_path(pdf_path: str) -> str:
    """
    Extract text from a PDF file given its path.

    Args:
        pdf_path: Path to the PDF file

    Returns:
        str: Extracted text from the PDF
    """
    try:
        doc = fitz.open(pdf_path)
        text = ""
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text += page.get_text()
            text += "\n"
        doc.close()
        return text.strip()
    except Exception as e:
        raise Exception(f"Failed to extract text from PDF: {str(e)}")