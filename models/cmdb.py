from sqlalchemy import Column, Integer, String, Enum, Text, DateTime

from db.base_class import Base


class Device(Base):
    ### 设备信息表
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    type = Column(String(10), nullable=False)
    ip = Column(String(100))
    status = Column(Enum("0", "1"), default='0')
    brand = Column(String(100))
    model = Column(String(100))
    remark = Column(String(500))
    key_id = Column(Integer)
    del_flag = Column(Enum("0", "1"), default='0')
    is_up = Column(Integer, default=2)
    sysName = Column(String(500))
    sysDescr = Column(String(500))
    hrMemorySize = Column(String(100))
    usability = Column(Integer)
    c_id = Column(Integer)


class SnmpKey(Base):
    ### snmp凭证管理
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    agreement = Column(String(10), nullable=False)
    community = Column(String(100), nullable=False)
    user = Column(String(100))
    authkey = Column(String(100))
    authpwd = Column(String(100))
    privkey = Column(String(20))
    privpwd = Column(String(100))
    describe = Column(String(500))
    port = Column(Integer)
    timeout = Column(Integer)
    retry = Column(Integer)


class SnmpMib(Base):
    ### snmpMIB库
    id = Column(Integer, primary_key=True, autoincrement=True)
    parent_id = Column(Integer, default=0)
    name = Column(String(100), nullable=False)
    oid = Column(String(100), nullable=False)
    describe = Column(String(500))
    method = Column(String(100))
    expression = Column(String(100))
    unit = Column(String(100))
    type = Column(Enum("0", "1"), default='0')
    is_truncate = Column(Integer)
    interval = Column(Integer)


class SnmpTemp(Base):
    ### snmp性能监控器
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    mib_ids = Column(Text)
    describe = Column(String(500))
    method = Column(String(10))
    type = Column(String(10))
    timeout = Column(Integer, default=3)
    retries = Column(Integer, default=0)
    is_save = Column(String(10), default="0")
    interval = Column(Integer, default=5)
    unit = Column(String(100))
    oid = Column(Text)
    job_id = Column(String(255))
    table_name = Column(String(50))
    res_ex = Column(String(500))


class DeviceBrand(Base):
    ### 设备品牌参数
    id = Column(Integer, primary_key=True, autoincrement=True)
    brand = Column(String(100))
    parent_id = Column(Integer, default=0)
    model = Column(String(100))


class EngineRoom(Base):
    ### 机房管理
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100))
    company = Column(String(100))
    use = Column(String(100))
    area = Column(String(100))
    phone = Column(String(100))
    address = Column(String(100))

class RoomCabinet(Base):
    ### 机柜管理
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100))
    factory = Column(String(100))
    dept = Column(String(100))
    principal = Column(String(100))
    use_time = Column(DateTime())
    create_time = Column(DateTime())
    warranty_period = Column(String(100))
    r_id = Column(Integer)
