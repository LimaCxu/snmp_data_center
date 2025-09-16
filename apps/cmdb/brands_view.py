from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from common import error_code, deps
from common.error_code import ErrorBase

from common.resp import respSuccessJson, respErrorJson
from models.cmdb import DeviceBrand
from apps.cmdb.curd.curd_brand import curd_brand
from apps.cmdb.schemas import brand_schemas
from apps.cmdb.views import router


@router.get("/brands", summary="品牌分页列表")
async def getBrandList(*,
                       db: Session = Depends(deps.get_db),
                       token_data: str = Depends(deps.check_jwt_token),
                       brand: str = Query(None),
                       pageNum: str = Query(1),
                       pageSize: str = Query(10),
                       ):
    # try:
    filter = []
    filter.append(DeviceBrand.parent_id == 0)
    if brand is not None:
        filter.append(DeviceBrand.brand.like('%{}%'.format(brand)))
    queries = [DeviceBrand]
    brandList, total, _, _ = curd_brand.get_multi(db, pageNum=int(pageNum), pageSize=int(pageSize), filters=filter,
                                                  queries=queries, to_dict=False)
    list = []
    if brandList:
        for p in brandList:
            arr = curd_brand.model_to_dict(p)
            arr["hasChildren"] = True
            list.append(arr)
    data = {
        'brandList': list,
        'total': total,
    }
    return respSuccessJson(data=data)
    # except Exception as e:
    #     return respErrorJson(error=error_code.ERROR_COMM)


@router.post("/brands", summary="添加品牌")
async def addBrand(*,
                   db: Session = Depends(deps.get_db),
                   token_data: str = Depends(deps.check_jwt_token),
                   obj: brand_schemas.AddBrand
                   ):
    if obj.parent_id is None:
        if obj.brand is None:
            return respErrorJson(error=ErrorBase(code=500, msg="请输入品牌"))
    else:
        if obj.model is None:
            return respErrorJson(error=ErrorBase(code=500, msg="请输入型号"))
    filter = []
    if obj.brand is not None:
        filter.append(DeviceBrand.brand == obj.brand)
    if obj.model is not None:
        filter.append(DeviceBrand.model == obj.model)
    # 验证唯一
    isHas = db.query(DeviceBrand).filter(*filter).first()

    if isHas is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该数据已存在"))
    curd_brand.create(db, obj_in=obj)
    return respSuccessJson()


@router.put("/brands", summary="修改品牌")
async def updateBrand(*,
                      db: Session = Depends(deps.get_db),
                      token_data: str = Depends(deps.check_jwt_token),
                      obj: brand_schemas.UpdateBrand
                      ):
    if obj.id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择数据"))
    if obj.parent_id is None:
        if obj.brand is None:
            return respErrorJson(error=ErrorBase(code=500, msg="请输入品牌"))
    else:
        if obj.model is None:
            return respErrorJson(error=ErrorBase(code=500, msg="请输入型号"))
    filter = []
    if obj.brand is not None:
        filter.append(DeviceBrand.brand == obj.brand)
    if obj.model is not None:
        filter.append(DeviceBrand.model == obj.model)
    # 验证唯一
    isHas = db.query(DeviceBrand).filter(*filter, DeviceBrand.id != obj.id).first()
    if isHas is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该数据已存在"))
    curd_brand.update(db, _id=obj.id, obj_in=obj)
    return respSuccessJson()


@router.delete("/brands", summary="删除品牌")
async def deletePost(*,
                     db: Session = Depends(deps.get_db),
                     token_data: str = Depends(deps.check_jwt_token),
                     obj: brand_schemas.DeleteBrand
                     ):
    if obj.id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="删除的数据不存在"))
    curd_brand.remove(db, _id=obj.id)
    return respSuccessJson()


@router.get("/brands/list", summary="查询子级品牌")
async def getBrandChildList(*,
                            db: Session = Depends(deps.get_db),
                            token_data: str = Depends(deps.check_jwt_token),
                            parent_id: str = Query(None)):
    data = curd_brand.BrandsList(db, parent_id=parent_id)
    return respSuccessJson(data=data)
