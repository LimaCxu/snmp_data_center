from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from common import error_code, deps
from common.error_code import ErrorBase

from common.resp import respSuccessJson, respErrorJson
from config.conf import settings
from db.influx_db import Influx
from models.cmdb import Device
from utils.tools import DictToObj
from apps.cmdb.curd.curd_device import curd_device
from apps.cmdb.schemas import device_schemas
from apps.cmdb.views import router


@router.get("/device", summary="设备分页列表")
async def getDeviceList(*,
                        db: Session = Depends(deps.get_db),
                        token_data: str = Depends(deps.check_jwt_token),
                        name: str = Query(None),
                        ip: str = Query(None),
                        type: str = Query(None),
                        pageNum: str = Query(None),
                        pageSize: str = Query(None),
                        influxdb: Influx = Depends(deps.get_influx),
                        ):
    # try:
    filter = []
    if name is not None:
        filter.append(Device.name.like('%{}%'.format(name)))
    if ip is not None:
        filter.append(Device.ip.like('%{}%'.format(ip)))
    if type is not None:
        filter.append(Device.type == type)
    queries = [Device]
    if pageNum and pageSize:
        deviceList, total, _, _ = curd_device.get_multi(db, pageNum=int(pageNum), pageSize=int(pageSize),
                                                        filters=filter,
                                                        queries=queries, isDel=True)
    else:
        deviceList = curd_device.query(db, filters=filter, queries=queries)
        total = len(deviceList)
    # 更新设备状态
    if deviceList:
        for d in deviceList:
            obj = {
                "bucket_name": settings.INFLUXDB_BUCKET,
                "measurement": "device_status",
                "start_time": "1",
                "end_time": "now()",
                "tag": {"id": d["id"]},
                "field": ["All"],
            }
            result = influxdb.read_data(DictToObj(obj))
            print(result)
            if result:
                up_obj = {
                    "is_up": 1 if result["status"] == 1 else 2
                }
            else:
                up_obj = {
                    "is_up": 3
                }
            curd_device.update(db, _id=d["id"], obj_in=up_obj)
            d["is_up"] = up_obj["is_up"]
    # deviceList, total, _, _ = curd_device.get_multi(db, pageNum=int(pageNum), pageSize=int(pageSize), filters=filter,
    #                                                 queries=queries, isDel=True)
    data = {
        'deviceList': deviceList,
        'total': total,
    }
    return respSuccessJson(data=data)
    # except Exception as e:
    #     return respErrorJson(error=error_code.ERROR_COMM)


@router.post("/device", summary="添加设备")
async def addDevice(*,
                    db: Session = Depends(deps.get_db),
                    token_data: str = Depends(deps.check_jwt_token),
                    obj: device_schemas.AddDevice
                    ):
    if obj.name is None or obj.ip is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入完整信息"))
    # 验证名称唯一
    isDeviceName = db.query(Device).filter(Device.ip == obj.ip, Device.del_flag == '0').first()
    if isDeviceName is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该设备已存在"))
    curd_device.create(db, obj_in=obj)
    return respSuccessJson()


@router.put("/device", summary="修改设备")
async def updateDevice(*,
                       db: Session = Depends(deps.get_db),
                       token_data: str = Depends(deps.check_jwt_token),
                       obj: device_schemas.UpdateDevice
                       ):
    if obj.id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择数据"))
    if obj.name is None or obj.ip is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入完整信息"))
    # 验证名称唯一
    isDeviceName = db.query(Device).filter(Device.ip == obj.ip, Device.del_flag == '0', Device.id != obj.id).first()
    if isDeviceName is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该设备已存在"))
    curd_device.update(db, _id=obj.id, obj_in=obj)
    return respSuccessJson()


@router.delete("/device", summary="删除设备")
async def deleteDevice(*,
                       db: Session = Depends(deps.get_db),
                       token_data: str = Depends(deps.check_jwt_token),
                       obj: device_schemas.DeleteDevice
                       ):
    if obj.deviceIds is None:
        return respErrorJson(error=ErrorBase(code=500, msg="删除的数据不存在"))
    curd_device.delete(db, _id=obj.deviceIds)
    return respSuccessJson()


@router.get("/device/quantity", summary="类型设备数量")
async def getDeviceQuantity(*,
                            db: Session = Depends(deps.get_db),
                            # token_data: str = Depends(deps.check_jwt_token)
                            ):
    data = curd_device.GetNumByType(db)
    return respSuccessJson(data=data)


@router.post("/device/scanning", summary="扫描设备")
async def deviceScanning(*,
                         token_data: str = Depends(deps.check_jwt_token),
                         obj: device_schemas.ScanDevice
                         ):
    if obj.range is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入ip范围"))
    data = curd_device.ScanningDevice(range=obj.range)
    return respSuccessJson(data=data)


@router.post("/device/save", summary="批量保存设备")
async def getDeviceQuantity(*,
                            db: Session = Depends(deps.get_db),
                            token_data: str = Depends(deps.check_jwt_token),
                            obj: device_schemas.SaveDevice
                            ):
    curd_device.SaveDevice(db, obj)
    return respSuccessJson()

