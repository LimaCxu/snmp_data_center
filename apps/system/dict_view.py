from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from common import error_code, deps
from common.error_code import ErrorBase

from common.resp import respSuccessJson, respErrorJson
from models.dict import DictData, DictType
from apps.system.curd.curd_dict import curd_dict, curd_dict_type
from apps.system.schemas import dict_schemas
from apps.system.views import router


@router.get("/dict/data", summary="查询字典数据")
async def getDictList(*,
                      db: Session = Depends(deps.get_db),
                      token_data: str = Depends(deps.check_jwt_token),
                      dict_label: str = Query(None),
                      dict_type: str = Query(None),
                      status: str = Query(None),
                      pageNum: str = Query(1),
                      pageSize: str = Query(10),
                      ):
    try:
        filter = []
        if dict_type is not None:
            filter.append(DictData.dict_type.like('%{}%'.format(dict_type)))
        if dict_label is not None:
            filter.append(DictData.dict_label.like('%{}%'.format(dict_label)))
        if status is not None:
            filter.append(DictData.status == status)
        queries = [DictData]
        dictList,total,_,_ = curd_dict.get_multi(db, pageNum=int(pageNum), pageSize=int(pageSize), filters=filter,
                                       queries=queries)

        data = {
            'dictList': dictList,
            'total': total,
        }
        return respSuccessJson(data=data)
    except Exception as e:
        return respErrorJson(error=error_code.ERROR_COMM)


@router.post("/dict/data", summary="添加字典数据")
async def addDict(*,
                  db: Session = Depends(deps.get_db),
                  token_data: str = Depends(deps.check_jwt_token),
                  obj: dict_schemas.AddDict
                  ):
    if obj.dict_label is None or obj.dict_value is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入完整字典信息"))

    # 验证名称唯一
    isDictLabel = db.query(DictData).filter(DictData.dict_label == obj.dict_label,
                                        DictData.dict_type == obj.dict_type).first()
    if isDictLabel is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该数据已存在"))
    curd_dict.create(db, obj_in=obj)
    return respSuccessJson()


@router.put("/dict/data", summary="修改字典数据")
async def updateDict(*,
                     db: Session = Depends(deps.get_db),
                     token_data: str = Depends(deps.check_jwt_token),
                     obj: dict_schemas.UpdateDict
                     ):
    if obj.dict_label is None or obj.dict_value is None or obj.dict_code is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入完整字典信息"))
    # 验证名称唯一
    isDictLabel = db.query(DictData).filter(DictData.dict_label == obj.dict_label,
                                        DictData.dict_type == obj.dict_type,
                                        DictData.dict_code != obj.dict_code).first()
    if isDictLabel is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该数据已存在"))

    curd_dict.update(db, _id=obj.dict_code, obj_in=obj)
    return respSuccessJson()


@router.delete("/dict/data", summary="删除字典数据")
async def deleteDict(*,
                     db: Session = Depends(deps.get_db),
                     token_data: str = Depends(deps.check_jwt_token),
                     obj: dict_schemas.DeleteDict
                     ):
    if obj.dictCodes is None:
        return respErrorJson(error=ErrorBase(code=500, msg="删除的数据不存在"))
    curd_dict.removes(db, _ids=obj.dictCodes)
    return respSuccessJson()


@router.get("/dict/data/type", summary="根据类型获取字典数据")
async def dictDataInfo(*,
                       db: Session = Depends(deps.get_db),
                       token_data: str = Depends(deps.check_jwt_token),
                       type: str = Query(None)
                       ):
    if type is None:
        return respErrorJson(error=ErrorBase(code=500, msg="查询数据不存在"))
    data = curd_dict.getDictInfo(db, type=type)
    return respSuccessJson(data=data)


"""
字典类型管理
"""


@router.get("/dict/type", summary="查询字典类型数据")
async def getDictListType(*,
                          db: Session = Depends(deps.get_db),
                          token_data: str = Depends(deps.check_jwt_token),
                          dict_label: str = Query(None),
                          dict_type: str = Query(None),
                          status: str = Query(None),
                          pageNum: str = Query(1),
                          pageSize: str = Query(10),
                          ):
    try:
        filter = []
        if dict_type is not None:
            filter.append(DictType.dict_type.like('%{}%'.format(dict_type)))
        if dict_label is not None:
            filter.append(DictType.dict_label.like('%{}%'.format(dict_label)))
        if status is not None:
            filter.append(DictType.status == status)
        queries = [DictType]
        dictList, total, _, _ = curd_dict_type.get_multi(db, pageNum=int(pageNum), pageSize=int(pageSize),
                                                         filters=filter, queries=queries)
        data = {
            'dictList': dictList,
            'total': total,
        }
        return respSuccessJson(data=data)
    except Exception as e:
        return respErrorJson(error=error_code.ERROR_COMM)


@router.post("/dict/type", summary="添加字典类型数据")
async def addDictType(*,
                      db: Session = Depends(deps.get_db),
                      token_data: str = Depends(deps.check_jwt_token),
                      obj: dict_schemas.AddDictType
                      ):
    if obj.dict_name is None or obj.dict_type is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入完整字典信息"))

    # 验证名称唯一
    isDictLabel = db.query(DictType).filter(DictType.dict_name == obj.dict_name).first()
    if isDictLabel is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该数据已存在"))
    curd_dict_type.create(db, obj_in=obj)
    return respSuccessJson()


@router.put("/dict/type", summary="修改字典类型数据")
async def updateDictType(*,
                         db: Session = Depends(deps.get_db),
                         token_data: str = Depends(deps.check_jwt_token),
                         obj: dict_schemas.updateDictType
                         ):
    if obj.dict_id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择字典"))
    if obj.dict_name is None or obj.dict_type is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入完整字典信息"))
    # 验证名称唯一
    isDictLabel = db.query(DictType).filter(DictType.dict_name == obj.dict_name,
                                            DictType.dict_id != obj.dict_id).first()
    if isDictLabel is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该数据已存在"))

    curd_dict_type.update(db, _id=obj.dict_id, obj_in=obj)
    return respSuccessJson()


@router.delete("/dict/type", summary="删除字典类型数据")
async def deleteDictType(*,
                         db: Session = Depends(deps.get_db),
                         token_data: str = Depends(deps.check_jwt_token),
                         obj: dict_schemas.DeleteDictType
                         ):
    if obj.dictIds is None:
        return respErrorJson(error=ErrorBase(code=500, msg="删除的数据不存在"))
    curd_dict_type.removes(db, _ids=obj.dictIds)
    return respSuccessJson()


@router.get("/dict/typeInfo", summary="根据类型id获取字典信息")
async def getDictTypeByID(*,
                         db: Session = Depends(deps.get_db),
                         token_data: str = Depends(deps.check_jwt_token),
                         dict_id: str = Query(None)
                         ):
    if dict_id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择字典类型"))
    data = curd_dict_type.getDictByID(db, dict_id=dict_id)
    return respSuccessJson(data=data)
