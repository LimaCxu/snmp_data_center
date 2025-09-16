from typing import Optional, Union, List
from pydantic import BaseModel


class AddMib(BaseModel):
    name: Union[str, None]
    parent_id: Union[str, None, int] = 0
    oid: Union[str, None]
    describe: Union[str, None]
    method: Union[str, None]
    type: Union[str, None, int] = 0
    expression: Union[str, None]
    unit: Union[str, None]
    is_truncate: Union[str, None, int] = 0
    interval: Union[str, None, int] = 0



class UpdateMib(BaseModel):
    id: Union[str, None, int]
    name: Union[str, None]
    parent_id: Union[str, None, int] = 0
    oid: Union[str, None]
    describe: Union[str, None]
    method: Union[str, None]
    type: Union[str, None, int] = 0
    expression: Union[str, None]
    unit: Union[str, None]
    is_truncate: Union[str, None, int] = 0
    interval: Union[str, None, int] = 0


class DeleteMib(BaseModel):
    id: Union[str, None, int]
