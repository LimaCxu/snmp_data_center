from datetime import datetime
from sqlalchemy import Column, Integer, String, Enum, DateTime, Text
from sqlalchemy.ext.declarative import as_declarative, declared_attr
from db.base_class import Base


class User(Base):
    """用户表"""
    user_id = Column(Integer, primary_key=True, autoincrement=True)
    nickname = Column(String(50))
    username = Column(String(50), nullable=False)
    password = Column(String(50), nullable=False)
    dept_id = Column(Integer)
    phonenumber = Column(String(50))
    email = Column(String(50))
    sex = Column(Enum("0", "1", "2"), default='1')
    avatar = Column(Text)
    status = Column(Enum("0", "1"), default='0')
    login_time = Column(DateTime())
    create_time = Column(DateTime(), default=datetime.now, onupdate=datetime.now)
    create_by = Column(String(64))
    update_time = Column(DateTime())
    update_by = Column(String(64))
    salt = Column(String(5))
    is_login = Column(Enum("0", "1"), default='0')
    def_pwd = Column(Enum("0", "1"), default='0')


class UserRole(Base):
    """用户-权限组-中间表"""
    ### 用户和角色关联表
    user_id = Column(Integer, primary_key=True)
    role_id = Column(Integer, primary_key=True)


class Logininfor(Base):
    ### 登录日志
    info_id = Column(Integer, primary_key=True)
    username = Column(String(50))
    ipaddr = Column(String(128))
    login_location = Column(String(255))
    browser = Column(String(255))
    os = Column(String(50))
    status = Column(Enum("0", "1"), default='0')
    msg = Column(String(255))
    login_time = Column(DateTime(), default=datetime.now, onupdate=datetime.now)
