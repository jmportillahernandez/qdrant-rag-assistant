from pypdf import PdfReader


def extract_pdf_text(file_path: str) -> list[dict]:
    reader = PdfReader(file_path)
    pages = []

    for index, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append({
                "page": index,
                "text": text
            })

    return pages