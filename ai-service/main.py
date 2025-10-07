from fastapi import FastAPI
from routers import upload, chat
from auth.auth_router import router as auth_router
from routers import upload, chat, documents, history    # 👈 import
from fastapi.middleware.cors import CORSMiddleware
from routers import feedback  # 👈 Add this line
from routers import admin
from apscheduler.schedulers.background import BackgroundScheduler
from services.cleanup import run_cleanup
from dotenv import load_dotenv
import os


load_dotenv()
# print("Loaded key:", os.getenv("GEMINI_API_KEY"))
app = FastAPI(
    title="AI RAG Backend",
    description="Handles PDF processing, embeddings, and chat with context",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth_router, prefix="/auth", tags=["Auth"])
app.include_router(upload.router, prefix="/upload", tags=["File Upload"])
app.include_router(chat.router, prefix="/chat", tags=["Chat with RAG"])
app.include_router(documents.router, prefix="/documents", tags=["Documents"])
# app.include_router(admin.router, prefix="/admin", tags=["Admin Analytics"])
app.include_router(feedback.router, prefix="/feedback", tags=["Feedback"])
app.include_router(admin.router)
app.include_router(history.router, prefix="/history")

from fastapi.security import HTTPBearer

bearer_scheme = HTTPBearer()
@app.get("/")
def health_check():
    return {"status": "ok", "message": "RAG backend is running"}


# 🔁 Schedule cleanup job to run daily
scheduler = BackgroundScheduler()
scheduler.add_job(run_cleanup, "interval", days=1)
# scheduler.add_job(run_cleanup, "interval", hours=12)
scheduler.start()
