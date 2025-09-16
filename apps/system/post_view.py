from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from common import error_code, deps
from common.error_code import ErrorBase

from common.resp import respSuccessJson, respErrorJson
from models.post import Post
from apps.system.curd.curd_post import curd_post
from apps.system.schemas import post_schemas
from apps.system.views import router


@router.get("/post", summary="查询岗位数据")
async def getPostList(*,
                      db: Session = Depends(deps.get_db),
                      token_data: str = Depends(deps.check_jwt_token),
                      post_code: str = Query(None),
                      post_name: str = Query(None),
                      status: str = Query(None),
                      pageNum: str = Query(1),
                      pageSize: str = Query(10),
                      ):
    try:
        filter = []
        if post_code is not None:
            filter.append(Post.dict_type.like('%{}%'.format(post_code)))
        if post_name is not None:
            filter.append(Post.dict_label.like('%{}%'.format(post_name)))
        if status is not None:
            filter.append(Post.status == status)
        queries = [Post]
        postList, total, _, _ = curd_post.get_multi(db, pageNum=int(pageNum), pageSize=int(pageSize), filters=filter,
                                                    queries=queries)

        data = {
            'postList': postList,
            'total': total,
        }
        return respSuccessJson(data=data)
    except Exception as e:
        return respErrorJson(error=error_code.ERROR_COMM)


@router.post("/post", summary="添加岗位数据")
async def addPost(*,
                  db: Session = Depends(deps.get_db),
                  token_data: str = Depends(deps.check_jwt_token),
                  obj: post_schemas.AddPost
                  ):
    if obj.post_name is None or obj.post_code is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入完整信息"))
    isPostname = db.query(Post).filter(Post.post_name == obj.post_name).first()
    if isPostname is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该岗位已存在"))
    curd_post.create(db, obj_in=obj)
    return respSuccessJson()


@router.put("/post", summary="修改岗位数据")
async def updatePost(*,
                     db: Session = Depends(deps.get_db),
                     token_data: str = Depends(deps.check_jwt_token),
                     obj: post_schemas.UpdatePost
                     ):
    if obj.post_name is None or obj.post_code is None:
        return respErrorJson(error=ErrorBase(code=500, msg="请输入完整信息"))
    # 验证名称唯一
    isDeptname = db.query(Post).filter(Post.post_name == obj.post_name, Post.post_id != obj.post_id).first()
    if isDeptname is not None:
        return respErrorJson(error=ErrorBase(code=500, msg="该岗位已存在"))

    curd_post.update(db, _id=obj.post_id, obj_in=obj)
    return respSuccessJson()


@router.delete("/post", summary="删除岗位数据")
async def deletePost(*,
                     db: Session = Depends(deps.get_db),
                     token_data: str = Depends(deps.check_jwt_token),
                     obj: post_schemas.DeletePost
                     ):
    if obj.postIds is None:
        return respErrorJson(error=ErrorBase(code=500, msg="删除的数据不存在"))
    curd_post.removes(db, _ids=obj.postIds)
    return respSuccessJson()
