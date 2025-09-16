from fastapi.routing import APIRouter

from apps.user import user_api
from apps.system import system_api
from apps.cmdb import cmdb_api
from apps.screen import screen_api


api_router = APIRouter()

api_router.include_router(user_api, prefix="/account")
api_router.include_router(system_api, prefix="/system")
api_router.include_router(cmdb_api, prefix="/cmdb")
api_router.include_router(screen_api, prefix="/v1")



__all__ = ['api_router']