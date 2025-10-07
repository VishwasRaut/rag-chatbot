import os
from fastapi import UploadFile
from datetime import datetime

UPLOAD_DIR = "uploaded_pdfs"

# Ensure the folder exists
os.makedirs(UPLOAD_DIR, exist_ok=True)

def save_file_to_disk(file: UploadFile) -> str:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = os.path.join(UPLOAD_DIR, f"{timestamp}_{file.filename}")
    
    with open(file_path, "wb") as f:
        f.write(file.file.read())
    
    return file_path
