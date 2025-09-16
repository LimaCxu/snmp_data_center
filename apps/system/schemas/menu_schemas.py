from typing import Optional,Union
from pydantic import BaseModel


class AddMenu(BaseModel):
    parent_id: Union[str, None, int] = 0
    menu_name: str
    icon: str = None
    menu_type: str
    order_num: Union[str, None, int] = 0
    is_frame: Union[str, None, int] = None
    is_cache: Union[str, None, int] = None
    visible: Union[str, None, int] = None
    status: Union[str, None, int] = None
    component: str = None
    path: str = None
    perms: str = None
    method: str = None
    interface_path: str = None


class UpdateMenu(BaseModel):
    menu_id: Union[str, int] = None
    parent_id: Union[str, None, int] = 0
    menu_name: str
    icon: str = None
    menu_type: str
    order_num: Union[str, None, int] = 0
    is_frame: Union[str, None, int] = None
    is_cache: Union[str, None, int] = None
    visible: Union[str, None, int] = None
    status: Union[str, None, int] = None
    component: str = None
    path: str = None
    perms: str = None
    method: str = None
    interface_path: str = None


class DeleteMenu(BaseModel):
    menu_id: int
