import os
import shutil
from datetime import datetime, timedelta
from db.mongo import vector_collection, chat_history_collection
from dotenv import load_dotenv

load_dotenv()

UPLOAD_DIR = "uploads"
FILE_RETENTION_DAYS = int(os.getenv("FILE_RETENTION_DAYS", 30))
CHAT_RETENTION_DAYS = int(os.getenv("CHAT_RETENTION_DAYS", 60))


def delete_old_files():
    """Delete files older than X days from /uploads folder."""
    cutoff = datetime.utcnow() - timedelta(days=FILE_RETENTION_DAYS)
    deleted_files = []

    if not os.path.exists(UPLOAD_DIR):
        return deleted_files

    for filename in os.listdir(UPLOAD_DIR):
        file_path = os.path.join(UPLOAD_DIR, filename)
        if os.path.isfile(file_path):
            file_ctime = datetime.utcfromtimestamp(os.path.getctime(file_path))
            if file_ctime < cutoff:
                os.remove(file_path)
                deleted_files.append(filename)
    return deleted_files


def delete_old_vectors():
    """Delete vector chunks older than X days (based on Mongo _id timestamp)."""
    cutoff = datetime.utcnow() - timedelta(days=FILE_RETENTION_DAYS)
    result = vector_collection.delete_many({
        "timestamp": {"$lt": cutoff}
    })
    return result.deleted_count


def delete_old_chat_history():
    """Delete chat records older than X days."""
    cutoff = datetime.utcnow() - timedelta(days=CHAT_RETENTION_DAYS)
    result = chat_history_collection.delete_many({
        "timestamp": {"$lt": cutoff}
    })
    return result.deleted_count


def run_cleanup():
    files = delete_old_files()
    vecs = delete_old_vectors()
    chats = delete_old_chat_history()

    print(f"[Cleanup] Deleted {len(files)} files, {vecs} vectors, {chats} chat records.")
