from fastapi import APIRouter, HTTPException
from db.mongo import chat_history_collection, vector_collection
from pymongo import ASCENDING, DESCENDING
from services.cleanup import run_cleanup
from db.mongo import feedback_collection

# router = APIRouter()
router = APIRouter(prefix="/admin", tags=["Admin"])  # 👈 Use prefix for all


@router.get("/analytics")
async def get_admin_analytics():
    try:
        # Total unique users
        user_ids = vector_collection.distinct("user_id")
        
        total_users = len(user_ids)

        # Total documents uploaded
        total_documents = len(vector_collection.distinct("file_path"))

        # Total questions asked
        total_questions = chat_history_collection.count_documents({})

        # Top users by activity
        top_users_pipeline = [
            {"$group": {
                "_id": "$user_id",
                "questions": {"$sum": 1}
            }},
            {"$sort": {"questions": -1}},
            {"$limit": 5}
        ]
        top_users = list(chat_history_collection.aggregate(top_users_pipeline))

        # Add document count per user
        for user in top_users:
            doc_count = vector_collection.count_documents({"user_id": user["_id"]})
            user["documents"] = doc_count
            user["user_id"] = user.pop("_id")

        # Top documents by frequency in chat history
        top_docs_pipeline = [
            {"$unwind": "$sources"},
            {"$group": {"_id": "$sources", "usage_count": {"$sum": 1}}},
            {"$sort": {"usage_count": -1}},
            {"$limit": 5}
        ]
        top_documents = list(chat_history_collection.aggregate(top_docs_pipeline))
        top_documents = [{"file_path": doc["_id"], "usage_count": doc["usage_count"]} for doc in top_documents]

        return {
            "total_users": total_users,
            "total_documents": total_documents,
            "total_questions": total_questions,
            "top_users": top_users,
            "top_documents": top_documents
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/feedback")
async def get_all_feedback():
    try:
        feedback = list(feedback_collection.find({}, {"_id": 0}))
        return feedback
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

@router.post("/cleanup")
def manual_cleanup():
    try:
        deleted_count = run_cleanup()
        return {"status": "success", "deleted_records": deleted_count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))