import asyncio
from typing import Optional, Union, Any, Generator, List, Tuple
from aioredis import Redis
from jose import jwt
from pydantic import ValidationError
from fastapi import Depends, Header, Request, HTTPException
from fastapi.security import OAuth2PasswordBearer

from db.influx_db import Influx
# from db.rabbit_mq import rabbitMQ_con
from utils.email import EmailSender
from config import constants
from apps.user.curd.curd_user import curd_user
from apps.user.schemas import token_schemas
from config.conf import settings
from db.session import SessionLocal, engine
from sqlalchemy.orm import Session

from common import exceptions

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


def get_influx():
    yield Influx

# def get_rabbit():
#     yield rabbitMQ_con

def get_db() -> Generator:
    """
    get SQLAlchemy session to curd
    :return: SQLAlchemy Session
    """
    db = None
    try:
        db = SessionLocal()
        yield db
    finally:
        if db:
            db.close()


def get_db_connect() -> Generator:
    """
    get SQLAlchemy connect
    :return: SQLAlchemy connect
    """
    conn = None
    try:
        conn = engine.connect()
        yield conn
    finally:
        if conn:
            conn.close()


def get_redis(request: Request) -> Optional[Redis]:
    redis = request.app.state.redis
    if redis:
        # if redis := request.app.state.redis:   # python3.8+
        return redis
    return None


# 接口超时置空
# def get_dependency_with_timeout(timeout):
#     async def dep(request: Request):
#         try:
#             return await request.app.dependency_overrides_handler.call_with_timeout(
#                 request.scope["endpoint"], timeout  # 设置10秒超时
#             )
#         except HTTPException:
#             return {} # return empty data
#     return dep
def get_dependency_with_timeout(timeout):
    async def dep(request: Request):
        try:
            await asyncio.wait_for(asyncio.sleep(0), timeout=timeout)  # 设置10秒超时
        except asyncio.TimeoutError:
            return {"error": "Timeout"}
        return
    return dep

async def do_something():
    await asyncio.sleep(15)  # 模拟耗时操作
    return {}  # 返回空字典


async def check_jwt_token(redis: Redis = Depends(get_redis), token: Optional[str] = Depends(oauth2_scheme)) -> Union[
    str, Any]:
    """
    只解析验证token
    :param redis:
    :param token:
    :return:
    """
    if not token:
        raise exceptions.UserTokenError()
    if redis:
        uid = await redis.get(constants.REDIS_KEY_LOGIN_TOKEN_KEY_PREFIX + token)
        if not uid:
            raise exceptions.UserTokenError()
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=settings.JWT_ALGORITHM)
        return token_schemas.TokenPayload(**payload)
    except (jwt.JWTError, jwt.ExpiredSignatureError, ValidationError) as e:
        raise exceptions.UserTokenError() from e


async def get_current_user(db: Session = Depends(get_db), token_data=Depends(check_jwt_token)):
    """
    根据header中token 获取当前用户
    :param db:
    :param token_data:
    :return:
    """
    user = curd_user.get(db, _id=token_data.sub)
    if not user:
        raise exceptions.UserTokenError()
    return user


def user_perm(perm_labels: Union[str, Tuple[str], List[str]] = None):
    """
    用户路由权限 (不要和 get_current_user() 共用，以免影响速度)
    :param perm_labels:     权限标识
    :return:
    """
    perm_labels = (perm_labels,) if isinstance(perm_labels, str) else tuple(perm_labels)

    async def check_perm(db: Session = Depends(get_db), redis: Redis = Depends(get_redis),
                         user=Depends(get_current_user)):
        """
        是否有某权限
        """
        if settings.AUTO_ADD_PERM_LABEL:
            for label in perm_labels:
                curd_perm_label.create(db, obj_in={'label': label})
        if user['is_superuser']:
            return user
        role_ids = set(await curd_perm_label.getLabelsRoleIds(db, labels=perm_labels, redis=redis))
        if not role_ids:
            raise exceptions.UserPermError()
        user_roles_ids = set([r.id for r in curd_user.getRoles(db, user['id'])])
        if len(role_ids & user_roles_ids) > 0:
            return user
        raise exceptions.UserPermError()

    return check_perm


async def get_ipaddress(request: Request, x_forwarded_for: Optional[str] = Header(None)) -> str:
    """
    获取用户IP
    :param x_forwarded_for:
    :param request:
    """
    return x_forwarded_for.split(",")[0].strip() if x_forwarded_for else request.client.host
