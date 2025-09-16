from typing import Union, List
from pydantic import BaseModel, AnyHttpUrl, conint


class LoginUserInfoSchema(BaseModel):
    username: str
    password: str
