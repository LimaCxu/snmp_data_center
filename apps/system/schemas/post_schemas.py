from typing import Optional, Union, List
from pydantic import BaseModel


class AddPost(BaseModel):
    post_code: Union[str, None] = None
    post_name: Union[str, None] = 0
    status: Union[str, None, int] = 0
    remark: Union[str, None] = None


class UpdatePost(BaseModel):
    post_id: Union[str, None, int]
    post_code: Union[str, None] = None
    post_name: Union[str, None] = 0
    status: Union[str, None, int] = 0
    remark: Union[str, None] = None


class DeletePost(BaseModel):
    postIds: Union[str, None, int]
