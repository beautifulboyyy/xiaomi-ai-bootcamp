from io import BytesIO

from pypdf import PdfReader


def extract_pdf_text(content: bytes) -> str:
    reader = PdfReader(BytesIO(content))
    pages = []
    for page in reader.pages:
        text = page.extract_text() or ""
        pages.append(text.strip())
    extracted = "\n\n".join(part for part in pages if part)
    if not extracted.strip():
        raise ValueError("PDF text extraction returned empty text")
    return extracted


def infer_candidate_name(filename: str, extracted_text: str) -> str:
    lines = [line.strip() for line in extracted_text.splitlines() if line.strip()]
    for line in extracted_text.splitlines():
        cleaned = line.strip()
        if cleaned.startswith("姓名"):
            return cleaned.replace("姓名", "", 1).replace("：", "").replace(":", "").strip() or filename
    if lines and len(lines[0]) <= 20:
        return lines[0]
    return filename.rsplit(".", 1)[0]
