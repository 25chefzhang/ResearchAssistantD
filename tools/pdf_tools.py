"""PDF extraction and processing tools."""

import fitz  # PyMuPDF


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract full text from a PDF file.

    Args:
        pdf_path: Path to the PDF file.

    Returns:
        Concatenated text from all pages.
    """
    doc = fitz.open(pdf_path)
    text_parts = []
    for page in doc:
        text_parts.append(page.get_text())
    doc.close()
    return "\n\n".join(text_parts)


def get_pdf_metadata(pdf_path: str) -> dict:
    """Get PDF metadata: title, author, page count.

    Args:
        pdf_path: Path to the PDF file.

    Returns:
        Dict with title, author, page_count, format.
    """
    doc = fitz.open(pdf_path)
    meta = doc.metadata
    page_count = len(doc)
    doc.close()
    return {
        "title": meta.get("title", "Unknown"),
        "author": meta.get("author", "Unknown"),
        "page_count": page_count,
        "format": meta.get("format", "PDF"),
    }
