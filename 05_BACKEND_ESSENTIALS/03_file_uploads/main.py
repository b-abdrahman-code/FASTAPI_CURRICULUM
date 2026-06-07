import os
import uuid
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path

app = FastAPI()
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/gif", "application/pdf"}
MAX_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    # Validate type
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, f"File type not allowed: {file.content_type}")

    # Read + validate size
    content = await file.read()
    if len(content) > MAX_SIZE_BYTES:
        raise HTTPException(400, "File too large (max 5MB)")

    # Save with a unique name to prevent collisions
    ext = Path(file.filename).suffix
    unique_name = f"{uuid.uuid4()}{ext}"
    file_path = UPLOAD_DIR / unique_name

    with open(file_path, "wb") as f:
        f.write(content)

    return {
        "original_name": file.filename,
        "saved_as": unique_name,
        "size_bytes": len(content),
        "content_type": file.content_type,
        "download_url": f"/files/{unique_name}",
    }

@app.get("/files/{filename}")
def download_file(filename: str):
    path = UPLOAD_DIR / filename
    if not path.exists():
        raise HTTPException(404, "File not found")
    # Security: make sure they're not escaping the upload dir
    if not str(path.resolve()).startswith(str(UPLOAD_DIR.resolve())):
        raise HTTPException(403, "Access denied")
    return FileResponse(path)

@app.post("/upload/multiple")
async def upload_multiple(files: list[UploadFile] = File(...)):
    results = []
    for file in files:
        content = await file.read()
        results.append({"name": file.filename, "size": len(content), "type": file.content_type})
    return {"uploaded": len(results), "files": results}
