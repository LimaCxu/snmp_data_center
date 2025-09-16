import json
from datetime import timedelta
from typing import Any, Optional
from aioredis import Redis

from fastapi import APIRouter, Depends, Header, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from common import error_code, deps, security

from common.resp import respSuccessJson, respErrorJson
from config import constants
from models.menu import Menu
from models.role import RoleMenu, Role
from models.user import User, UserRole
from apps.user.schemas import user_info_schemas
from apps.user.curd.curd_user import curd_user

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


@router.post("/login", summary="用户登录")
async def login(*,
                db: Session = Depends(deps.get_db),
                redis: Redis = Depends(deps.get_redis),
                user_info: user_info_schemas.LoginUserInfoSchema,
                client_ip: str = Depends(deps.get_ipaddress),
                ):
    user_agent = ""
    ip_addr = client_ip
    user = curd_user.authenticate(db, user=user_info.username, password=user_info.password)
    if not user:
        # 保存登录日志
        curd_user.saveLoginLog(db, username=user_info.username, ipaddr=ip_addr, browser=user_agent, status='1',
                               msg="用户名或密码错误")
        return respErrorJson(error=error_code.ERROR_USER_PASSWORD_ERROR)
    elif user.status == '1':
        curd_user.saveLoginLog(db, username=user_info.username, ipaddr=ip_addr, browser=user_agent, status='1',
                               msg="用户已停用")
        return respErrorJson(error=error_code.ERROR_USER_DOWN)

    access_token_expires = timedelta(minutes=constants.ACCESS_TOKEN_EXPIRE_MINUTES)
    # 登录token 只存放了user.id
    token = security.create_access_token(user.user_id,user_info.username, expires_delta=access_token_expires)
    await redis.setex(constants.REDIS_KEY_LOGIN_TOKEN_KEY_PREFIX + token,
                      timedelta(minutes=constants.ACCESS_TOKEN_EXPIRE_MINUTES),
                      user.user_id)
    # 保存登录日志
    curd_user.saveLoginLog(db, username=user.username, ipaddr=ip_addr, browser=user_agent, status='0', msg=None)
    return respSuccessJson(data={"token": token})


@router.post('/logout', summary="退出登录")
async def logout(*,
                 token_data: str = Depends(deps.check_jwt_token),
                 redis: Redis = Depends(deps.get_redis),
                 token: Optional[str] = Depends(oauth2_scheme)
                 ):
    await redis.delete(constants.REDIS_KEY_LOGIN_TOKEN_KEY_PREFIX + token)
    return respSuccessJson()


@router.get('/expire', summary="退出登录GET")
async def expire():
    return respSuccessJson()


@router.get("/getInfo", summary="用户基本信息")
async def getInfo(*,
                  db: Session = Depends(deps.get_db),
                  u: User = Depends(deps.get_current_user),
                  redis: Redis = Depends(deps.get_redis),
                  token_data: str = Depends(deps.check_jwt_token),
                  request: Request
                  ):
    # 按钮权限
    admin = u["is_superuser"]
    user_id = u["id"]
    username = u["username"]
    permissionsCache = await redis.get(constants.REDIS_KEY_USER_PERMISSIONS_CACHE + username)
    if permissionsCache:
        permissions = json.loads(permissionsCache)
    else:
        permissions = []
        if admin:
            permissions = ["*:*:*"]
        else:
            userRole = db.query(Menu).join(RoleMenu, RoleMenu.menu_id == Menu.menu_id).join(UserRole,
                                                                                            UserRole.role_id == RoleMenu.role_id).join(
                User, UserRole.user_id == User.user_id).filter(
                User.user_id == user_id, Menu.menu_type != 'M').all()
            for per in userRole:
                permissions.append(per.perms)
        await redis.set(constants.REDIS_KEY_USER_PERMISSIONS_CACHE + username, json.dumps(permissions))

    roleCache = await redis.get(constants.REDIS_KEY_USER_ROLE_CACHE + username)
    if roleCache:
        roles = json.loads(roleCache)
    else:
        # 角色权限
        roles = []
        roleList = db.query(Role).join(UserRole, UserRole.role_id == Role.role_id).join(User,
                                                                                        User.user_id == UserRole.user_id).filter(
            User.username == username, Role.status == '0').all()
        for r in roleList:
            roles.append(r.role_key)
        await redis.set(constants.REDIS_KEY_USER_ROLE_CACHE + username, json.dumps(roles))

    user = {
        "username": u["username"],
        "nickname": u["nickname"],
    }
    data = {
        "permissions": permissions,
        "roles": roles,
        "admin": admin,
        "user": user,
        "dept_id": u["dept_id"],
    }
    return respSuccessJson(data=data)


@router.get("/routersInfo", summary="用户路由信息")
async def getInfo(*,
                  db: Session = Depends(deps.get_db),
                  u: User = Depends(deps.get_current_user),
                  redis: Redis = Depends(deps.get_redis),
                  token_data: str = Depends(deps.check_jwt_token),
                  request: Request
                  ):
    admin = u["is_superuser"]
    user_id = u["id"]
    username = u["username"]
    info = await redis.get(constants.REDIS_KEY_USER_ROUTER_CACHE + username)
    if info:
        routers_list = json.loads(info)
    else:
        if admin:
            routers = db.query(Menu).filter(Menu.menu_type != 'F').order_by(Menu.order_num).all()
        else:
            routers = db.query(Menu).join(RoleMenu, RoleMenu.menu_id == Menu.menu_id).join(UserRole,
                                                                                           UserRole.role_id == RoleMenu.role_id).join(
                User, UserRole.user_id == User.user_id).filter(
                User.user_id == user_id, Menu.menu_type != 'F').order_by(Menu.order_num).all()
        routers_list = treeselect_menu(routers)
        await redis.get(constants.REDIS_KEY_USER_ROUTER_CACHE + username)
    data = {
        'routers': routers_list
    }
    return respSuccessJson(data=data)


def treeselect_menu(datas):
    lists = []
    tree = {}
    parent_id = ''
    for i in datas:
        item = i
        arr = {}
        arr["parent_id"] = item.parent_id
        if item.path:
            arr["name"] = item.path.split('/')[-1] and item.path.split('/')[-1].capitalize()
        else:
            arr["name"] = None
        if item.parent_id == 0:
            arr["path"] = '/' + item.path if item.path else item.path
            arr["redirect"] = item.path if item.is_frame == '0' else 'noRedirect'
            # arr["alwaysShow"] = True
        else:
            arr["path"] = arr["name"].lower()
        arr["hidden"] = True if item.visible == '1' else False
        arr["component"] = item.component if item.component else 'Layout'
        link = item.path if item.is_frame == '1' else None
        arr["meta"] = {'title': item.menu_name, 'icon': item.icon, 'noCache': True if item.is_cache == '1' else False,
                       'link': None}
        tree[item.menu_id] = arr
    root = None
    for i in datas:
        obj = i
        if obj.parent_id == 0:
            root = tree[obj.menu_id]
            lists.append(root)
        else:
            parent_id = obj.parent_id
            if 'children' not in tree[parent_id]:
                tree[parent_id]['children'] = []
            tree[parent_id]['children'].append(tree[obj.menu_id])
    return lists
