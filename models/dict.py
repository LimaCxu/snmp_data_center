from sqlalchemy import Column, Integer, String, Enum, DateTime
from datetime import datetime

from db.base_class import Base


class DictData(Base):
    ### 字典数据表
    dict_code = Column(Integer, primary_key=True, autoincrement=True)
    dict_sort = Column(Integer, default=0)
    dict_label = Column(String(100))
    dict_value = Column(String(100))
    dict_type = Column(String(100))
    css_class = Column(String(100))
    list_class = Column(String(100))
    is_default = Column(Enum("Y", "N"), default='N')
    status = Column(Enum("0", "1"), default='0')
    create_time = Column(DateTime(), default=datetime.now, onupdate=datetime.now)
    create_by = Column(String(64))
    update_time = Column(DateTime(), default=datetime.now, onupdate=datetime.now)
    update_by = Column(String(64))
    remark = Column(String(500))


class DictType(Base):
    ### 字典类型表
    dict_id = Column(Integer, primary_key=True, autoincrement=True)
    dict_name = Column(String(100))
    dict_type = Column(String(100))
    status = Column(Enum("0", "1"), default='0')
    create_time = Column(DateTime(), default=datetime.now, onupdate=datetime.now)
    create_by = Column(String(64))
    update_time = Column(DateTime(), default=datetime.now, onupdate=datetime.now)
    update_by = Column(String(64))
    remark = Column(String(500))