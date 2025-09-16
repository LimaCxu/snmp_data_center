import atexit

from fastapi import Request,FastAPI
from motor.motor_asyncio import AsyncIOMotorDatabase, AsyncIOMotorClient
from config.conf import settings



def registerMongo(app: FastAPI) -> None:
    """
    把mongo挂载到app对象上面, 异步mongo
    :param app:
    :return:
    """

    @app.on_event('startup')
    async def startup_event():
        """
        获取链接
        :return:
        """
        client: AsyncIOMotorClient = AsyncIOMotorClient(settings.MONGO_DB_URL, maxPoolSize=10, minPoolSize=10)
        app.state.mongo_client = client
        app.state.mongo = client[settings.MONGO_DB_NAME]


    @app.on_event('shutdown')
    async def shutdown_event():
        """
        关闭
        :return:
        """
        app.state.mongo_client.close()
def mongo_getter(request: Request) -> AsyncIOMotorDatabase:
    """
    获取 mongo 数据库对象

    全局挂载，使用一个数据库对象
    """
    return request.app.state.mongo
