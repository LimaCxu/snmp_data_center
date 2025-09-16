from typing import Optional

from fastapi.encoders import jsonable_encoder
from sqlalchemy import func
from sqlalchemy.orm import Session

from common.curd_base import CRUDBase
from config import constants
from models.dept import Dept
from models.role import Role, RoleDept
from models.user import User, UserRole
from .curd_dept import curd_dept
from aioredis import Redis


class CURDRole(CRUDBase):
    def get_multi(self, db: Session, *, queries: Optional[list] = None, filters: Optional[list] = None,
                  order_bys: Optional[list] = None, to_dict: bool = True, pageNum: int = 1, pageSize: int = 25
                  ):

        filters = (filters or [])
        queries = queries
        obj = db.query(*queries).filter(*filters)
        if order_bys:
            obj = obj.order_by(*order_bys)
        temp_page = ((pageNum if pageNum > 0 else 1) - 1) * pageSize
        total = db.query(func.count(Role.role_id)).filter(*filters).scalar()
        if temp_page + pageSize > total:  # 页数超出后显示最后一页， 不需要可以注释掉
            temp_page = total - (total % pageSize)

        obj = obj.offset(temp_page).limit(pageSize)
        return [curd_role.model_to_dict(i) for i in obj.all()] if to_dict else obj.all(), total, temp_page, pageSize

    def get_multi1(self, db: Session, *, queries: Optional[list] = None, filters: Optional[list] = None,
                   order_bys: Optional[list] = None, to_dict: bool = True, pageNum: int = 1, pageSize: int = 25
                   ):

        filters = (filters or [])
        queries = queries
        obj = db.query(*queries).join(UserRole, UserRole.user_id == User.user_id).filter(*filters)
        if order_bys:
            obj = obj.order_by(*order_bys)
        temp_page = ((pageNum if pageNum > 0 else 1) - 1) * pageSize
        total = obj.count()
        if temp_page + pageSize > total:  # 页数超出后显示最后一页， 不需要可以注释掉
            temp_page = total - (total % pageSize)
        obj = obj.offset(temp_page).limit(pageSize)
        return [curd_role.model_to_dict(i) for i in obj.all()] if to_dict else obj.all(), total, temp_page, pageSize

    def getUsername(self, db: Session, user_id: id):
        """根据id获取角色名"""
        userInfo = db.query(User).get(user_id)
        username = userInfo.username if userInfo else None
        return username

    def get_role_dept(self, db: Session, role_id: int):
        """ 获取角色部门权限 """
        deptList = db.query(Dept).filter(Dept.status == "0").order_by(Dept.order_num).all()
        list = curd_dept.treeselect_dept(deptList)
        # 选中部门id
        roleDept = db.query(RoleDept).filter(RoleDept.role_id == role_id).all()
        checkedKeys = []
        [checkedKeys.append(r.dept_id) for r in roleDept if roleDept is not None]
        data = {
            'deptList': list,
            'checkedKeys': checkedKeys,
        }
        return data

    def clearRoles(self, db: Session, redis: Redis, role_id: int):
        # 删除拥有该角色的缓存信息
        userRole = db.query(UserRole).filter(UserRole.role_id == role_id).all()
        if userRole:
            for u in userRole:
                user_id = u.user_id if u.user_id else None
                if user_id:
                    uname = self.getUsername(user_id)
                    redis.delete(constants.REDIS_KEY_USER_ROLE_CACHE + uname)
                    redis.delete(constants.REDIS_KEY_USER_ROUTER_CACHE + uname)
                    redis.delete(constants.REDIS_KEY_USER_PERMISSIONS_CACHE + uname)
                    redis.delete(constants.REDIS_KEY_USER_DEPT_CACHE + uname)

    def clearRolesUser(self, redis: Redis, uname: str):
        redis.delete(constants.REDIS_KEY_USER_ROLE_CACHE + uname)
        redis.delete(constants.REDIS_KEY_USER_ROUTER_CACHE + uname)
        redis.delete(constants.REDIS_KEY_USER_PERMISSIONS_CACHE + uname)
        redis.delete(constants.REDIS_KEY_USER_DEPT_CACHE + uname)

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
        res = db.query(self.model).filter(self.model.role_id == _id).update(update_data)
        db.commit()
        return res


curd_role = CURDRole(Role)
