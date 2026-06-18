"""OCR pipeline: pdfplumber for PDFs, pytesseract for images."""


class UnreadableFileError(Exception):
    """File could not be read or yielded no extractable text."""


def extract_text_from_pdf(file_path: str) -> str:
    try:
        import pdfplumber
    except ImportError as exc:
        raise UnreadableFileError("pdfplumber is not installed") from exc

    parts: list[str] = []
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    parts.append(text)
    except Exception as exc:
        raise UnreadableFileError(f"Could not read PDF: {exc}") from exc

    combined = "\n".join(parts).strip()
    if not combined:
        raise UnreadableFileError("PDF contained no extractable text")
    return combined


def extract_text_from_image(file_path: str) -> str:
    try:
        import pytesseract
        from PIL import Image
    except ImportError as exc:
        raise UnreadableFileError("pytesseract or Pillow is not installed") from exc

    try:
        image = Image.open(file_path)
        text = pytesseract.image_to_string(image)
    except Exception as exc:
        raise UnreadableFileError(f"Could not OCR image: {exc}") from exc

    if not text or not text.strip():
        raise UnreadableFileError("Image contained no extractable text")
    return text.strip()


def extract_text(file_path: str, content_type: str | None) -> str:
    ct = (content_type or "").lower()
    if ct == "application/pdf" or file_path.lower().endswith(".pdf"):
        return extract_text_from_pdf(file_path)
    if ct in ("image/jpeg", "image/jpg", "image/png") or file_path.lower().endswith((".jpg", ".jpeg", ".png")):
        return extract_text_from_image(file_path)
    raise UnreadableFileError(f"Unsupported file type: {content_type}")
