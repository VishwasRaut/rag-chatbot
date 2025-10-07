# from fastapi import APIRouter, HTTPException
# from db.mongo import chat_history_collection
# from models.schemas import ChatHistoryItem
# from typing import List

# router = APIRouter()

# @router.get("/history/{user_id}", response_model=List[ChatHistoryItem])
# async def get_user_history(user_id: str):
#     chats = list(chat_history_collection.find({"user_id": user_id}))
#     if not chats:
#         raise HTTPException(status_code=404, detail="No history found")
#     for c in chats:
#         c["_id"] = str(c["_id"])  # convert ObjectId to string
#     return chats


from fastapi import APIRouter, HTTPException, Depends
from db.mongo import chat_history_collection
from models.schemas import ChatHistoryItem
from auth.auth_router import get_current_user
from datetime import datetime
from typing import List

router = APIRouter()

# @router.get("/", response_model=List[ChatHistoryItem])
# async def get_user_history(user=Depends(get_current_user)):
#     try:
#         user_id = user["sub"]
#         chats = list(chat_history_collection.find({"user_id": user_id}))
#         for chat in chats:
#             chat["_id"] = str(chat["_id"])
#         return chats
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

@router.get("/", response_model=List[ChatHistoryItem])
async def get_user_history(user=Depends(get_current_user)):
    try:
        user_id = user["sub"]
        chats = list(chat_history_collection.find({"user_id": user_id}))

        if not chats:
            raise HTTPException(status_code=404, detail="No history found")

        for c in chats:
            c["_id"] = str(c["_id"])  # Convert ObjectId to string
            if "timestamp" in c and isinstance(c["timestamp"], datetime):
                c["timestamp"] = c["timestamp"].isoformat()  # ✅ Convert datetime to string

        return chats

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))