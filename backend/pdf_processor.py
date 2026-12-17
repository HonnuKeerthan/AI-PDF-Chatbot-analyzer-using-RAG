import pymupdf
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)

def process(data: bytes, metadata: dict):
    """PDF bytes -> overlapping chunks that each remember their page number."""
    try:
        with pymupdf.open(stream=data, filetype="pdf") as pdf:
            if pdf.needs_pass:
                raise ValueError("Password-protected PDFs are not supported.")
            pages = [Document(page_content=p.get_text().strip(), metadata={**metadata, "page": i})
                     for i, p in enumerate(pdf, 1)]
    except pymupdf.FileDataError:
        raise ValueError("This file is damaged or not a real PDF.")
    chunks = splitter.split_documents([p for p in pages if p.page_content])
    if not chunks:
        raise ValueError("No text found. This looks like a scanned PDF and needs OCR first.")
    return chunks
