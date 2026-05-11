import shutil
import uuid
from io import BufferedWriter
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, Form
from starlette.responses import FileResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.staticfiles import StaticFiles

from core.images import create_schema

import struct

app = FastAPI()
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def get_index():
    return FileResponse("static/index.html")

@app.post("/create_schema")
async def create_schema_from_png(colors: int = Form(ge=1, le=16), file: UploadFile = File(...)):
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
