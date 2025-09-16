from sqlalchemy import Column, Integer, String, Enum,DateTime
from datetime import datetime

from db.base_class import Base

class Post(Base):
    ### 岗位表
    post_id = Column(Integer, primary_key=True, autoincrement=True)
    post_code = Column(String(64), nullable=False)
    post_name = Column(String(50), nullable=False)
    post_sort = Column(Integer, default=0)
    status = Column(Enum("0", "1"), default='0')
    create_time = Column(DateTime(), default=datetime.now, onupdate=datetime.now)
    create_by = Column(String(64))
    update_time = Column(DateTime(), default=datetime.now, onupdate=datetime.now)
    update_by = Column(String(64))
    remark = Column(String(500))

class UserPost(Base):
    ### 用户和岗位关联表
    user_id = Column(Integer, primary_key=True)
    post_id = Column(Integer, primary_key=True)