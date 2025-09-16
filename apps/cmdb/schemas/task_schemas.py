from typing import Optional, Union, List, Any
from pydantic import BaseModel, Field, ConfigDict


class TaskParams(BaseModel):
    name: str
    group: str = None
    job_class: str
    exec_strategy: str
    expression: str
    is_active: bool = True  # 临时字段，不在表中创建
    remark: str = None
    start_date: str = None
    end_date: str = None


class AddTaskParams(BaseModel):
    name: str
    group: str = None
    temp_id: int
    table_name: str
    exec_strategy: str
    expression: str
    is_active: bool = True  # 临时字段，不在表中创建
    remark: str = None
    # start_date: str = None
    # end_date: str = None


class UpdateTaskParams(BaseModel):
    name: str
    group: str = None
    temp_id: int
    table_name: str
    exec_strategy: str
    expression: str
    is_active: bool = True  # 临时字段，不在表中创建
    remark: str = None
    str_id: str


class SetTaskParams(BaseModel):
    is_active: bool = True
    str_id: str


class delTaskParams(BaseModel):
    str_id: str


class Task(BaseModel):
    name: str
    group: Optional[str] = None
    temp_id: int
    table_name: str
    exec_strategy: str
    expression: str
    is_active: Optional[bool] = True  # 临时字段，不在表中创建
    remark: Optional[str] = None
    # start_date: Any = None
    # end_date: Any = None
    # str_id: str = Field(..., alias='str_id')


class TaskSimpleOut(Task):
    model_config = ConfigDict(from_attributes=True)
    id: str = Field(..., alias='str_id')
    create_datetime: Any
    update_datetime: Any
    last_run_datetime: Any = None  # 临时字段，不在表中创建
