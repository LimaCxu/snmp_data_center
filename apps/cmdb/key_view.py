from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from common import error_code, deps
from common.error_code import ErrorBase

from common.resp import respSuccessJson, respErrorJson
from models.cmdb import SnmpKey, Device
from apps.cmdb.curd.curd_key import curd_key
from apps.cmdb.schemas import key_schemas
from apps.cmdb.views import router


@router.get("/key", summary="凭证分页列表")
async def getKeyList(*,
                     db: Session = Depends(deps.get_db),
                     token_data: str = Depends(deps.check_jwt_token),
                     type: str = Query(None),
                     name: str = Query(None),
                     agreement: str = Query(None),
                     pageNum: str = Query(1),
                     pageSize: str = Query(10),
                     ):
    total = 0
    queries = [SnmpKey]
    order_bys = [SnmpKey.id.desc()]
    if type == 0 or type == "0":
        filter = []
        if name is not None:
            filter.append(SnmpKey.name.like('%{}%'.format(name)))
        if agreement is not None:
            filter.append(SnmpKey.agreement.like('%{}%'.format(agreement)))

        keyList, total, _, _ = curd_key.get_multi(db, pageNum=int(pageNum), pageSize=int(pageSize), filters=filter,
                                                  queries=queries, order_bys=order_bys)
    else:
        keyList = curd_key.query(db, queries=queries, order_bys=order_bys,filters=[])
    data = {
        'keyList': keyList,
        'total': total,
    }
    return respSuccessJson(data=data)
    # except Exception as e:
    #     return respErrorJson(error=error_code.ERROR_COMM)


@router.post("/key", summary="添加凭证")
async def addBKey(*,
                  db: Session = Depends(deps.get_db),
                  token_data: str = Depends(deps.check_jwt_token),
                  obj: key_schemas.AddKey
                  ):
    if obj.name is None or obj.agreement is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入完整信息"))
    # 验证名称唯一
    isKeyName = db.query(SnmpKey).filter(SnmpKey.name == obj.name).first()
    if isKeyName is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该凭证已存在"))
    curd_key.create(db, obj_in=obj)
    return respSuccessJson()


@router.put("/key", summary="修改凭证")
async def updateBKey(*,
                     db: Session = Depends(deps.get_db),
                     token_data: str = Depends(deps.check_jwt_token),
                     obj: key_schemas.UpdateKey
                     ):
    if obj.id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择模板"))
    if obj.name is None or obj.agreement is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入完整信息"))
    # 验证唯一
    isSnmpTempname = db.query(SnmpKey).filter(SnmpKey.name == obj.name, SnmpKey.id != obj.id).first()
    if isSnmpTempname is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该凭证已存在"))
    curd_key.update(db, _id=obj.id, obj_in=obj)
    return respSuccessJson()


@router.delete("/key", summary="删除凭证")
async def deleteKey(*,
                    db: Session = Depends(deps.get_db),
                    token_data: str = Depends(deps.check_jwt_token),
                    obj: key_schemas.DeleteKey
                    ):
    if obj.keyIds is None:
        return respErrorJson(error=ErrorBase(code=500, msg="删除的数据不存在"))

    device = db.query(Device).filter(Device.key_id == obj.keyIds).first()
    if device:
        return respErrorJson(error=ErrorBase(code=500, msg="存在关联设备，无法删除！"))
    else:
        curd_key.remove(db, _id=obj.keyIds)
        return respSuccessJson()
