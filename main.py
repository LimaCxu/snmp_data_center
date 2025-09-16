from fastapi import FastAPI,Request
from fastapi.staticfiles import StaticFiles

from apps import api_router
from starlette.middleware.cors import CORSMiddleware

from common.exceptions import customExceptions
from config.conf import settings
from db.cache import registerRedis
from db.mongoDB import registerMongo

def createApp():
    app = FastAPI(title=settings.PROJECT_NAME)
    app.include_router(api_router)
    app.add_middleware(CORSMiddleware, allow_origins=settings.BACKEND_CORS_ORIGINS,
                       allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
    registerRedis(app)
    registerMongo(app)
    customExceptions(app)

    return app


app = createApp()


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(
        app='main:app',
        host=str(settings.HOST),
        port=settings.PORT,
        reload=settings.RELOAD,
        log_config=str(settings.LOGGING_CONFIG_FILE)
    )
