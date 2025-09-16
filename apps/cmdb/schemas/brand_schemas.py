from typing import Optional, Union, List
from pydantic import BaseModel


class AddBrand(BaseModel):
    brand: Union[str, None]
    parent_id: Union[str, None, int] = 0
    model: Union[str, None, int]


class UpdateBrand(BaseModel):
    id: Union[str, None, int]
    brand: Union[str, None]
    parent_id: Union[str, None, int] = 0
    model: Union[str, None, int]


class DeleteBrand(BaseModel):
    id: Union[str, None, int]
