from typing import Optional, Union, List, Any
from pydantic import BaseModel


class AddUserP(BaseModel):
    username: Union[str, None] = None
    dept_id: Union[str, None] = None
    phonenumber: Union[str, None] = None
    nickname: Union[str, None] = None
    email: Union[str, None] = None
    status: Union[str, None, int] = 0
    password: Union[str, None] = None
    sex: Union[str, None, int] = 0
    postIds: Union[Any,None,List] = None
    roleIds: Union[Any,None,List] = None


class UpdateUserP(BaseModel):
    user_id: Union[str, None, int]
    dept_id: Union[str, None] = None
    phonenumber: Union[str, None] = None
    nickname: Union[str, None] = None
    email: Union[str, None] = None
    status: Union[str, None, int] = 0
    sex: Union[str, None, int] = 0
    postIds: Any = None
    roleIds: Any = None


class DeleteUserP(BaseModel):
    userIds: Union[str, None, int]

class PatchUserP(BaseModel):
    user_id: Union[str, None, int]
    status: Union[str, None, int] = 0

class PwdUser(BaseModel):
    user_id: Union[str, None, int]
    password: Union[str, None, int]

class RoleUserP(BaseModel):
    user_id: Union[str, None, int]
    roleIds: Any = None