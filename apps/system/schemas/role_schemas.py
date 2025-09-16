from typing import Optional, Union, List, Any
from pydantic import BaseModel


class AddRole(BaseModel):
    role_key: Union[str, None] = None
    role_name: Union[str, None] = None
    remark: Union[str, None] = None
    role_sort: Union[str, None, int] = 0
    status: Union[str, None, int] = 0
    menuIds: Union[Any, None, List] = None


class UpdateRole(BaseModel):
    role_id: Union[str, None, int]
    role_key: Union[str, None] = None
    role_name: Union[str, None] = None
    remark: Union[str, None] = None
    role_sort: Union[str, None, int] = 0
    status: Union[str, None, int] = 0
    menuIds: Union[Any, None, List] = None


class DeleteRole(BaseModel):
    roleIds: Union[Any, str, None, int]


class PatchRole(BaseModel):
    role_id: Union[str, None, int]
    status: Union[str, None, int] = 0


class DeptRole(BaseModel):
    role_id: Union[str, None, int]
    deptIds: Union[Any, None, List] = None


class AddRoleUser(BaseModel):
    role_id: Union[str, None, int]
    userIds: Union[Any, None, List] = None


class PutRoleUser(BaseModel):
    user_id: Union[str, None, int]
    role_id: Union[str, None, int]


class PutRoleUserAll(BaseModel):
    role_id: Union[str, None, int]
    userIds: Union[Any, None, List] = None
