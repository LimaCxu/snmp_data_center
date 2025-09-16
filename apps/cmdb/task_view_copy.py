from aioredis import Redis
from fastapi import Depends, Query
from motor.motor_asyncio import AsyncIOMotorDatabase
from sqlalchemy.orm import Session
from common import error_code, deps
from common.error_code import ErrorBase

from common.resp import respSuccessJson, respErrorJson
from db.mongoDB import mongo_getter
from db.rabbit_mq import rabbitMQ_con
from utils.tools import DictToObj
from apps.cmdb.curd.curd_task import CURDTask, TaskRecordDal
from apps.cmdb.curd.curd_temp import curd_temp
from apps.cmdb.schemas import task_schemas
from apps.cmdb.views import router


@router.get("/task", summary="定时任务列表")
async def listCronTask(*,
                       db: AsyncIOMotorDatabase = Depends(mongo_getter),
                       name: str = Query(None),
                       group: str = Query(None),
                       pageNum: str = Query(1),
                       pageSize: str = Query(10),
                       token_data: str = Depends(deps.check_jwt_token),
                       ):
    data = {
        "name": name,
        "group": group,
    }
    datas, count = await CURDTask(db).get_tasks(page=int(pageNum), limit=int(pageSize), **data)
    list = {
        'list': datas,
        'total': count,
    }
    return respSuccessJson(data=list)


@router.put("/task", summary="修改定时任务")
async def updateCronTask(*,
                         db: AsyncIOMotorDatabase = Depends(mongo_getter),
                         mydb: Session = Depends(deps.get_db),
                         rabbitMQ: rabbitMQ_con= Depends(deps.get_rabbit),
                         obj: task_schemas.UpdateTaskParams,
                         token_data: str = Depends(deps.check_jwt_token),
                         ):
    await CURDTask(db).put_task(rabbitMQ=rabbitMQ, _id=obj.str_id, data=obj)
    curd_temp.updateTask(mydb, job_id=obj.str_id, obj_in=DictToObj({"is_save": 1 if obj.is_active else 0}))
    return respSuccessJson(data={})


@router.post("/task", summary="添加定时任务")
async def addCronTask(*,
                      db: AsyncIOMotorDatabase = Depends(mongo_getter),
                      rabbitMQ: rabbitMQ_con= Depends(deps.get_rabbit),
                      obj: task_schemas.AddTaskParams,
                      token_data: str = Depends(deps.check_jwt_token),
                      ):
    await CURDTask(db).CreateTask(rabbitMQ=rabbitMQ, data=obj)
    return respSuccessJson(data={})


@router.delete("/task", summary="删除定时任务")
async def delCronTask(*,
                      db: AsyncIOMotorDatabase = Depends(mongo_getter),
                      mydb: Session = Depends(deps.get_db),
                      obj: task_schemas.delTaskParams,
                      token_data: str = Depends(deps.check_jwt_token),
                      ):

    curd_temp.updateTask(mydb, job_id=obj.str_id, obj_in=DictToObj({"is_save": "0", "job_id": None}))
    await CURDTask(db).delete_task(_id=obj.str_id)
    return respSuccessJson(data={})


@router.patch("/task", summary="修改定时任务状态")
async def setCronTask(*,
                      db: AsyncIOMotorDatabase = Depends(mongo_getter),
                      rabbitMQ: rabbitMQ_con= Depends(deps.get_rabbit),
                      obj: task_schemas.SetTaskParams,
                      token_data: str = Depends(deps.check_jwt_token),
                      ):
    await CURDTask(db).set_task(rabbitMQ=rabbitMQ, _id=obj.str_id, data=obj)
    return respSuccessJson(data={})


@router.post("/task_once", summary="执行一次定时任务")
async def onceCronTask(*,
                       db: AsyncIOMotorDatabase = Depends(mongo_getter),
                       rabbitMQ: rabbitMQ_con= Depends(deps.get_rabbit),
                       obj: task_schemas.SetTaskParams,
                       token_data: str = Depends(deps.check_jwt_token),
                       ):
    await CURDTask(db).run_once_task(rabbitMQ, obj.str_id)
    return respSuccessJson(data={})


@router.get("/task/records", summary="任务调度日志列表")
async def get_task_records(*,
                           name: str = Query(None),
                           group: str = Query(None),
                           job_id: str = Query(None),
                           pageNum: str = Query(1),
                           pageSize: str = Query(10),
                           db: AsyncIOMotorDatabase = Depends(mongo_getter),
                           token_data: str = Depends(deps.check_jwt_token),
                           ):
    data = {
        "name": name,
        "group": group,
        "job_id": job_id
    }
    count = await TaskRecordDal(db).get_count(**data)
    datas = await TaskRecordDal(db).get_datas(page=int(pageNum), limit=int(pageSize), **data)
    data = {
        "list": datas,
        "total": count
    }
    return respSuccessJson(data=data)
