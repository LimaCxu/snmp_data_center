from typing import Optional, Union, List, Any
from pydantic import BaseModel


class AddDevice(BaseModel):
    name: Union[str, None]
    brand: Union[str, None, int]
    model: Union[str, None]
    ip: Union[str, None]
    status: Union[str, None] = 0
    type: Union[str, None, int]
    remark: Union[str, None]
    key_id: Union[str, None, int] = 0
    usability: Union[str, None, int] = 0


class UpdateDevice(BaseModel):
    id: Union[str, None, int]
    name: Union[str, None]
    brand: Union[str, None, int]
    model: Union[str, None]
    ip: Union[str, None]
    status: Union[str, None] = 0
    type: Union[str, None, int]
    remark: Union[str, None]
    key_id: Union[str, None, int] = 0
    usability: Union[str, None, int] = 0


class DeleteDevice(BaseModel):
    deviceIds: Union[str, None, int]


class ScanDevice(BaseModel):
    range: Union[str, None, int]


class SaveDevice(BaseModel):
    ips: Union[str, None, Any]
    name: Union[str, None, int]
    type: Union[str, None, int]
