from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from common import error_code, deps
from common.error_code import ErrorBase

from common.resp import respSuccessJson, respErrorJson
from models.dept import Dept
from apps.system.curd.curd_dept import curd_dept
from apps.system.schemas import dept_schemas
from apps.system.views import router


@router.get("/dept", summary="查询单位数据")
async def getDictList(*,
                      db: Session = Depends(deps.get_db),
                      token_data: str = Depends(deps.check_jwt_token),
                      dept_name: str = Query(None),
                      status: str = Query(None)
                      ):
    try:
        filter = []
        if dept_name is not None:
            filter.append(Dept.dept_name.like('%{}%'.format(dept_name)))
        if status is not None:
            filter.append(Dept.status == status)
        queries = [Dept]
        deptList = curd_dept.query(db, filters=filter, queries=queries)

        data = {
            'deptList': deptList,
        }
        return respSuccessJson(data=data)
    except Exception as e:
        return respErrorJson(error=error_code.ERROR_COMM)


@router.post("/dept", summary="添加单位数据")
async def addDict(*,
                  db: Session = Depends(deps.get_db),
                  token_data: str = Depends(deps.check_jwt_token),
                  obj: dept_schemas.AddDept
                  ):
    if obj.parent_id is None or obj.parent_id == '':
        obj.parent_id = 0
    if obj.dept_name is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入完整信息"))
    # 验证名称唯一
    isDeptname = db.query(Dept).filter(Dept.dept_name == obj.dept_name).first()
    if isDeptname is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该单位已存在"))
    if obj.code:
        isDeptcode = db.query(Dept).filter(Dept.code == obj.code).first()
        if isDeptcode is not None:
            return respErrorJson(error=ErrorBase(code=500, msg="该单位已存在"))
    curd_dept.create(db, obj_in=obj)
    return respSuccessJson()


@router.put("/dept", summary="修改单位数据")
async def updateDict(*,
                     db: Session = Depends(deps.get_db),
                     token_data: str = Depends(deps.check_jwt_token),
                     obj: dept_schemas.UpdateDept
                     ):
    if obj.dept_name is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入完整信息"))
    # 验证名称唯一
    isDeptname = db.query(Dept).filter(Dept.dept_name == obj.dept_name, Dept.dept_id != obj.dept_id).first()
    if isDeptname is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该单位已存在"))
    # 验证名称唯一
    isDeptcode = db.query(Dept).filter(Dept.code == obj.code, Dept.dept_id != obj.dept_id).first()
    if isDeptcode is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该单位已存在"))

    curd_dept.update(db, _id=obj.dept_id, obj_in=obj)
    return respSuccessJson()


@router.delete("/dept", summary="删除单位数据")
async def deleteDict(*,
                     db: Session = Depends(deps.get_db),
                     token_data: str = Depends(deps.check_jwt_token),
                     obj: dept_schemas.DeleteDept
                     ):
    if obj.id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="删除的数据不存在"))
    curd_dept.removes(db, _ids=obj.id)
    return respSuccessJson()


@router.get("/dept/exclude", summary="排除单位节点数据")
async def deptExclude(*,
                      db: Session = Depends(deps.get_db),
                      token_data: str = Depends(deps.check_jwt_token),
                      dept_id: str = Query(None)
                      ):
    if dept_id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择单位"))
    data = curd_dept.getDeptExclude(db, dept_id=dept_id)
    return respSuccessJson(data=data)


@router.get("/dept/treeselect", summary="单位树形结构")
async def deptTree(*,
                   db: Session = Depends(deps.get_db),
                   token_data: str = Depends(deps.check_jwt_token),
                   ):
    data = curd_dept.getDeptTree(db)
    return respSuccessJson(data=data)


@router.get("/dept/getDeptToId", summary="根据id查询单位")
async def deptById(*,
                   db: Session = Depends(deps.get_db),
                   token_data: str = Depends(deps.check_jwt_token),
                   dept_id: str = Query(None)
                   ):
    if dept_id is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请选择单位"))
    data = curd_dept.getDeptByID(db)
    return respSuccessJson(data=data)
