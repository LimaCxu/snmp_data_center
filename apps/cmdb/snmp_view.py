import json
import math
import time
from datetime import datetime

from aioredis import Redis
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from common import error_code, deps
from common.deps import get_dependency_with_timeout

from common.resp import respSuccessJson, respErrorJson
from db.influx_db import Influx
from models.cmdb import SnmpKey, Device, SnmpTemp
from utils.tools import DictToObj, timeToUTC, getInterfaceType, bps_to_mbps, bytes_to_mb
from apps.cmdb.curd.curd_snmp import curd_snmp
from apps.cmdb.views import router
from config.conf import settings


@router.get("/snmp/status", summary="查询设备在线状态")
async def getDeviceStatus(*,
                          db: Session = Depends(deps.get_db),
                          # token_data: str = Depends(deps.check_jwt_token),
                          id: str = Query(None)
                          ):
    deviceInfo = db.query(SnmpKey, Device).join(SnmpKey, SnmpKey.id == Device.key_id).filter(
        Device.id == id).first()
    status = 2
    if deviceInfo:
        arr = {}
        arr["ip"] = deviceInfo[1].ip
        arr["name"] = deviceInfo[1].name
        version = int(deviceInfo[0].agreement)

        key_info = deviceInfo[0]
        if version != 3:
            res = curd_snmp.getSnmpResponse(type="MIB", version=version,
                                            MIB={"key": "SNMPv2-MIB", "value": "sysUpTime"},
                                            data=curd_snmp.model_to_dict(key_info), ip=arr["ip"])
            if res:
                if res["code"] != 200:
                    status = 2
                else:
                    status = 1
        else:
            res = curd_snmp.getSnmpResponse(type="MIB", version=version,
                                            MIB={"key": "SNMPv2-MIB", "value": "sysUpTime"},
                                            data=curd_snmp.model_to_dict(key_info), ip=arr["ip"])
            if res:
                if res["code"] != 200:
                    status = 2
                else:
                    status = 1
    data = {
        "status": status
    }
    return respSuccessJson(data=data)


@router.get("/snmp/def", summary="查询设备基本信息")
async def getDeviceDef(*,
                       db: Session = Depends(deps.get_db),
                       redis: Redis = Depends(deps.get_redis),
                       # token_data: str = Depends(deps.check_jwt_token),
                       # commons: Depends = Depends(get_dependency_with_timeout(10)),
                       id: str = Query(None)
                       ):
    obj = await curd_snmp.GetTempInfo(db, device_id=id, temp_id=1)

    res = await curd_snmp.ParseOidJson(db, redis, DictToObj(obj))
    arr = {
        "sysDescr": "",
        "sysName": "",
        "hrMemorySize": "",
        "ip": "",
        "is_up": 3,
    }
    if res:
        arr = {
            "sysDescr": res["描述"],
            "sysName": res["机器名"],
            "hrMemorySize": str(math.ceil(curd_snmp.str_to_num(res["内存大小"].split('GB')[0]))) + "GB" if
            res["内存大小"].split('GB')[0] and res["内存大小"].split('GB')[0] != "None" else None,
            "ip": res["ip"],
            "is_up": 1 if res["在线状态"] else 2,
        }
        deviceInfo = db.query(Device).get(id)
        deviceInfo.is_up = 1 if arr["is_up"] else 2
        deviceInfo.name = arr["sysName"] if arr["sysName"] else None
        deviceInfo.sysName = arr["sysName"] if arr["sysName"] else None
        deviceInfo.sysDescr = arr["sysDescr"] if arr["sysDescr"] else None
        deviceInfo.hrMemorySize = arr["hrMemorySize"] if arr["hrMemorySize"] else None
        db.commit()
    return respSuccessJson(data=arr)


@router.get("/snmp/get_def", summary="设备基本信息")
async def getDeviceInfo(*,
                        db: Session = Depends(deps.get_db),
                        # token_data: str = Depends(deps.check_jwt_token),
                        id: str = Query(None),

                        ):
    deviceInfo = db.query(Device).get(id)
    arr = curd_snmp.model_to_dict(deviceInfo)
    return respSuccessJson(data=arr)


@router.get("/snmp/availability", summary="设备可用性时间线")
async def deviceAvailability(*,
                             influxdb: Influx = Depends(deps.get_influx),
                             token_data: str = Depends(deps.check_jwt_token),
                             id: int = Query(None)
                             ):
    # 获取当前时间
    current_time = datetime.now()
    # 获取今天的 0 点时间
    today_start = datetime(current_time.year, current_time.month, current_time.day)
    # 计算时间差异，单位为分钟
    minutes_diff = (current_time - today_start).total_seconds() / 60

    obj = {
        "bucket_name": settings.INFLUXDB_BUCKET,
        "measurement": "device_status",
        "start_time": str(-int(minutes_diff)) + "m",
        "end_time": "now()",
        "tag": {"id": id},
        "field": ["All"],
    }
    data = DictToObj(obj)
    query = f'''
            from(bucket: "{data.bucket_name}")''' + ''' 
            |> range(start: {}, stop: {})'''.format(data.start_time, data.end_time) + f'''
            |> filter(fn:(r) => r["_measurement"] == "{data.measurement}")'''
    query = query + f'''|> timeShift(duration: 8h)'''
    for i in range(len(data.tag)):
        if i == 0:
            query = query + f'''|> filter(fn:(r) => r["{list(data.tag.keys())[i]}"] == "{list(data.tag.values())[i]}" '''
        elif i < len(data.tag):
            query = query + f''' or r["{list(data.tag.keys())[i]}"] == "{list(data.tag.values())[i]}"'''

    query = query + ')'
    query = query + f'''|> window(every: 1h)'''
    query = query + f'''|> last()'''
    result = influxdb.query_data(query=query)
    resList = []
    for table in result:
        for record in table.records:
            arr = {}
            arr[record.get_field()] = record.get_value()
            arr["time"] = int(record.get_time().hour)
            resList.append(arr)
    # 当前hour
    hour = int(datetime.now().hour)
    # 时间列表
    x = []
    dataList = []
    for i in range(hour + 1):
        status = 0
        if resList:
            for r in resList:
                if i == r["time"]:
                    status = r["status"]
        dataList.append([i, status])
        x.append(i)
    return respSuccessJson(data={"x": x, "dataList": dataList})


@router.get("/snmp/memUsed", summary="设备内存使用率")
async def deviceMemUsed(*,
                        influxdb: Influx = Depends(deps.get_influx),
                        # token_data: str = Depends(deps.check_jwt_token),
                        id: int = Query(None)
                        ):
    # 获取当前时间
    current_time = datetime.now()
    # 获取今天的 0 点时间
    today_start = datetime(current_time.year, current_time.month, current_time.day)
    # 计算时间差异，单位为分钟
    minutes_diff = (current_time - today_start).total_seconds() / 60

    obj = {
        "bucket_name": settings.INFLUXDB_BUCKET,
        "measurement": "mem_used_rate",
        "start_time": str(-int(minutes_diff)) + "m",
        "end_time": "now()",
        "tag": {"id": id},
        "field": ["All"],
    }
    data = DictToObj(obj)
    query = f'''
                from(bucket: "{data.bucket_name}")''' + ''' 
                |> range(start: {}, stop: {})'''.format(data.start_time, data.end_time) + f'''
                |> filter(fn:(r) => r["_measurement"] == "{data.measurement}")'''
    query = query + f'''|> timeShift(duration: 8h)'''
    for i in range(len(data.tag)):
        if i == 0:
            query = query + f'''|> filter(fn:(r) => r["{list(data.tag.keys())[i]}"] == "{list(data.tag.values())[i]}" '''
        elif i < len(data.tag):
            query = query + f''' or r["{list(data.tag.keys())[i]}"] == "{list(data.tag.values())[i]}"'''

    query = query + ')'
    # query = query + f'''|> window(every: 1h)'''
    # query = query + f'''|> last()'''
    result = influxdb.query_data(query=query)

    x = []
    dataList = []
    for table in result:
        for record in table.records:
            arr = {}
            arr[record.get_field()] = record.get_value()
            res_time = record.get_time().strftime("%H:%M:%S")
            arr["time"] = str(res_time)
            x.append(arr["time"])
            dataList.append(arr[record.get_field()])

    return respSuccessJson(data={"x": x, "dataList": dataList})


@router.get("/snmp/cpuUsed", summary="设备CPU使用率")
async def deviceCpuUsed(*,
                        influxdb: Influx = Depends(deps.get_influx),
                        # token_data: str = Depends(deps.check_jwt_token),
                        id: int = Query(None)
                        ):
    # 获取当前时间
    current_time = datetime.now()
    # 获取今天的 0 点时间
    today_start = datetime(current_time.year, current_time.month, current_time.day)
    # 计算时间差异，单位为分钟
    minutes_diff = (current_time - today_start).total_seconds() / 60

    obj = {
        "bucket_name": settings.INFLUXDB_BUCKET,
        "measurement": "cpu_used_rate",
        "start_time": str(-int(minutes_diff)) + "m",
        "end_time": "now()",
        "tag": {"id": id},
        "field": ["All"],
    }
    data = DictToObj(obj)
    query = f'''
                from(bucket: "{data.bucket_name}")''' + ''' 
                |> range(start: {}, stop: {})'''.format(data.start_time, data.end_time) + f'''
                |> filter(fn:(r) => r["_measurement"] == "{data.measurement}")'''
    query = query + f'''|> timeShift(duration: 8h)'''
    for i in range(len(data.tag)):
        if i == 0:
            query = query + f'''|> filter(fn:(r) => r["{list(data.tag.keys())[i]}"] == "{list(data.tag.values())[i]}" '''
        elif i < len(data.tag):
            query = query + f''' or r["{list(data.tag.keys())[i]}"] == "{list(data.tag.values())[i]}"'''

    query = query + ')'
    result = influxdb.query_data(query=query)

    x = []
    dataList = []
    for table in result:
        for record in table.records:
            arr = {}
            arr[record.get_field()] = record.get_value()
            res_time = record.get_time().strftime("%H:%M:%S")
            arr["time"] = str(res_time)
            x.append(arr["time"])
            dataList.append(arr[record.get_field()])

    return respSuccessJson(data={"x": x, "dataList": dataList})


@router.get("/snmp/interface", summary="设备网口信息")
async def deviceInterface(*,
                          influxdb: Influx = Depends(deps.get_influx),
                          # token_data: str = Depends(deps.check_jwt_token),
                          id: int = Query(None)
                          ):
    # 获取当前时间
    current_time = datetime.now()
    # 获取今天的 0 点时间
    today_start = datetime(current_time.year, current_time.month, current_time.day)
    # 计算时间差异，单位为分钟
    minutes_diff = (current_time - today_start).total_seconds() / 60

    obj = {
        "bucket_name": settings.INFLUXDB_BUCKET,
        "measurement": "net_interface",
        "start_time": str(-int(minutes_diff)) + "m",
        "end_time": "now()",
        "tag": {"id": id},
        "field": ["All"],
    }
    data = DictToObj(obj)
    query = f'''
                from(bucket: "{data.bucket_name}")''' + ''' 
                |> range(start: {}, stop: {})'''.format(data.start_time, data.end_time) + f'''
                |> filter(fn:(r) => r["_measurement"] == "{data.measurement}")'''
    query = query + f'''|> timeShift(duration: 8h)'''
    for i in range(len(data.tag)):
        if i == 0:
            query = query + f'''|> filter(fn:(r) => r["{list(data.tag.keys())[i]}"] == "{list(data.tag.values())[i]}" '''
        elif i < len(data.tag):
            query = query + f''' or r["{list(data.tag.keys())[i]}"] == "{list(data.tag.values())[i]}"'''

    query = query + ')'
    query = query + f'''|> last()'''

    result = influxdb.query_data(query=query)
    json_res = ""
    time = ""
    for table in result:
        for record in table.records:
            json_res = record.get_value()
            res_time = record.get_time().strftime("%H:%M:%S")
            time = str(res_time)
    resultList = []
    if json_res:
        resList = json.loads(json_res)
        for i in resList["table"]:
            arr = {}
            arr["desc"] = i["a"]
            arr["type"] = getInterfaceType(i["b"]) if i["b"] else None
            arr["mut"] = i["c"]
            arr["speed"] = bps_to_mbps(int(i["d"])) if i["d"] else None
            arr["status"] = i["e"]
            arr["inOctets"] = bytes_to_mb(int(i["f"])) if i["f"] else None
            arr["outOctets"] = bytes_to_mb(int(i["g"])) if i["g"] else None
            arr["inUcastPkts"] = i["h"]
            arr["outUcastPkts"] = i["i"]
            if i["a"]:
                resultList.append(arr)
    return respSuccessJson(data={"time": time, "dataList": resultList})


@router.get("/snmp/getProcess", summary="设备活动进程")
async def getProcess(*,
                     db: Session = Depends(deps.get_db),
                     redis: Redis = Depends(deps.get_redis),
                     # token_data: str = Depends(deps.check_jwt_token),
                     id: int = Query(None)
                     ):
    temp = db.query(SnmpTemp).filter(SnmpTemp.name == "运行进程信息").first()
    resultList = []
    if temp:
        obj = {
            "id": id,
            "oid": temp.oid,
            "method": temp.method,
            "res_ex": temp.res_ex,
            "timeout": temp.timeout,
            "retries": temp.retries,
        }
        try:
            res = await curd_snmp.ParseOidJson(db, redis, DictToObj(obj))
            if res and "table" in res and res["table"]:
                for i in res["table"]:
                    arr = {}
                    arr["id"] = i["a"]
                    arr["name"] = i["b"]
                    arr["path"] = i["c"]
                    arr["params"] = i["d"]
                    arr["cpu"] = i["e"]
                    arr["mem"] = i["f"]
                    if i["a"]:
                        resultList.append(arr)
        except:
            resultList = []
    return respSuccessJson(data={"dataList": resultList})


@router.get("/snmp/getInstalledSoftware", summary="设备安装的软件")
async def getInstalledSoftware(*,
                               db: Session = Depends(deps.get_db),
                               redis: Redis = Depends(deps.get_redis),
                               # token_data: str = Depends(deps.check_jwt_token),
                               id: int = Query(None)
                               ):
    temp = db.query(SnmpTemp).filter(SnmpTemp.name == "安装的软件").first()
    resultList = []
    if temp:
        obj = {
            "id": id,
            "oid": temp.oid,
            "method": temp.method,
            "res_ex": temp.res_ex,
            "timeout": temp.timeout,
            "retries": temp.retries,
        }
        try:
            res = await curd_snmp.ParseOidJson(db, redis, DictToObj(obj))
            if res and "table" in res and res["table"]:
                for i in res["table"]:
                    arr = {}
                    arr["name"] = i["a"]
                    if i["a"]:
                        resultList.append(arr)
        except:
            resultList = []
    return respSuccessJson(data={"dataList": resultList})
