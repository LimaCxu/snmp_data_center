import math

from aioredis import Redis
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from apps.cmdb.curd.curd_device import curd_device
from apps.screen.curd.curd_snmp import curd_snmp
from common import error_code, deps
from common.error_code import ErrorBase

from common.resp import respSuccessJson, respErrorJson
from config.conf import settings
from db.influx_db import Influx
from models.cmdb import EngineRoom, RoomCabinet, Device
from apps.cmdb.curd.curd_temp import curd_temp
from apps.screen.views import router
from utils.tools import DictToObj
from datetime import datetime


@router.get("/deviceInfo", summary="设备基本信息")
async def getDeviceInfo(*,
                        db: Session = Depends(deps.get_db),
                        id: str = Query(None),
                        ):
    deviceInfo = db.query(Device).get(id)
    arr = curd_snmp.model_to_dict(deviceInfo)
    return respSuccessJson(data=arr)


@router.get("/memUsed", summary="内存使用率")
async def getMemUsed(*,
                     influxdb: Influx = Depends(deps.get_influx),
                     id: str = Query(None),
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
    result = influxdb.query_data(query=query)

    x = []
    r = None
    for table in result:
        for record in table.records:
            arr = {}
            arr[record.get_field()] = record.get_value()
            res_time = record.get_time().strftime("%H:%M:%S")
            arr["time"] = str(res_time)
            x.append(arr["time"])
            r = arr[record.get_field()]
    return respSuccessJson(data={"rows": r})


@router.get("/cpuUsed", summary="设备CPU使用率")
async def deviceCpuUsed(*,
                        influxdb: Influx = Depends(deps.get_influx),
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
    r = None
    for table in result:
        for record in table.records:
            arr = {}
            arr[record.get_field()] = record.get_value()
            res_time = record.get_time().strftime("%H:%M:%S")
            arr["time"] = str(res_time)
            x.append(arr["time"])
            r = arr[record.get_field()]
    return respSuccessJson(data={"rows": r})


@router.get("/diskUsed", summary="磁盘利用率")
async def deviceCpuUsed(*,
                        influxdb: Influx = Depends(deps.get_influx),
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
        "measurement": "disk_used_rate",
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
    r = None
    for table in result:
        for record in table.records:
            arr = {}
            arr[record.get_field()] = record.get_value()
            res_time = record.get_time().strftime("%H:%M:%S")
            arr["time"] = str(res_time)
            x.append(arr["time"])
            r = arr[record.get_field()]
    return respSuccessJson(data={"rows": r})


