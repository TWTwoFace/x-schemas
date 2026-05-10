import shutil
import uuid
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, Form
from starlette.responses import FileResponse

from core.images import create_schema

import struct

app = FastAPI()
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@app.post("/create_schema")
async def upload_png_file(colors: int = Form(ge=1, le=16), file: UploadFile = File(...)):
    if not file.content_type == "image/png":
        return {"error": "Только PNG файлы разрешены"}

    file_location = UPLOAD_DIR / uuid.uuid4().hex
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    output_path = create_schema(f"{file_location}", colors)

    return FileResponse(
        path=output_path,
        media_type="image/png",
        filename=f"{file.filename}_schema.png"
    )
