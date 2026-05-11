import shutil
import uuid

from fastapi import APIRouter, Form, UploadFile, File
from starlette.responses import FileResponse

from core.images import create_schema
from settings.configs import UPLOAD_DIR

router = APIRouter()


@router.post("/create_schema")
async def create_schema_from_png(
    colors: int = Form(ge=1, le=16), file: UploadFile = File(...)
):
    if not file.content_type == "image/png":
        return {"error": "Только PNG файлы разрешены"}

    file_location = UPLOAD_DIR / uuid.uuid4().hex

    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    output_path = create_schema(f"{file_location}", colors)

    return FileResponse(
        path=output_path, media_type="image/png", filename=f"{file.filename}_schema.png"
    )
