from sqlalchemy import Column, Integer, String, Enum, DateTime
from datetime import datetime

from db.base_class import Base


class Menu(Base):
    """ 菜单表 """
    menu_id = Column(Integer, primary_key=True, autoincrement=True)
    menu_name = Column(String(50), nullable=False)
    parent_id = Column(Integer, default=0)
    order_num = Column(Integer, default=0)
    path = Column(String(100))
    component = Column(String(100))
    is_frame = Column(Enum("0", "1"), default='0')
    is_cache = Column(Enum("0", "1"), default='0')
    menu_type = Column(Enum("M", "C", "F"))
    visible = Column(Enum("0", "1"), default='0')
    status = Column(Enum("0", "1"), default='0')
    perms = Column(String(50))
    icon = Column(String(50))
    create_time = Column(DateTime(), default=datetime.now, onupdate=datetime.now)
    create_by = Column(String(64))
    update_time = Column(DateTime(), default=datetime.now, onupdate=datetime.now)
    update_by = Column(String(64))
    remark = Column(String(500))
    interface_path = Column(String(255))
    method = Column(String(20))
