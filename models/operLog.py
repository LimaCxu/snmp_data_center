from sqlalchemy import Column, Integer, String, Enum, DateTime, Text
from datetime import datetime

from db.base_class import Base


class OperLog(Base):
    __tablename__ = 'db_oper_log'
    ### 操作日志表
    oper_id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(50))
    business_type = Column(Enum("0", "1", "2", "3"), default='0')
    method = Column(String(100))
    request_method = Column(String(10))
    operator_type = Column(Enum("0", "1"), default='1')
    oper_name = Column(String(50))
    dept_name = Column(String(50))
    oper_url = Column(String(255))
    oper_ip = Column(String(128))
    oper_location = Column(String(255))
    oper_param = Column(Text)
    json_result = Column(Text)
    status = Column(Enum("0", "1"), default='0')
    error_msg = Column(Text)
    oper_time = Column(DateTime(), default=datetime.now, onupdate=datetime.now)
