from fastapi import APIRouter, HTTPException
from models.schemas import FeedbackRequest
from db.mongo import feedback_collection
from datetime import datetime

router = APIRouter()

@router.post("/feedback")
async def submit_feedback(feedback: FeedbackRequest):
    try:
        feedback_doc = feedback.dict()
        feedback_doc["timestamp"] = datetime.utcnow()
        feedback_collection.insert_one(feedback_doc)
        return {"status": "success", "message": "Feedback submitted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
