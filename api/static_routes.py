from fastapi import APIRouter
from starlette.requests import Request
from starlette.responses import HTMLResponse
from starlette.templating import Jinja2Templates

from settings import settings

router = APIRouter()

templates = Jinja2Templates(directory="templates")


@router.get("/", response_class=HTMLResponse)
async def get_index(request: Request):
    api_url = f"{settings.CONFIG.HOST}:{settings.CONFIG.PORT}"
    return templates.TemplateResponse(
        name="index.html",
        context={
            "api_url": api_url,
        },
        request=request,
    )
