# from fastapi import APIRouter, HTTPException
# from db.mongo import vector_collection

# router = APIRouter()

# @router.get("/documents/{user_id}")
# async def list_documents(user_id: str):
#     try:
#         # Aggregate documents by file_path for this user
#         pipeline = [
#             {"$match": {"user_id": user_id}},
#             {"$group": {
#                 "_id": "$file_path",
#                 "chunk_count": {"$sum": 1}
#             }},
#             {"$project": {
#                 "file_path": "$_id",
#                 "chunk_count": 1,
#                 "_id": 0
#             }}
#         ]
#         documents = list(vector_collection.aggregate(pipeline))
#         return documents

#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

from fastapi import APIRouter, HTTPException, Depends
from db.mongo import vector_collection
from auth.auth_router import get_current_user

router = APIRouter()

@router.get("/")
async def list_documents(user=Depends(get_current_user)):
    try:
        user_id = user["sub"]

        pipeline = [
            {"$match": {"user_id": user_id}},
            {"$group": {
                "_id": "$file_path",
                "chunk_count": {"$sum": 1}
            }},
            {"$project": {
                "file_path": "$_id",
                "chunk_count": 1,
                "_id": 0
            }}
        ]
        documents = list(vector_collection.aggregate(pipeline))
        return documents

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
