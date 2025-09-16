import re

from fastapi import Depends, Query
from sqlalchemy.orm import Session

from common import error_code, deps
from common.error_code import ErrorBase
from common.resp import respSuccessJson, respErrorJson
from models.dept import Dept
from models.post import Post, UserPost
from models.user import User, UserRole
from utils.md5 import randomSalt, md5
from apps.system.curd.curd_user import curd_user
from apps.system.schemas import user_schemas
from apps.system.views import router


@router.get("/user", summary="查询用户列表")
async def getUserList(*,
                      db: Session = Depends(deps.get_db),
                      token_data: str = Depends(deps.check_jwt_token),
                      username: str = Query(None),
                      phonenumber: str = Query(None),
                      status: str = Query(None),
                      dept_id: str = Query(None),
                      pageNum: str = Query(1),
                      pageSize: str = Query(10),
                      ):
    try:
        filter = []
        if username is not None:
            filter.append(User.username.like('%{}%'.format(username)))
        if phonenumber is not None:
            filter.append(User.phonenumber.like('%{}%'.format(phonenumber)))
        if dept_id is not None:
            filter.append(User.dept_id == dept_id)
        if status is not None:
            filter.append(User.status == status)
        queries = [User]
        userList, total, _, _ = curd_user.get_multi(db, pageNum=int(pageNum), pageSize=int(pageSize), filters=filter,
                                                    queries=queries, to_dict=False)
        list = []
        if userList:
            for u in userList:
                dataDict = curd_user.model_to_dict(u)
                # 部门名称
                deptInfo = db.query(Dept).filter(Dept.dept_id == dataDict['dept_id']).first()
                dataDict["create_time"] = str(dataDict["create_time"])
                dataDict["update_time"] = str(dataDict["update_time"])
                dataDict["password"] = None
                dataDict["salt"] = None
                dataDict["dept_name"] = str(deptInfo.dept_name) if deptInfo else None
                list.append(dataDict)
        data = {
            'userList': list,
            'total': total,
        }
        return respSuccessJson(data=data)
    except Exception as e:
        return respErrorJson(error=error_code.ERROR_COMM)


@router.post("/user", summary="添加用户")
async def addUser(*,
                  db: Session = Depends(deps.get_db),
                  token_data: str = Depends(deps.check_jwt_token),
                  obj: user_schemas.AddUserP
                  ):
    if obj.username is None or obj.password is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入完整信息"))

    salt = randomSalt()
    # 验证用户名唯一
    isUsername = db.query(User).filter(User.username == obj.username).first()
    if isUsername is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该用户已存在"))
    pwd_pat = re.compile('^.{8,16}$')
    res = re.search(pwd_pat, obj.password)
    if not res:
        return respErrorJson(error=ErrorBase(code=500, msg="用户密码长度必须介于 8 和 16 之间"))
    obj_in = {
        "username": obj.username,
        "dept_id": obj.dept_id if obj.dept_id else None,
        "phonenumber": obj.phonenumber,
        "nickname": obj.nickname,
        "email": obj.email,
        "status": obj.status,
        "password": md5(obj.password + salt),
        "sex": obj.sex,
        "salt": salt,
    }
    user_add = curd_user.create(db, obj_in=obj_in)
    # 角色分配
    if obj.roleIds is not None:
        for r in obj.roleIds:
            role_add = UserRole(role_id=int(r), user_id=int(user_add.user_id))
            db.add(role_add)
    # 岗位分配
    if obj.postIds is not None:
        for p in obj.postIds:
            post_add = UserPost(post_id=int(p), user_id=int(user_add.user_id))
            db.add(post_add)
    db.commit()
    return respSuccessJson()


@router.put("/user", summary="修改用户")
async def updateUser(*,
                     db: Session = Depends(deps.get_db),
                     token_data: str = Depends(deps.check_jwt_token),
                     obj: user_schemas.UpdateUserP
                     ):
    if obj.user_id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择用户"))
    if obj.user_id == 1 or obj.user_id == "1":
        return respErrorJson(error=ErrorBase(code=500, msg="管理员不可修改"))
    obj_in = {
        "dept_id": obj.dept_id if obj.dept_id else None,
        "phonenumber": obj.phonenumber,
        "nickname": obj.nickname,
        "email": obj.email,
        "status": obj.status,
        "sex": obj.sex,
        "user_id": obj.user_id,
    }
    curd_user.update(db, _id=obj.user_id, obj_in=obj_in)
    # 角色分配
    if obj.roleIds is not None:
        db.query(UserRole).filter(UserRole.user_id == int(obj.user_id)).delete()
        for r in obj.roleIds:
            role_add = UserRole(role_id=int(r), user_id=int(obj.user_id))
            db.add(role_add)
    # 岗位分配
    if obj.postIds is not None:
        db.query(UserPost).filter(UserPost.user_id == int(obj.user_id)).delete()
        for p in obj.postIds:
            post_add = UserPost(post_id=int(p), user_id=int(obj.user_id))
            db.add(post_add)
    db.commit()
    return respSuccessJson()


@router.patch("/user", summary="修改用户状态")
async def patchUser(*,
                    db: Session = Depends(deps.get_db),
                    token_data: str = Depends(deps.check_jwt_token),
                    obj: user_schemas.PatchUserP
                    ):
    if obj.user_id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择用户"))
    if obj.user_id == 1 or obj.user_id == "1":
        return respErrorJson(error=ErrorBase(code=500, msg="管理员不可修改"))
    curd_user.update(db, _id=obj.user_id, obj_in=obj)
    return respSuccessJson()


@router.delete("/user", summary="删除用户")
async def deleteUser(*,
                     db: Session = Depends(deps.get_db),
                     token_data: str = Depends(deps.check_jwt_token),
                     obj: user_schemas.DeleteUserP
                     ):
    if obj.userIds is None:
        return respErrorJson(error=ErrorBase(code=500, msg="删除的数据不存在"))
    curd_user.removes(db, _ids=obj.userIds)
    return respSuccessJson()


@router.get("/user/select", summary="查看用户信息")
async def selectUser(*,
                     db: Session = Depends(deps.get_db),
                     token_data: str = Depends(deps.check_jwt_token),
                     user_id: str = Query(None)
                     ):
    data = curd_user.get_user_details(db, user_id=user_id)
    return respSuccessJson(data=data)


@router.put("/user/resetPwd", summary="重置用户密码")
async def rePwdUser(*,
                    db: Session = Depends(deps.get_db),
                    token_data: str = Depends(deps.check_jwt_token),
                    obj: user_schemas.PwdUser
                    ):
    if obj.user_id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择用户"))
    if obj.password is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入密码"))
    if obj.user_id == 1:
        return respErrorJson(error=ErrorBase(code=500, msg="系统管理员不可修改"))
    pwd_pat = re.compile('^(?![a-zA-Z]+$)(?!\d+$)(?![^\da-zA-Z\s]+$).{8,16}$')
    res = re.search(pwd_pat, obj.password)
    if not res:
        return respErrorJson(error=ErrorBase(code=500, msg="由字母、数字、特殊字符，任意2种组成，8-16位"))

    userInfo = db.query(User).get(obj.user_id)
    if userInfo and userInfo.username == obj.password:
        return respErrorJson(error=ErrorBase(code=500, msg="密码不可与用户名一致"))
    salt = randomSalt()
    obj_in = {
        "salt": salt,
        "password": md5(obj.password + salt)
    }
    curd_user.update(db, _id=obj.user_id, obj_in=obj_in)
    return respSuccessJson(msg="密码重置成功")


@router.get("/user/authRole", summary="查询用户角色信息")
async def getUserRole(*,
                      db: Session = Depends(deps.get_db),
                      token_data: str = Depends(deps.check_jwt_token),
                      user_id: str = Query(None)
                      ):
    if user_id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择用户"))
    curd_user.get_user_role(db, user_id=user_id)
    return respSuccessJson()


@router.put("/user/authRole", summary="分配用户角色权限")
async def rePwdUser(*,
                    db: Session = Depends(deps.get_db),
                    token_data: str = Depends(deps.check_jwt_token),
                    obj: user_schemas.RoleUserP
                    ):
    if obj.user_id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择用户"))
    if obj.user_id == 1 or obj.user_id == "1":
        return respErrorJson(error=ErrorBase(code=500, msg="管理员不可修改"))
    # 角色分配
    if obj.roleIds is not None:
        db.query(UserRole).filter(UserRole.user_id == int(obj.user_id)).delete()
        for r in obj.roleIds:
            role_add = UserRole(role_id=int(r), user_id=int(obj.user_id))
            db.add(role_add)
    db.commit()
    return respSuccessJson()
