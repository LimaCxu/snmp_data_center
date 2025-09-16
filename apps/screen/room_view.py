from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from apps.cmdb.curd.curd_device import curd_device
from common import error_code, deps
from common.error_code import ErrorBase

from common.resp import respSuccessJson, respErrorJson
from models.cmdb import EngineRoom, RoomCabinet, Device
from apps.cmdb.curd.curd_temp import curd_temp
from apps.screen.views import router


@router.get("/room", summary="机房信息")
async def getRoomOne(*, db: Session = Depends(deps.get_db)):
    roomInfo = db.query(EngineRoom).order_by(EngineRoom.id).first()
    rows = curd_temp.model_to_dict(roomInfo)
    data = {
        'rows': rows,
    }
    return respSuccessJson(data=data)


@router.get("/cabinet", summary="根据机房查询下面机柜")
async def getCabinet(*, db: Session = Depends(deps.get_db)):
    cabinetList = db.query(RoomCabinet).order_by(RoomCabinet.r_id == 1).all()
    rows = []
    for i in cabinetList:
        info = curd_temp.model_to_dict(i)
        rows.append(info)
    data = {
        'rows': rows,
    }
    return respSuccessJson(data=data)


@router.get("/device/quantity", summary="类型设备数量")
async def getDeviceQuantity(*, db: Session = Depends(deps.get_db)):
    data = curd_device.GetNumByType(db)
    return respSuccessJson(data=data)


@router.get("/getCabinetDevice", summary="查询机柜内设备")
async def getCabinetDevice(*, db: Session = Depends(deps.get_db), id: str = Query(None)):
    if id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择机柜"))
    devList = db.query(Device).filter(Device.c_id == id).all()
    rows = []
    for i in devList:
        info = curd_temp.model_to_dict(i)
        rows.append(info)
    data = {
        'rows': rows,
    }
    return respSuccessJson(data=data)
