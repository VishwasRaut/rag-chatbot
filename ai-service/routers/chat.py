# from fastapi import APIRouter, HTTPException
# from models.schemas import ChatRequest, ChatResponse
# from rag_pipeline.retrieve import get_top_k_chunks
# from langchain_google_genai import ChatGoogleGenerativeAI
# from langchain.chains.qa_with_sources import load_qa_with_sources_chain
# from langchain.schema import Document  # ✅ Required for proper document formatting
# from db.mongo import chat_history_collection  # 🔁 Make sure this import is present at the top
# from rag_pipeline.rerank import rerank_documents  # ✅ Add this at the top
# from fastapi.responses import StreamingResponse
# from fastapi import APIRouter, HTTPException
# from fastapi.responses import StreamingResponse
# from langchain.callbacks.streaming_stdout import StreamingStdOutCallbackHandler
# from langchain.schema.messages import HumanMessage

# from datetime import datetime
# import os
# from dotenv import load_dotenv

# load_dotenv()

# router = APIRouter()

# @router.post("/", response_model=ChatResponse)
# async def chat_rag(request: ChatRequest):
#     try:
#         # Step 1: Retrieve top-K chunks from MongoDB
#         top_chunks = get_top_k_chunks(request.question, request.user_id)

#         if not top_chunks:
#             raise HTTPException(status_code=404, detail="No relevant documents found")

#         # Step 2: Convert chunks to LangChain Document objects
#         reranked_chunks = rerank_documents(request.question, top_chunks)

#         if not reranked_chunks:
#             raise HTTPException(status_code=404, detail="No relevant documents after reranking")

#         # Step 3: Convert to LangChain Document objects
#         docs = [
#             Document(
#                  page_content=chunk["text"],
#                  metadata={"source": chunk["file_path"]}
#      )
#     for chunk in reranked_chunks
# ]
#         sources = [chunk["file_path"] for chunk in top_chunks]

#         # Step 3: Create Gemini LLM instance
#         llm = ChatGoogleGenerativeAI(
#             model="models/gemini-2.5-pro",
#             google_api_key=os.getenv("GEMINI_API_KEY")
#         )

#         # Step 4: Use QA chain from LangChain
#         chain = load_qa_with_sources_chain(llm, chain_type="stuff")

#         result = chain.run({
#             "input_documents": docs,
#             "question": request.question
#         })

#         if "SOURCES:" in result:
#              answer_text, source_text = result.split("SOURCES:")
#              source_text = source_text.strip()
#              sources = list(set(source_text.split(", ")))  # Remove duplicates
#         else:
#              answer_text = result
#              sources = []
#         chat_history_collection.insert_one({
#             "user_id": request.user_id,
#             "session_id": request.session_id,
#             "question": request.question,
#             "answer": answer_text.strip(),
#             "sources": sources,
#             "timestamp": datetime.utcnow()
# })
#         return ChatResponse(answer=answer_text.strip(), sources=sources)
    
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))
    
    
    
# @router.post("/stream", response_class=StreamingResponse)
# async def stream_chat(request: ChatRequest):
#     try:
#         # Retrieve and rerank chunks
#         top_chunks = get_top_k_chunks(request.question, request.user_id)
#         reranked_chunks = rerank_documents(request.question, top_chunks)

#         if not reranked_chunks:
#             raise HTTPException(status_code=404, detail="No relevant documents found")

#         docs = [
#             Document(
#                 page_content=chunk["text"],
#                 metadata={"source": chunk["file_path"]}
#             )
#             for chunk in reranked_chunks
#         ]

#         # Construct prompt using context
#         context = "\n\n".join(doc.page_content for doc in docs)
#         full_prompt = f"Context:\n{context}\n\nQuestion: {request.question}"

#         def gemini_stream():
#             llm = ChatGoogleGenerativeAI(
#                 model="models/gemini-2.5-pro",
#                 google_api_key=os.getenv("GEMINI_API_KEY"),
#                 streaming=True
#             )
#             response = llm.stream([HumanMessage(content=full_prompt)])
#             for chunk in response:
#                 yield chunk.content or ""

#         return StreamingResponse(gemini_stream(), media_type="text/event-stream")

#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))
from fastapi import APIRouter, HTTPException, Depends, Request
from models.schemas import ChatRequest, ChatResponse
from rag_pipeline.retrieve import get_top_k_chunks
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains.qa_with_sources import load_qa_with_sources_chain
from langchain.schema import Document
from db.mongo import chat_history_collection
from rag_pipeline.rerank import rerank_documents
from fastapi.responses import StreamingResponse
from langchain.schema.messages import HumanMessage
from datetime import datetime
from dotenv import load_dotenv
import os

from auth.auth_router import get_current_user  # ✅ Import secure user extraction

load_dotenv()
router = APIRouter()

@router.post("/", response_model=ChatResponse)
async def chat_rag(request: ChatRequest, user=Depends(get_current_user)):
    try:
        user_id = user["sub"]  # ✅ From token
        top_chunks = get_top_k_chunks(request.question, user_id)
        if not top_chunks:
            raise HTTPException(status_code=404, detail="No relevant documents found")

        reranked_chunks = rerank_documents(request.question, top_chunks)
        if not reranked_chunks:
            raise HTTPException(status_code=404, detail="No relevant documents after reranking")

        docs = [
            Document(page_content=chunk["text"], metadata={"source": chunk["file_path"]})
            for chunk in reranked_chunks
        ]

        llm = ChatGoogleGenerativeAI(
            model="models/gemini-2.5-pro",
            google_api_key=os.getenv("GEMINI_API_KEY")
        )
        chain = load_qa_with_sources_chain(llm, chain_type="stuff")

        result = chain.run({
            "input_documents": docs,
            "question": request.question
        })

        if "SOURCES:" in result:
            answer_text, source_text = result.split("SOURCES:")
            source_text = source_text.strip()
            sources = list(set(source_text.split(", ")))
        else:
            answer_text = result
            sources = []

        chat_history_collection.insert_one({
            "user_id": user_id,
            "session_id": request.session_id,
            "question": request.question,
            "answer": answer_text.strip(),
            "sources": sources,
            "timestamp": datetime.utcnow()
        })

        return ChatResponse(answer=answer_text.strip(), sources=sources)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stream", response_class=StreamingResponse)
async def stream_chat(
    request: ChatRequest,
    
    user_email: str = Depends(get_current_user)  # ✅ Secure extraction
):
    try:
        # print("Got request:", request)
        top_chunks = get_top_k_chunks(request.question, user_email["sub"])  # Or ["email"], based on your DB
        reranked_chunks = rerank_documents(request.question, top_chunks)

        if not reranked_chunks:
            raise HTTPException(status_code=404, detail="No relevant documents found")

        docs = [
            Document(
                page_content=chunk["text"],
                metadata={"source": chunk["file_path"]}
            )
            for chunk in reranked_chunks
        ]

        context = "\n\n".join(doc.page_content for doc in docs)
        full_prompt = f"Context:\n{context}\n\nQuestion: {request.question}"

        def gemini_stream():
            llm = ChatGoogleGenerativeAI(
                model="models/gemini-2.5-pro",
                google_api_key=os.getenv("GEMINI_API_KEY"),
                streaming=True
            )
            response = llm.stream([HumanMessage(content=full_prompt)])
            for chunk in response:
                yield chunk.content or ""

        return StreamingResponse(gemini_stream(), media_type="text/event-stream")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
