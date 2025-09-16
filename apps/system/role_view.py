from aioredis import Redis
from fastapi import Depends, Query
from sqlalchemy import func, or_, select, exists, not_, text
from sqlalchemy.orm import Session

from common import error_code, deps
from common.error_code import ErrorBase
from common.resp import respSuccessJson, respErrorJson
from models.role import Role, RoleMenu, RoleDept
from models.user import User, UserRole
from apps.system.curd.curd_role import curd_role
from apps.system.schemas import role_schemas
from apps.system.views import router


@router.get("/role", summary="查询角色列表")
async def getRoleList(*,
                      db: Session = Depends(deps.get_db),
                      token_data: str = Depends(deps.check_jwt_token),
                      role_name: str = Query(None),
                      role_key: str = Query(None),
                      status: str = Query(None),
                      pageNum: str = Query(1),
                      pageSize: str = Query(10),
                      ):
    # try:
    filter = []
    if role_name is not None:
        filter.append(Role.role_name.like('%{}%'.format(role_name)))
    if role_key is not None:
        filter.append(Role.role_key.like('%{}%'.format(role_key)))
    if status is not None:
        filter.append(Role.status == status)
    queries = [Role]
    roleList, total, _, _ = curd_role.get_multi(db, pageNum=int(pageNum), pageSize=int(pageSize), filters=filter,
                                                queries=queries)
    data = {
        'roleList': roleList,
        'total': total,
    }
    return respSuccessJson(data=data)
    # except Exception as e:
    #     return respErrorJson(error=error_code.ERROR_COMM)


@router.post("/role", summary="添加角色")
async def addRole(*,
                  db: Session = Depends(deps.get_db),
                  token_data: str = Depends(deps.check_jwt_token),
                  obj: role_schemas.AddRole
                  ):
    if obj.role_key is None or obj.role_name is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入完整信息"))
    # 验证名称唯一
    isRolename = db.query(Role).filter(or_(Role.role_name == obj.role_name, Role.role_key == obj.role_key)).first()
    # isRolekey = db.query(Role).filter(Role.role_key == obj.role_key).first()
    if isRolename is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该角色已存在"))
    obj_in = {
        "remark": obj.remark,
        "role_key": obj.role_key,
        "role_name": obj.role_name,
        "role_sort": obj.role_sort,
        "status": obj.status,
    }
    role_add = curd_role.create(db, obj_in=obj_in)

    if obj.menuIds is not None:
        for m in obj.menuIds:
            role_add = RoleMenu(role_id=int(role_add.role_id), menu_id=int(m))
            db.add(role_add)
    db.commit()
    return respSuccessJson()


@router.put("/role", summary="修改角色")
async def updateRole(*,
                     db: Session = Depends(deps.get_db),
                     token_data: str = Depends(deps.check_jwt_token),
                     redis: Redis = Depends(deps.get_redis),
                     obj: role_schemas.UpdateRole
                     ):
    if obj.role_key is None or obj.role_name is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择用户"))
    # 验证名称唯一
    isRolename = db.query(Role).filter(or_(Role.role_name == obj.role_name, Role.role_key == obj.role_key),
                                       Role.role_id != obj.role_id).first()
    if isRolename is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该角色已存在"))
    obj_in = {
        "remark": obj.remark,
        "role_key": obj.role_key,
        "role_name": obj.role_name,
        "role_sort": obj.role_sort,
        "status": obj.status,
        "role_id": obj.role_id,
    }
    curd_role.update(db, _id=obj.role_id, obj_in=obj_in)
    if obj.menuIds is not None:
        db.query(RoleMenu).filter(RoleMenu.role_id == int(obj.role_id)).delete()
        for m in obj.menuIds:
            role_add = RoleMenu(role_id=int(obj.role_id), menu_id=int(m))
            db.add(role_add)
    # 删除拥有该角色的缓存信息
    curd_role.clearRoles(db, redis, obj.role_id)
    db.commit()
    return respSuccessJson()


@router.patch("/role", summary="修改角色状态")
async def patchRole(*,
                    db: Session = Depends(deps.get_db),
                    token_data: str = Depends(deps.check_jwt_token),
                    obj: role_schemas.PatchRole
                    ):
    if obj.role_id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择角色"))
    curd_role.update(db, _id=obj.role_id, obj_in=obj)
    return respSuccessJson()


@router.delete("/role", summary="删除角色")
async def deleteRole(*,
                     db: Session = Depends(deps.get_db),
                     token_data: str = Depends(deps.check_jwt_token),
                     redis: Redis = Depends(deps.get_redis),
                     obj: role_schemas.DeleteRole
                     ):
    if obj.roleIds is None:
        return respErrorJson(error=ErrorBase(code=500, msg="删除的数据不存在"))
    else:
        for r in obj.roleIds:
            isRoles = db.query(UserRole).join(User, User.user_id == UserRole.user_id).filter(
                UserRole.role_id == r).first()
            if isRoles is None:
                db.query(Role).filter(Role.role_key != 'admin', Role.role_id == r).delete()
                curd_role.clearRoles(db, redis, r)
        db.commit()
    # curd_role.removes(db, _ids=obj.roleIds)
    return respSuccessJson(msg="删除成功，已绑定用户的角色无法删除")


@router.get("/role/roleDeptTreeselect", summary="查询角色单位权限")
async def getRoleDept(*,
                      db: Session = Depends(deps.get_db),
                      token_data: str = Depends(deps.check_jwt_token),
                      role_id: str = Query(None)
                      ):
    if role_id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择角色"))
    data = curd_role.get_role_dept(db, role_id=role_id)
    return respSuccessJson(data=data)


@router.post("/role/roleDeptTreeselect", summary="分配角色单位权限")
async def setRoleDept(*,
                      db: Session = Depends(deps.get_db),
                      token_data: str = Depends(deps.check_jwt_token),
                      obj: role_schemas.DeptRole
                      ):
    if obj.role_id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择用户"))
    if obj.deptIds is not None:
        db.query(RoleDept).filter(RoleDept.role_id == int(obj.role_id)).delete()
        for m in obj.deptIds:
            role_add = RoleDept(role_id=int(obj.role_id), dept_id=int(m))
            db.add(role_add)
    db.commit()
    return respSuccessJson()


@router.get("/role/authUser/allocatedList", summary="授权用户列表")
async def getRoleUserList(*,
                          db: Session = Depends(deps.get_db),
                          token_data: str = Depends(deps.check_jwt_token),
                          role_id: str = Query(None),
                          user_name: str = Query(None),
                          phonenumber: str = Query(None),
                          pageNum: str = Query(1),
                          pageSize: str = Query(10),
                          ):
    # try:
    filter = []
    filter.append(User.status == '0')
    if role_id is not None:
        filter.append(UserRole.role_id == role_id)
    if user_name is not None:
        filter.append(User.username.like('%{}%'.format(user_name)))
    if phonenumber is not None:
        filter.append(User.phonenumber.like('%{}%'.format(phonenumber)))

    queries = [User]
    roleList, total, _, _ = curd_role.get_multi1(db, pageNum=int(pageNum), pageSize=int(pageSize), filters=filter,
                                                queries=queries)
    data = {
        'roleList': roleList,
        'total': total
    }
    return respSuccessJson(data=data)
    # except Exception as e:
    #     return respErrorJson(error=error_code.ERROR_COMM)


@router.get("/role/authUser/unallocatedList", summary="未授权用户列表")
async def getRoleUserList(*,
                          db: Session = Depends(deps.get_db),
                          token_data: str = Depends(deps.check_jwt_token),
                          role_id: str = Query(None),
                          username: str = Query(None),
                          phonenumber: str = Query(None),
                          ):
    # try:
    filter = []
    where = ""
    filter.append(User.status == '0')
    filter.append(User.user_id != 1)
    filter.append(UserRole.role_id == role_id)
    if username is not None:
        filter.append(User.username.like('%{}%'.format(username)))
        where = "AND db_user.username Like '%" + username + "%'"
    if phonenumber is not None:
        filter.append(User.phonenumber.like('%{}%'.format(phonenumber)))
        where = "AND db_user.phonenumber Like '%" + phonenumber + "%'"
    list = []

    sql = "SELECT db_user.* FROM db_user WHERE(NOT EXISTS " \
          "( SELECT * FROM db_user_role WHERE db_user_role.user_id = db_user.user_id AND db_user_role.role_id ='%s')) " \
          "AND db_user.status = '0' AND db_user.user_id != 1 %s" % (role_id, where)

    roleList = db.execute(text(sql)).fetchall()
    if roleList:
        for r in roleList:
            arr = {}
            arr["user_id"] = r.user_id
            arr["username"] = r.username
            arr["nickname"] = r.nickname
            arr["phonenumber"] = r.phonenumber
            arr["email"] = r.email
            arr["status"] = r.status
            list.append(arr)
    data = {
        'userList': list,
        'total': 0
    }
    return respSuccessJson(data=data)
    # except Exception as e:
    #     return respErrorJson(error=error_code.ERROR_COMM)


@router.put("/role/authUser/unallocatedList", summary="授权角色")
async def setRoleUser(*,
                      db: Session = Depends(deps.get_db),
                      token_data: str = Depends(deps.check_jwt_token),
                      obj: role_schemas.AddRoleUser
                      ):
    if obj.role_id is None or obj.userIds is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择用户"))
    if obj.userIds is not None:
        for u in obj.userIds:
            role_add = UserRole(role_id=int(obj.role_id), user_id=int(u))
            db.add(role_add)
        db.commit()
    return respSuccessJson()


@router.post("/role/authUser/unallocatedList", summary="取消授权单角色")
async def setUnRoleUser(*,
                        db: Session = Depends(deps.get_db),
                        token_data: str = Depends(deps.check_jwt_token),
                        redis: Redis = Depends(deps.get_redis),
                        obj: role_schemas.PutRoleUser
                        ):
    if obj.role_id is None or obj.user_id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择用户"))
    db.query(UserRole).filter(UserRole.role_id == obj.role_id, UserRole.user_id == obj.user_id).delete()
    db.commit()
    uname = curd_role.getUsername(db,obj.user_id)
    curd_role.clearRolesUser( redis, uname)
    return respSuccessJson(msg="取消授权成功")


@router.patch("/role/authUser/unallocatedList", summary="取消授权批量角色")
async def setUnRoleUser(*,
                        db: Session = Depends(deps.get_db),
                        token_data: str = Depends(deps.check_jwt_token),
                        redis: Redis = Depends(deps.get_redis),
                        obj: role_schemas.PutRoleUserAll
                        ):
    if obj.role_id is None or obj.userIds is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择用户"))
    db.query(UserRole).filter(UserRole.user_id.in_(tuple(obj.userIds.split(','))),
                              UserRole.role_id == obj.role_id).delete()
    for u in obj.userIds.split(','):
        uname = curd_role.getUsername(db,u)
        curd_role.clearRolesUser(redis, uname)
    db.commit()
    return respSuccessJson(msg="取消授权成功")
