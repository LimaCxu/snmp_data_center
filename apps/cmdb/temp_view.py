import json

from aioredis import Redis
from fastapi import APIRouter, Depends, Query
from motor.motor_asyncio import AsyncIOMotorDatabase
from sqlalchemy.orm import Session

from common import error_code, deps
from common.error_code import ErrorBase

from common.resp import respSuccessJson, respErrorJson
from db.mongoDB import mongo_getter
from models.cmdb import SnmpTemp
from utils.tools import DictToObj
from apps.cmdb.curd.curd_snmp import curd_snmp
from apps.cmdb.curd.curd_task import CURDTask
from apps.cmdb.curd.curd_temp import curd_temp
from apps.cmdb.schemas import temp_schemas
from apps.cmdb.views import router


@router.get("/temp", summary="模板分页列表")
async def getTempList(*,
                      db: Session = Depends(deps.get_db),
                      token_data: str = Depends(deps.check_jwt_token),
                      name: str = Query(None),
                      pageNum: str = Query(1),
                      pageSize: str = Query(10),
                      ):
    # try:
    filter = []
    if name is not None:
        filter.append(SnmpTemp.name.like('%{}%'.format(name)))
    queries = [SnmpTemp]
    tempList, total, _, _ = curd_temp.get_multi(db, pageNum=int(pageNum), pageSize=int(pageSize), filters=filter,
                                                queries=queries, to_dict=False)
    list = []
    if tempList:
        for d in tempList:
            dataDict = curd_temp.model_to_dict(d)
            dataDict["check_ids"] = dataDict["mib_ids"].split(",") if dataDict["mib_ids"] else []
            list.append(dataDict)
    data = {
        'tempList': list,
        'total': total,
    }
    return respSuccessJson(data=data)
    # except Exception as e:
    #     return respErrorJson(error=error_code.ERROR_COMM)


@router.post("/temp", summary="添加模板")
async def addTemp(*,
                  db: Session = Depends(deps.get_db),
                  Mondb: AsyncIOMotorDatabase = Depends(mongo_getter),
                  token_data: str = Depends(deps.check_jwt_token),
                  redis: Redis = Depends(deps.get_redis),
                  obj: temp_schemas.AddTemp
                  ):
    if obj.name is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入模板名"))
    # 验证唯一
    isSnmpTempname = db.query(SnmpTemp).filter(SnmpTemp.name == obj.name).first()
    if isSnmpTempname is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="改模板已存在"))
    add = curd_temp.create(db, obj_in=obj)
    # 模板保存数据，创建定时任务
    if obj.is_save == 1 or obj.is_save == "1":
        task_obj = {
            "name": obj.name,
            "group": "设备",
            "job_class": 'snmp.main.SnmpTask({},"{}")'.format(add.id, obj.table_name),
            "exec_strategy": "interval",
            "expression": "* {} * * *".format(obj.interval),
            "is_active": True
        }
        task = await CURDTask(Mondb).CreateTask(redis=redis, data=DictToObj(task_obj))
        obj.job_id = str(task["_id"])
        curd_temp.update(db, _id=add.id, obj_in=obj)
    return respSuccessJson()


@router.put("/temp", summary="修改模板")
async def updateTemp(*,
                     db: Session = Depends(deps.get_db),
                     Mondb: AsyncIOMotorDatabase = Depends(mongo_getter),
                     token_data: str = Depends(deps.check_jwt_token),
                     redis: Redis = Depends(deps.get_redis),
                     obj: temp_schemas.UpdateTemp
                     ):
    if obj.id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择模板"))
    if obj.name is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入模板名"))
    # 验证唯一
    isSnmpTempname = db.query(SnmpTemp).filter(SnmpTemp.name == obj.name, SnmpTemp.id != obj.id).first()
    if isSnmpTempname is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该模板已存在"))

    # 模板保存数据，创建定时任务
    task_obj = {
        "name": obj.name,
        "group": "设备",
        "job_class": 'snmp.main.SnmpTask({},"{}")'.format(obj.id, obj.table_name),
        "exec_strategy": "interval",
        "expression": "* {} * * *".format(obj.interval),
        "is_active": True if obj.is_save == 1 or obj.is_save == "1" else False,
        "remark": None,
        "start_date": None,
        "end_date": None,
    }
    if obj.job_id:
        await CURDTask(Mondb).put_task(rd=redis, _id=obj.job_id, data=DictToObj(task_obj))
    elif task_obj["is_active"]:
        task = await CURDTask(Mondb).CreateTask(redis=redis, data=DictToObj(task_obj))
        obj.job_id = str(task["_id"])
    curd_temp.update(db, _id=obj.id, obj_in=obj)
    return respSuccessJson()


@router.delete("/temp", summary="删除模板")
async def deleteTemp(*,
                     db: Session = Depends(deps.get_db),
                     Mondb: AsyncIOMotorDatabase = Depends(mongo_getter),
                     token_data: str = Depends(deps.check_jwt_token),
                     obj: temp_schemas.DeleteTemp
                     ):
    if obj.id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="删除的数据不存在"))
    curd_temp.remove(db, _id=obj.id)

    await CURDTask(Mondb).delete_task(_id=obj.job_id)
    return respSuccessJson()


@router.post("/temp/debug", summary="调试模板")
async def debugTemp(*,
                    db: Session = Depends(deps.get_db),
                    redis: Redis = Depends(deps.get_redis),
                    # token_data: str = Depends(deps.check_jwt_token),
                    obj: temp_schemas.DebugTemp
                    ):
    if obj.id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择调试设备"))
    # try:
    res = await curd_snmp.ParseOidJson(db, redis, obj)
    if res:
        return respSuccessJson(data=res)
    else:
        return respErrorJson(error=error_code.ERROR_COMM_SNMP)
    # except:
    #     return respErrorJson(error=error_code.ERROR_COMM)


@router.get("/temp/all", summary="全部列表")
async def getTempAllList(*,
                      db: Session = Depends(deps.get_db),
                      token_data: str = Depends(deps.check_jwt_token),
                      name: str = Query(None)
                      ):
    # try:
    filter = []
    if name is not None:
        filter.append(SnmpTemp.name.like('%{}%'.format(name)))
    queries = [SnmpTemp]
    tempList = curd_temp.query(db, filters=filter,
                                                queries=queries, to_dict=False)
    list = []
    if tempList:
        for d in tempList:
            dataDict = curd_temp.model_to_dict(d)
            dataDict["check_ids"] = dataDict["mib_ids"].split(",") if dataDict["mib_ids"] else []
            list.append(dataDict)
    data = {
        'rows': list,
    }
    return respSuccessJson(data=data)