from aioredis import Redis

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from common import error_code, deps
from common.error_code import ErrorBase

from common.resp import respSuccessJson, respErrorJson
from config import constants
from models.menu import Menu
from models.role import RoleMenu
from models.user import User
from apps.system.schemas import menu_schemas
from apps.system.curd.curd_menu import curd_menu
from apps.system.views import router


@router.get("/menu", summary="获取菜单列表")
async def getMenuList(*,
                      db: Session = Depends(deps.get_db),
                      token_data: str = Depends(deps.check_jwt_token),
                      menu_name: str = Query(None),
                      status: str = Query(None),
                      ):
    try:
        filter = []
        if status is not None:
            filter.append(Menu.status == status)
        if menu_name is not None:
            filter.append(Menu.menu_name.like('%{}%'.format(menu_name)))
        queries = [Menu]
        menuList = curd_menu.query(db, filters=filter, queries=queries)

        data = {
            'menuList': menuList,
        }
        return respSuccessJson(data=data)
    except Exception as e:
        return respErrorJson(error=error_code.ERROR_COMM)


@router.post("/menu", summary="添加菜单")
async def addMenu(*,
                  db: Session = Depends(deps.get_db),
                  redis: Redis = Depends(deps.get_redis),
                  u: User = Depends(deps.get_current_user),
                  token_data: str = Depends(deps.check_jwt_token),
                  menu_info: menu_schemas.AddMenu
                  ):
    username = u["username"]
    if menu_info.menu_name is None or menu_info.menu_type is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入完整信息"))
    if menu_info.parent_id is None or menu_info.parent_id == "":
        menu_info.parent_id = 0

    # 验证名称唯一
    isMenuname = db.query(Menu).filter(Menu.menu_name == menu_info.menu_name,
                                       Menu.parent_id == menu_info.parent_id).first()
    if isMenuname is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该菜单已存在"))
    curd_menu.create(db, obj_in=menu_info)
    await redis.delete(constants.REDIS_KEY_USER_ROUTER_CACHE + username)
    await redis.delete(constants.REDIS_KEY_USER_PERMISSIONS_CACHE + username)
    return respSuccessJson()


@router.put("/menu", summary="修改菜单")
async def updateMenu(*,
                     db: Session = Depends(deps.get_db),
                     redis: Redis = Depends(deps.get_redis),
                     u: User = Depends(deps.get_current_user),
                     token_data: str = Depends(deps.check_jwt_token),
                     menu_info: menu_schemas.UpdateMenu
                     ):
    username = u["username"]
    if menu_info.menu_name is None or menu_info.menu_type is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入完整信息"))
    if menu_info.parent_id is None or menu_info.parent_id == "":
        menu_info.parent_id = 0
    # 验证名称唯一
    isMenuname = db.query(Menu).filter(Menu.menu_name == menu_info.menu_name, Menu.menu_id != menu_info.menu_id,
                                   Menu.parent_id == menu_info.parent_id).first()
    if isMenuname is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该菜单已存在"))

    curd_menu.update(db, _id=menu_info.menu_id,obj_in=menu_info)
    await redis.delete(constants.REDIS_KEY_USER_ROUTER_CACHE + username)
    await redis.delete(constants.REDIS_KEY_USER_PERMISSIONS_CACHE + username)
    return respSuccessJson()


@router.delete("/menu", summary="删除菜单")
async def deleteMenu(*,
                     db: Session = Depends(deps.get_db),
                     redis: Redis = Depends(deps.get_redis),
                     u: User = Depends(deps.get_current_user),
                     token_data: str = Depends(deps.check_jwt_token),
                     menu_info: menu_schemas.DeleteMenu
                     ):
    username = u["username"]
    if menu_info.menu_id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="删除的菜单不存在"))
    curd_menu.remove(db, _id=menu_info.menu_id)
    # 删除关联的角色权限
    db.query(RoleMenu).filter(RoleMenu.menu_id == int(menu_info.menu_id)).delete()
    db.commit()
    await redis.delete(constants.REDIS_KEY_USER_ROUTER_CACHE + username)
    await redis.delete(constants.REDIS_KEY_USER_PERMISSIONS_CACHE + username)
    return respSuccessJson()


@router.get("/menu/roleMenuTreeselect", summary="角色菜单树形结构")
async def roleMenuTree(*,
                       db: Session = Depends(deps.get_db),
                       token_data: str = Depends(deps.check_jwt_token),
                       role_id: str = Query(None)
                       ):
    if role_id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="查询数据不存在"))
    data = curd_menu.getTreeByRole(db, _id=role_id)
    return respSuccessJson(data=data)


@router.get("/menu/treeselect", summary="菜单树形结构")
async def getMenuTree(*,
                       db: Session = Depends(deps.get_db),
                       token_data: str = Depends(deps.check_jwt_token),
                       ):
    data = curd_menu.getTree(db)
    return respSuccessJson(data=data)
