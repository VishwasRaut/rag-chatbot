from langchain_google_genai import GoogleGenerativeAIEmbeddings
from db.mongo import get_vector_collection
from dotenv import load_dotenv
import os
import numpy as np

load_dotenv()

def cosine_similarity(a, b):
    a, b = np.array(a), np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

# def get_top_k_chunks(query: str, user_id: str, k: int = 5) -> list:
#     # Embed the query
#     gemini_api_key = os.getenv("GEMINI_API_KEY")
#     embedder = GoogleGenerativeAIEmbeddings(
#         model="models/text-embedding-004",
#         google_api_key=gemini_api_key
#     )
    
#     query_vector = embedder.embed_query(query)

#     # Fetch all chunks by user
#     collection = get_vector_collection()
#     docs = list(collection.find({"user_id": user_id}))

#     if not docs:
#         return []

#     # Compute similarity
#     for doc in docs:
#         doc["score"] = cosine_similarity(query_vector, doc["vector"])

#     # Sort by similarity
#     top_docs = sorted(docs, key=lambda x: x["score"], reverse=True)[:k]
#     return top_docs
def get_top_k_chunks(query: str, user_id: str, k: int = 5) -> list:
    # print(f"[get_top_k_chunks] Getting chunks for user: {user_id} and query: {query}")
    gemini_api_key = os.getenv("GEMINI_API_KEY")
    embedder = GoogleGenerativeAIEmbeddings(
        model="models/text-embedding-004",
        google_api_key=gemini_api_key
    )
    query_vector = embedder.embed_query(query)
    # print(f"[get_top_k_chunks] Query vector length: {len(query_vector)}")

    collection = get_vector_collection()
    docs = list(collection.find({"user_id": user_id}))
    # print(f"[get_top_k_chunks] Found {len(docs)} documents")

    if not docs:
        return []

    for doc in docs:
        doc_vector = doc["vector"]
        score = cosine_similarity(query_vector, doc_vector)
        doc["score"] = score

    top_docs = sorted(docs, key=lambda x: x["score"], reverse=True)[:k]

    # for doc in top_docs:
    #     print(f"[get_top_k_chunks] Doc ID: {doc.get('_id')}, Score: {doc['score']:.4f}")

    return top_docs
