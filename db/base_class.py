from datetime import datetime
 
from sqlalchemy import Column, Integer, DateTime, modifier
from sqlalchemy.orm import InstrumentedAttribute, properties
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import as_declarative, declared_attr

from config.conf import settings
from utils.transform import camel_case_2_underscore


@as_declarative()
class Base:
    # Generate __tablename__ automatically
    @declared_attr
    def __tablename__(cls) -> str:
        # 如果没有指定__tablename__  则默认使用model类名转换表名字
        return (settings.SQL_TABLE_PREFIX or "") + camel_case_2_underscore(cls.__name__)

    @staticmethod
    def dt2ts(column: Column, label: str = ""):
        """
        使用原生SQL把数据库时间转换为时间戳(使用时间戳解决时区问题)
        :param column:  type: Column    需要转换的数据库日期字段
        :param label:   type: string    转后时间戳的的字段名(相当于 sql 中的 AS )
        """
        # ts = func.strftime('%%s', column)  # sqlite
        # ts = cast(func.date_part('EPOCH', column), Integer) # pgsql
        ts = func.unix_timestamp(column) # mysql
        return ts.label(label) if label else ts

    @staticmethod
    def ts2dt(column: Column, label: str = ""):
        # dt = func.datetime(column,'unixepoch')  # sqlite
        # dt = func.to_timestamp(column)    # pgsql
        dt = func.from_unixtime(column)  # mysql
        return dt.label(label) if label else dt

    @classmethod
    def listColumns(cls):
        """
        列出所有字段
        """
        return [getattr(cls, i) for i in dir(cls) if isinstance(getattr(cls, i), InstrumentedAttribute) 
                and isinstance(getattr(cls, i).comparator, properties.ColumnProperty.Comparator)]

    def dict(self):
        return {c.name: getattr(self, c.name, None) for c in self.__table__.columns}

    def list(self):
        return [getattr(self, c.name, None) for c in self.__table__.columns]



