import fitz  # PyMuPDF
import uuid
from rag_pipeline.split import split_text
from rag_pipeline.embed import get_embeddings
from rag_pipeline.store import store_vectors
from utils.file_utils import save_file_to_disk

def extract_text_from_pdf(file_path: str) -> str:
    text = ""

    try:
        with fitz.open(file_path) as doc:
            for page in doc:
                text += page.get_text()

    except Exception as e:
        raise RuntimeError(f"Failed to extract text: {str(e)}")

    return text.strip()


def chunk_pdf_and_store(file, file_bytes: bytes, user_id: str):
    # ✅ Save uploaded file locally
    file_path = save_file_to_disk(file)

    # ✅ Extract text from PDF
    text = extract_text_from_pdf(file_path)
    if not text:
        raise ValueError("Could not extract text from the uploaded PDF")

    # ✅ Split text into chunks
    chunks = split_text(text)
    if not chunks:
        raise ValueError("No chunks created from PDF")

    # ✅ Generate embeddings
    embeddings = get_embeddings(chunks)

    # ✅ Store vectors with metadata
    file_id = str(uuid.uuid4())
    store_vectors(embeddings, chunks, user_id, file_id)