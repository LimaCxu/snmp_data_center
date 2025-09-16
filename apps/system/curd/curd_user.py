from typing import Optional

from fastapi.encoders import jsonable_encoder
from sqlalchemy import func
from sqlalchemy.orm import Session

from common.curd_base import CRUDBase
from models.post import UserPost, Post
from models.role import Role
from models.user import User, UserRole


class CURDUser(CRUDBase):
    def get_user_role(self, db: Session, user_id: int):
        """ 根据id查询用户角色权限 """
        userInfo = db.query(User).filter(User.user_id == user_id).first()
        userArr = {}
        if userInfo:
            userArr["username"] = userInfo.username
            userArr["nickname"] = userInfo.nickname
            userArr["user_id"] = userInfo.user_id
        roleList = Role.query.filter(Role.status == "0").all()
        roles = []
        if roleList:
            for r in roleList:
                dataDict = self.model_to_dict(r)
                userRole = db.query(UserRole).filter(UserRole.role_id == dataDict['role_id'],
                                                     UserRole.user_id == user_id).first()
                dataDict["flag"] = True if userRole is not None else False
                roles.append(dataDict)
        data = {
            'user': userArr,
            'roles': roles
        }
        return data

    def get_user_details(self, db: Session, user_id: int):
        """ 根据id查询用户 """
        postIds = []
        roleIds = []
        if user_id:
            # 用户岗位信息
            userPostList = db.query(Post).join(UserPost, UserPost.post_id == Post.post_id).join(User,
                                                                                                UserPost.user_id == User.user_id).filter(
                User.user_id == user_id).all()
            [postIds.append(r.post_id) for r in userPostList if userPostList is not None]
            # 用户角色信息
            userRoleList = db.query(Role).join(UserRole, UserRole.role_id == Role.role_id).join(User,
                                                                                                UserRole.user_id == User.user_id).filter(
                User.user_id == user_id).all()
            [roleIds.append(r.role_id) for r in userRoleList if userRoleList is not None]

        # 岗位列表
        postList = db.query(Post).filter(Post.status == '0').order_by(Post.post_sort).all()
        roleList = db.query(Role).filter(Role.status == '0').order_by(Role.role_sort).all()
        posts = []
        if postList:
            for p in postList:
                arr = {}
                arr['id'] = p.post_id
                arr['name'] = p.post_name
                posts.append(arr)
        roles = []
        if postList:
            for r in roleList:
                arr = {}
                arr['id'] = r.role_id
                arr['name'] = r.role_name
                roles.append(arr)
        data = {
            'posts': posts,
            'roles': roles,
            'postIds': postIds,
            'roleIds': roleIds,
        }
        return data

    def get_multi(self, db: Session, *, queries: Optional[list] = None, filters: Optional[list] = None,
                  order_bys: Optional[list] = None, to_dict: bool = True, pageNum: int = 1, pageSize: int = 10
                  ):
        """
        分页查询
        :return (data, total, offset, limit)
        """
        queries = queries or self.query_columns
        obj = db.query(*queries).filter(*filters)
        if order_bys:
            obj = obj.order_by(*order_bys)
        temp_page = ((pageNum if pageNum > 0 else 1) - 1) * pageSize
        total = db.query(func.count(self.model.user_id)).filter(*filters).scalar()
        if temp_page + pageNum > total:  # 页数超出后显示最后一页， 不需要可以注释掉
            temp_page = total - (total % pageSize)
        obj = obj.offset(temp_page).limit(pageSize)
        return [self.model_to_dict(i) for i in obj.all()] if to_dict else obj.all(), total, temp_page, pageSize

    def create(self, db: Session, *, obj_in, creator_id: int = 0):
        obj_in_data = obj_in if isinstance(obj_in, dict) else jsonable_encoder(obj_in)

        db_obj = self.model(**obj_in_data)  # type: User
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        # db.flush()
        return db_obj

    def update(self, db: Session, *, _id: int, obj_in, modifier_id: int = 0):
        """ 更新 """
        obj_in_data = obj_in if isinstance(obj_in, dict) else jsonable_encoder(obj_in)
        custom_encoder_dict_fn = lambda x: x
        update_data = jsonable_encoder(obj_in_data, custom_encoder={dict: custom_encoder_dict_fn})
        update_data = {getattr(self.model, k): v for k, v in update_data.items() if hasattr(self.model, k)}
        res = db.query(self.model).filter(self.model.user_id == _id).update(update_data)
        db.commit()
        return res

    def remove(self, db: Session, *, _id: int):
        """ 物理删除 """
        obj = db.query(self.model).filter(self.model.user_id == _id).delete()
        db.commit()
        return obj

    def removes(self, db: Session, *, _ids):
        """ 物理删除 """
        obj = db.query(self.model).filter(self.model.user_id.in_(str(_ids).split(","))).delete()
        db.commit()
        return obj


curd_user = CURDUser(User)
