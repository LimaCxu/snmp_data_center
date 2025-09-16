from typing import Optional

import ping3
from faker import Faker
from fastapi.encoders import jsonable_encoder
from scapy.layers.l2 import ARP, Ether
from scapy.sendrecv import srp
from sqlalchemy import func
from sqlalchemy.orm import Session

from common.curd_base import CRUDBase
from models.cmdb import SnmpMib, Device
from models.dict import DictData

custom_encoder_dict_fn = lambda x: x


class CURDDevice(CRUDBase):
    def GetNumByType(self, db: Session):
        """根据类型获取设备数量"""
        dictData = db.query(DictData).filter(DictData.dict_type == "env_devices").order_by(DictData.dict_sort).all()
        devList = []
        if dictData:
            for d in dictData:
                dictData = self.model_to_dict(d)
                num = db.query(func.count(self.model.id)).filter(Device.del_flag == "0",
                                                                 Device.type == dictData['dict_value']).scalar()
                dictData["num"] = num
                devList.append(dictData)
        data = {
            'devList': devList
        }
        return data

    def ScanningDevice(self, range: str):
        """扫描设备"""
        # 创建 ARP 请求包
        arp = ARP(pdst=range)
        # 创建以太网数据包
        ether = Ether(dst="ff:ff:ff:ff:ff:ff")

        # 组合请求和以太网数据包
        packet = ether / arp

        # 发送数据包并获取响应
        result, unanswered = srp(packet, timeout=2, verbose=0)

        # 遍历响应并打印每个设备的 IP 和 MAC 地址
        devices = []
        for sent, received in result:
            devices.append({'ip': received.psrc, 'mac': received.hwsrc})

        list = []
        i = 0
        for device in devices:
            arr = {}
            arr["index"] = i
            arr["ip"] = device['ip']
            arr["mac"] = device['mac']
            arr["loading"] = True
            list.append(arr)
            i += 1
        data = {
            'ipList': list,
        }
        return data

    def PingDevice(self, ip=str):
        """ping设备"""
        ping_result = ping3.ping(ip)

        if ping_result is not None:
            status = 0
        else:
            status = 1
        return status

    def SaveDevice(self, db: Session, obj):
        """批量保存"""
        # 创建Faker对象
        fake = Faker()
        if obj.ips is not None:
            for m in obj.ips:
                random_str = fake.pystr(min_chars=4, max_chars=4)
                isDevice = db.self(self.model).filter(Device.ip == m, Device.type == obj.type, Device.del_flag == 0).first()
                if isDevice is None:
                    add = Device(ip=m, name=obj.name + "_" + str(random_str), type=obj.type)
                    db.add(add)
        db.commit()


curd_device = CURDDevice(Device)
