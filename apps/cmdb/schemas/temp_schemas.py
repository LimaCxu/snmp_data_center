from typing import Optional, Union, List
from pydantic import BaseModel


class AddTemp(BaseModel):
    name: Union[str, None]
    # mib_ids: Union[str, None, int]
    describe: Union[str, None, int]
    method: Union[str, None, int]
    type: Union[str, None, int]
    timeout: Union[str, None, int] = 3
    retries: Union[str, None, int] = 0

    is_save: Union[str, None, int] = "0"
    interval: Union[str, None, int] = 5
    unit: Union[str, None, int] = None
    oid: Union[str, None] = None
    job_id: Union[str, None] = None
    table_name: Union[str, None] = None
    res_ex: Union[str, None] = None


class UpdateTemp(BaseModel):
    id: Union[str, None, int]
    name: Union[str, None]
    # mib_ids: Union[str, None, int]
    describe: Union[str, None, int]
    method: Union[str, None, int]
    type: Union[str, None, int]
    timeout: Union[str, None, int] = 3
    retries: Union[str, None, int] = 0
    is_save: Union[str, None, int] = "0"
    interval: Union[str, None, int] = 5
    unit: Union[str, None, int] = None
    oid: Union[str, None] = None
    job_id: Union[str, None] = None
    table_name: Union[str, None] = None
    res_ex: Union[str, None] = None

class DeleteTemp(BaseModel):
    id: Union[str, None, int]
    job_id: Union[str, None] = None

class DebugTemp(BaseModel):
    id: Union[str, None, int]
    oid: Union[str, None]
    method: Union[str, None] = "GET"
    res_ex: Union[str, None] = None
    timeout: Union[str, None, int] = 3
    retries: Union[str, None, int] = 0