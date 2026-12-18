import fitz

from config import settings


class PDFError(Exception):
    """A user-facing problem with the uploaded PDF."""


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    try:
        document = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as exc:
        raise PDFError("Unable to read PDF.") from exc

    try:
        if document.is_encrypted:
            raise PDFError("Password-protected PDFs are not supported.")
        if document.page_count > settings.MAX_PAGES:
            raise PDFError(f"PDF has too many pages (maximum is {settings.MAX_PAGES}).")

        parts = [page.get_text() for page in document]
    finally:
        document.close()

    return "\n".join(parts)
