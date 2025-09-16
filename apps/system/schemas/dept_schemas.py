from typing import Optional, Union, List
from pydantic import BaseModel


class AddDept(BaseModel):
    dept_name: Union[str, None] = ""
    parent_id: Union[str, None, int] = 0
    status: Union[str, None, int] = 0
    order_num: Union[str, None, int] = 0
    code: Union[str, None] = ""


class UpdateDept(BaseModel):
    dept_id: Union[str, None, int]
    dept_name: Union[str, None] = ""
    parent_id: Union[str, None, int] = 0
    status: Union[str, None, int] = 0
    order_num: Union[str, None, int] = 0
    code: Union[str, None] = ""


class DeleteDept(BaseModel):
    id: Union[str, None, int]
