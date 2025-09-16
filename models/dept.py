from sqlalchemy import Column, Integer, String, Enum, DateTime
from datetime import datetime

from db.base_class import Base


class Dept(Base):
    ### 部门信息表
    dept_id = Column(Integer, primary_key=True, autoincrement=True)
    parent_id = Column(Integer, default=0)
    code = Column(String(100))
    dept_name = Column(String(50), nullable=False)
    order_num = Column(Integer, default=0)
    status = Column(Enum("0", "1"), default='0')
    create_time = Column(DateTime(), default=datetime.now)
    is_air = Column(String(10), default='0')
    longitude = Column(String(100))
    latitude = Column(String(100))