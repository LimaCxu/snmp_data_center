from datetime import datetime
from sqlalchemy import Column, Integer, String, Enum, DateTime

from db.base_class import Base


class Role(Base):
    """角色"""
    ### 角色表
    role_id = Column(Integer, primary_key=True, autoincrement=True)
    role_name = Column(String(50), nullable=False)
    role_key = Column(String(100), nullable=False)
    role_sort = Column(Integer, default=0)
    data_scope = Column(Enum("1", "2", "3", "4"), default='1')
    status = Column(Enum("0", "1"), default='0')
    del_flag = Column(Enum("0", "1"), default='0')
    create_time = Column(DateTime(), default=datetime.now, onupdate=datetime.now)
    create_by = Column(String(64))
    update_time = Column(DateTime(), default=datetime.now, onupdate=datetime.now)
    update_by = Column(String(64))
    remark = Column(String(500))


class RoleMenu(Base):
    """角色-菜单-中间表"""
    ### 角色和菜单关联表
    role_id = Column(Integer, primary_key=True)
    menu_id = Column(Integer, primary_key=True)


class RoleDept(Base):
    ### 角色和部门关联表
    role_id = Column(Integer, primary_key=True)
    dept_id = Column(Integer, primary_key=True)
