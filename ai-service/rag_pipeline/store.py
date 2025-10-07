from db.mongo import get_vector_collection

def store_vectors(vectors, chunks, user_id: str, file_path: str) -> int:
    collection = get_vector_collection()

    docs = []
    for vector, chunk in zip(vectors, chunks):
        docs.append({
            "vector": vector,
            "text": chunk,
            "user_id": user_id,
            "file_path": file_path
        })

    result = collection.insert_many(docs)
    return len(result.inserted_ids)
