from typing import Optional, Union, List, Any
from pydantic import BaseModel


class AddCabinet(BaseModel):
    name: Union[str, None]
    factory: Union[str, None]
    dept: Union[str, None]
    principal: Union[str, None]
    use_time: Union[str, None]
    create_time: Union[str, None]
    warranty_period: Union[str, None]
    r_id: Union[str, None, int]


class UpdateCabinet(BaseModel):
    id: Union[str, int]
    name: Union[str, None]
    factory: Union[str, None]
    dept: Union[str, None]
    principal: Union[str, None]
    use_time: Union[str, None]
    create_time: Union[str, None]
    warranty_period: Union[str, None]
    r_id: Union[str, None, int]


class DeleteCabinet(BaseModel):
    id: Union[str, None, int]


class AddRoom(BaseModel):
    name: Union[str, None]
    company: Union[str, None]
    use: Union[str, None]
    area: Union[str, None]
    phone: Union[str, None]
    address: Union[str, None]


class UpdateRoom(BaseModel):
    id: Union[str, None]
    name: Union[str, None]
    company: Union[str, None]
    use: Union[str, None]
    area: Union[str, None]
    phone: Union[str, None]
    address: Union[str, None]


class DeleteRoom(BaseModel):
    id: Union[str, None, int]


class BindingCabinet(BaseModel):
    c_id: Union[str, None]
    ids: Union[str, None, Any]
