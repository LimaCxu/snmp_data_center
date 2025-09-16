from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from common import error_code, deps
from common.curd_base import CRUDBase
from common.error_code import ErrorBase

from common.resp import respSuccessJson, respErrorJson
from models.cmdb import EngineRoom, RoomCabinet, Device
from apps.cmdb.curd.curd_temp import curd_temp
from apps.cmdb.schemas import rooms_schemas
from apps.cmdb.views import router


@router.get("/rooms", summary="机房列表")
async def getEngineRoom(*,
                        db: Session = Depends(deps.get_db),
                        token_data: str = Depends(deps.check_jwt_token),
                        ):
    roomList = db.query(EngineRoom).all()
    list = []
    if roomList:
        for room in roomList:
            dataDict = curd_temp.model_to_dict(room)
            list.append(dataDict)
    data = {
        'rows': list,
    }
    return respSuccessJson(data=data)


@router.post("/rooms", summary="添加机房")
async def getEngineRoom(*,
                        db: Session = Depends(deps.get_db),
                        token_data: str = Depends(deps.check_jwt_token),
                        obj: rooms_schemas.AddRoom
                        ):
    # 验证唯一
    isHas = db.query(EngineRoom).filter(EngineRoom.name == obj.name).first()
    if isHas is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该数据已存在"))
    CRUDBase(EngineRoom).create(db, obj_in=obj)
    return respSuccessJson()


@router.put("/rooms", summary="修改机房")
async def updateBrand(*,
                      db: Session = Depends(deps.get_db),
                      token_data: str = Depends(deps.check_jwt_token),
                      obj: rooms_schemas.UpdateRoom
                      ):
    if obj.id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择数据"))
    # 验证唯一
    isHas = db.query(EngineRoom).filter(EngineRoom.name == obj.name, EngineRoom.id != obj.id).first()
    if isHas is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该数据已存在"))
    CRUDBase(EngineRoom).update(db, _id=obj.id, obj_in=obj)
    return respSuccessJson()


@router.delete("/rooms", summary="删除机房")
async def deletePost(*,
                     db: Session = Depends(deps.get_db),
                     token_data: str = Depends(deps.check_jwt_token),
                     obj: rooms_schemas.DeleteRoom
                     ):
    if obj.id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="删除的数据不存在"))
    CRUDBase(EngineRoom).remove(db, _id=obj.id)
    return respSuccessJson()


@router.get("/rooms_cabinet", summary="机柜列表")
async def getEngineRoom(*,
                        db: Session = Depends(deps.get_db),
                        token_data: str = Depends(deps.check_jwt_token),
                        r_id: str = Query(None),
                        pageNum: str = Query(1),
                        pageSize: str = Query(10),
                        ):
    if r_id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择机房"))
    filter = []
    filter.append(RoomCabinet.r_id == r_id)
    queries = [RoomCabinet]
    rows, total, _, _ = CRUDBase(RoomCabinet).get_multi(db, pageNum=int(pageNum), pageSize=int(pageSize),
                                                        filters=filter,
                                                        queries=queries, to_dict=True)

    data = {
        'rows': rows,
        'total': total,
    }
    return respSuccessJson(data=data)


@router.post("/rooms_cabinet", summary="添加机柜信息")
async def getEngineRoom(*,
                        db: Session = Depends(deps.get_db),
                        token_data: str = Depends(deps.check_jwt_token),
                        obj: rooms_schemas.AddCabinet
                        ):
    if obj.r_id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择机柜"))
    # 验证唯一
    isHas = db.query(RoomCabinet).filter(RoomCabinet.r_id == obj.r_id, RoomCabinet.name == obj.name).first()
    if isHas is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该数据已存在"))
    CRUDBase(RoomCabinet).create(db, obj_in=obj)
    return respSuccessJson()


@router.put("/rooms_cabinet", summary="修改机柜")
async def updateBrand(*,
                      db: Session = Depends(deps.get_db),
                      token_data: str = Depends(deps.check_jwt_token),
                      obj: rooms_schemas.UpdateCabinet
                      ):
    if obj.id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择数据"))
    if obj.r_id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择机柜"))
    # 验证唯一
    isHas = db.query(RoomCabinet).filter(RoomCabinet.r_id == obj.r_id, RoomCabinet.name == obj.name,
                                         RoomCabinet.id != obj.id).first()
    if isHas is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该数据已存在"))
    CRUDBase(RoomCabinet).update(db, _id=obj.id, obj_in=obj)
    return respSuccessJson()


@router.delete("/rooms_cabinet", summary="删除机柜")
async def deletePost(*,
                     db: Session = Depends(deps.get_db),
                     token_data: str = Depends(deps.check_jwt_token),
                     obj: rooms_schemas.DeleteCabinet
                     ):
    if obj.id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="删除的数据不存在"))
    CRUDBase(RoomCabinet).remove(db, _id=obj.id)
    return respSuccessJson()


@router.get("/device_b_list", summary="机柜未绑定设备")
async def device_b_list(*,
                        db: Session = Depends(deps.get_db),
                        token_data: str = Depends(deps.check_jwt_token),
                        c_id: str = Query(None),
                        ):
    deviceList = db.query(Device).filter(Device.del_flag == "0").all()
    rows = []
    nrows = []
    if deviceList:
        for device in deviceList:
            info = curd_temp.model_to_dict(device)
            arr = {}
            arr["key"] = info["id"]
            arr["label"] = info["ip"]
            arr["ip"] = info["ip"]
            if str(info["c_id"]) == str(c_id):
                rows.append(int(info["id"]))
            if info["c_id"] is None or str(info["c_id"]) == str(c_id):
                nrows.append(arr)
    data = {
        'rows': rows,
        'nrows': nrows
    }
    return respSuccessJson(data=data)


@router.post("/device_b_list", summary="机柜绑定设备")
async def device_b_list(*,
                        db: Session = Depends(deps.get_db),
                        token_data: str = Depends(deps.check_jwt_token),
                        obj: rooms_schemas.BindingCabinet
                        ):
    ids = obj.ids.split(',')
    deviceList = db.query(Device).filter(Device.del_flag == "0").all()
    if deviceList:
        for device in deviceList:
            # 解绑
            if str(device.c_id) == str(obj.c_id):
                if str(device.id) not in ids:
                    device.c_id = None
                else:
                    device.c_id = obj.c_id
            else:
                # 绑定
                if str(device.id) in ids:
                    device.c_id = obj.c_id
        db.commit()
    return respSuccessJson()
