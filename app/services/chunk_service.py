def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 150) -> list[str]:
    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - overlap

    return chunks


def chunk_pages(pages: list[dict]) -> list[dict]:
    items = []
    chunk_index = 0

    for page in pages:
        page_number = page["page"]
        page_chunks = chunk_text(page["text"])

        for content in page_chunks:
            items.append({
                "chunk_index": chunk_index,
                "page": page_number,
                "content": content,
            })
            chunk_index += 1

    return items