import uvicorn

from api import main_router
from core.application import create_app
from settings import settings

app = create_app()
app.include_router(main_router)

if __name__ == "__main__":
    uvicorn.run(app, host=settings.CONFIG.HOST, port=settings.CONFIG.PORT)
