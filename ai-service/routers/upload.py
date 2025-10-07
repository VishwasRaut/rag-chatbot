# from fastapi import APIRouter, UploadFile, Form, HTTPException
# from rag_pipeline.embed import get_embeddings
# from rag_pipeline.split import split_text
# from rag_pipeline.store import store_vectors
# from utils.file_utils import save_file_to_disk
# from utils.pdf_parser import extract_text_from_pdf
# import uuid

# router = APIRouter()

# @router.post("/")
# async def process_pdf(file: UploadFile, user_id: str = Form(...)):
#     try:
#         # 1. Save uploaded file locally
#         file_path = save_file_to_disk(file)
#         storage_id = str(uuid.uuid4())  # For traceability

#         # 2. Extract text
#         text = extract_text_from_pdf(file_path)
#         if not text:
#             raise HTTPException(status_code=400, detail="Could not extract text from PDF")

#         # 3. Chunk it
#         chunks = split_text(text)
#         if not chunks:
#             raise HTTPException(status_code=400, detail="Text splitting failed")

#         # 4. Generate embeddings
#         embeddings = get_embeddings(chunks)

#         # 5. Store vectors in MongoDB
#         inserted_count = store_vectors(embeddings, chunks, user_id, storage_id)

#         return {
#             "status": "success",
#             "chunks_stored": inserted_count,
#             "file_path": storage_id
#         }

#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))


from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from typing import List
from auth.auth_router import get_current_user  #  Get authenticated user
from utils.pdf_parser import chunk_pdf_and_store  #  Handles full upload -> chunk -> embed -> store pipeline

router = APIRouter()

@router.post("/")
async def upload_documents(
    files: List[UploadFile] = File(...),
    user=Depends(get_current_user)
):
    try:
        user_id = user["sub"]  # Extract user ID from token

        for file in files:
            contents = await file.read()
            file.file.seek(0)  # Reset pointer for re-read (in save_file_to_disk)
            chunk_pdf_and_store(file, contents, user_id=user_id)

        return {"message": "Files uploaded and processed successfully"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
