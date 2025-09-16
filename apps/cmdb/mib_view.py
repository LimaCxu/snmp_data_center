from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from common import error_code, deps
from common.error_code import ErrorBase

from common.resp import respSuccessJson, respErrorJson
from models.cmdb import SnmpMib
from apps.cmdb.curd.curd_mib import curd_mib
from apps.cmdb.schemas import mib_schemas
from apps.cmdb.views import router


@router.get("/mib", summary="MIB列表")
async def getMibList(*,
                     db: Session = Depends(deps.get_db),
                     token_data: str = Depends(deps.check_jwt_token),
                     name: str = Query(None)
                     ):
    # try:
    filter = []
    if name is not None:
        filter.append(SnmpMib.name.like('%{}%'.format(name)))
    queries = [SnmpMib]
    mibList = curd_mib.query(db, filters=filter, queries=queries, to_dict=False)
    list = []
    if mibList:
        for d in mibList:
            dataDict = curd_mib.model_to_dict(d)
            dataDict["children"] = []
            list.append(dataDict)
    data = {
        'mibList': list
    }
    return respSuccessJson(data=data)
    # except Exception as e:
    #     return respErrorJson(error=error_code.ERROR_COMM)


@router.post("/mib", summary="添加MIB")
async def addMib(*,
                 db: Session = Depends(deps.get_db),
                 token_data: str = Depends(deps.check_jwt_token),
                 obj: mib_schemas.AddMib
                 ):
    if obj.name is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入名称"))
    if obj.parent_id is None or obj.parent_id == '':
        obj.parent_id = 0
    if obj.name is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入模板名"))
    # 验证唯一
    isSnmpMibname = db.query(SnmpMib).filter(SnmpMib.name == obj.name).first()
    if isSnmpMibname is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="改MIB已存在"))
    curd_mib.create(db, obj_in=obj)
    return respSuccessJson()


@router.put("/mib", summary="修改模板")
async def updateMib(*,
                    db: Session = Depends(deps.get_db),
                    token_data: str = Depends(deps.check_jwt_token),
                    obj: mib_schemas.UpdateMib
                    ):
    if obj.id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择数据"))
    if obj.name is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入名称"))
    if obj.parent_id is None or obj.parent_id == '':
        obj.parent_id = 0
    # 验证唯一
    isSnmpMibname = db.query(SnmpMib).filter(SnmpMib.name == obj.name, SnmpMib.id != obj.id).first()
    if isSnmpMibname is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该MIB已存在"))
    curd_mib.update(db, _id=obj.id, obj_in=obj)
    return respSuccessJson()


@router.delete("/mib", summary="删除模板")
async def deleteMib(*,
                    db: Session = Depends(deps.get_db),
                    token_data: str = Depends(deps.check_jwt_token),
                    obj: mib_schemas.DeleteMib
                    ):
    if obj.id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="删除的数据不存在"))
    curd_mib.remove(db, _id=obj.id)
    return respSuccessJson()


@router.get("/mib/tree", summary="MIB树形结构")
async def getMibTree(*,
                     db: Session = Depends(deps.get_db),
                     token_data: str = Depends(deps.check_jwt_token),
                     ):
    data = curd_mib.MibTree(db)
    return respSuccessJson(data=data)


@router.get("/mib/exclude", summary="MIB排除节点")
async def getMibTreeEx(*,
                       db: Session = Depends(deps.get_db),
                       token_data: str = Depends(deps.check_jwt_token),
                       id: str = Query(None)
                       ):
    if id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择数据"))
    data = curd_mib.MibListEx(db, id=id)
    return respSuccessJson(data=data)
