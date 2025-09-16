from typing import Optional, Union, List, Any
from pydantic import BaseModel


class AddKey(BaseModel):
    name: Union[str, None]
    agreement: Union[str, None, int]
    community: Union[str, None, int]
    user: Union[str, None]
    authkey: Union[str, None]
    authpwd: Union[str, None]
    privkey: Union[str, None]
    privpwd: Union[str, None]
    describe: Union[str, None]
    port: Union[str, None, int] = 161
    timeout: Union[str, None, int] = 3
    retry: Union[str, None, int] = 0


class UpdateKey(BaseModel):
    id: Union[str, None, int]
    name: Union[str, None]
    agreement: Union[str, None, int]
    community: Union[str, None, int]
    user: Union[str, None]
    authkey: Union[str, None]
    authpwd: Union[str, None]
    privkey: Union[str, None]
    privpwd: Union[str, None]
    describe: Union[str, None]
    port: Union[str, None, int] = 161
    timeout: Union[str, None, int] = 3
    retry: Union[str, None, int] = 0


class DeleteKey(BaseModel):
    keyIds: Union[str, None, int, Any]
