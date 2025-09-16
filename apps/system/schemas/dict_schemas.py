from typing import Optional, Union, List
from pydantic import BaseModel


class AddDict(BaseModel):
    dict_type: Union[str, None] = ""
    dict_label: Union[str, None] = ""
    dict_value: Union[str, None, int] = 0
    css_class: Union[str, None] = ""
    dict_sort: Union[str, None, int] = "0"
    list_class: Union[str, None] = ""
    status: Union[str, None, int] = "0"
    remark: Union[str, None] = ""

class UpdateDict(BaseModel):
    dict_code: Union[str, None, int]
    dict_type: Union[str, None] = ""
    dict_label: Union[str, None] = ""
    dict_value: Union[str, None, int] = 0
    css_class: Union[str, None] = ""
    dict_sort: Union[str, None, int] = "0"
    list_class: Union[str, None] = ""
    status: Union[str, None, int] = "0"
    remark: Union[str, None] = ""

class DeleteDict(BaseModel):
    dictCodes: Union[str, None, int]


class AddDictType(BaseModel):
    dict_name: Union[str, None] = ""
    dict_type: Union[str, None] = ""
    status: Union[str, None, int] = "0"
    remark: Union[str, None] = ""

class updateDictType(BaseModel):
    dict_id: Union[str, None, int]
    dict_name: Union[str, None] = ""
    dict_type: Union[str, None] = ""
    status: Union[str, None, int] = "0"
    remark: Union[str, None] = ""

class DeleteDictType(BaseModel):
    dictIds: Union[str, None, int]