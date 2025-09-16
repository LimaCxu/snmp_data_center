from typing import List, Optional

from fastapi.encoders import jsonable_encoder
from sqlalchemy import asc, func
from sqlalchemy.orm import Session

from models.dict import DictData, DictType
from common.curd_base import CRUDBase


class CURDDict(CRUDBase):
    def get_multi(self, db: Session, *, queries: Optional[list] = None, filters: Optional[list] = None,
                  order_bys: Optional[list] = None, to_dict: bool = True, pageNum: int = 1, pageSize: int = 10
                  ):
        """
        分页查询
        :return (data, total, offset, limit)
        """
        # filters = (filters or []) + [self.model.is_deleted == 0]
        queries = queries or self.query_columns
        obj = db.query(*queries).filter(*filters)
        if order_bys:
            obj = obj.order_by(*order_bys)
        temp_page = ((pageNum if pageNum > 0 else 1) - 1) * pageSize
        total = db.query(func.count(self.model.dict_code)).filter(*filters).scalar()
        if temp_page + pageNum > total:   # 页数超出后显示最后一页， 不需要可以注释掉
            temp_page = total - (total % pageSize)
        obj = obj.offset(temp_page).limit(pageSize)
        return [self.model_to_dict(i) for i in obj.all()] if to_dict else obj.all(), total, temp_page, pageSize

    def getDictInfo(self, db: Session, type: str):
        """ 获取字典数据 """
        filter = []
        filter.append(DictData.dict_type == type)
        filter.append(DictData.status == '0')
        order_bys = [asc(self.model.dict_sort)]
        dictData = self.query(db, filters=filter, order_bys=order_bys,to_dict=False)
        list = []
        if dictData:
            for d in dictData:
                arr = {}
                arr["cssClass"] = d.css_class
                arr["dictCode"] = d.dict_code
                arr["dictLabel"] = d.dict_label
                arr["dictSort"] = d.dict_sort
                arr["dictType"] = d.dict_type
                arr["dictValue"] = d.dict_value
                arr["listClass"] = d.list_class
                arr["remark"] = d.remark
                list.append(arr)
        data = {
            'dictData': list,
        }
        return data

    def create(self, db: Session, *, obj_in, creator_id: int = 0):
        obj_in_data = obj_in if isinstance(obj_in, dict) else jsonable_encoder(obj_in)

        db_obj = self.model(**obj_in_data)  # type: DictData
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(self, db: Session, *, _id: int, obj_in, modifier_id: int = 0):
        """ 更新 """
        obj_in_data = obj_in if isinstance(obj_in, dict) else jsonable_encoder(obj_in)
        custom_encoder_dict_fn = lambda x: x
        update_data = jsonable_encoder(obj_in_data, custom_encoder={dict: custom_encoder_dict_fn})
        update_data = {getattr(self.model, k): v for k, v in update_data.items() if hasattr(self.model, k)}
        res = db.query(self.model).filter(self.model.dict_code == _id).update(update_data)
        db.commit()
        return res

    def remove(self, db: Session, *, _id: int):
        """ 物理删除 """
        obj = db.query(self.model).filter(self.model.dict_code == _id).delete()
        db.commit()
        return obj

    def removes(self, db: Session, *, _ids):
        """ 物理删除 """
        obj = db.query(self.model).filter(self.model.dict_code.in_(str(_ids).split(","))).delete()
        db.commit()
        return obj

class CURDDictType(CRUDBase):
    def get_multi(self, db: Session, *, queries: Optional[list] = None, filters: Optional[list] = None,
                  order_bys: Optional[list] = None, to_dict: bool = True, pageNum: int = 1, pageSize: int = 10
                  ):
        """
        分页查询
        :return (data, total, offset, limit)
        """
        # filters = (filters or []) + [self.model.is_deleted == 0]
        queries = queries or self.query_columns
        obj = db.query(*queries).filter(*filters)
        if order_bys:
            obj = obj.order_by(*order_bys)
        temp_page = ((pageNum if pageNum > 0 else 1) - 1) * pageSize
        total = db.query(func.count(self.model.dict_id)).filter(*filters).scalar()
        if temp_page + pageNum > total:   # 页数超出后显示最后一页， 不需要可以注释掉
            temp_page = total - (total % pageSize)
        obj = obj.offset(temp_page).limit(pageSize)
        return [self.model_to_dict(i) for i in obj.all()] if to_dict else obj.all(), total, temp_page, pageSize

    def getDictByID(self, db: Session, dict_id: str):
        """ 根据id获取字典类型 """
        row = db.query(self.model).filter(self.model.dict_id == dict_id).first()
        dictInfo = self.model_to_dict(row)
        data = {
            'dictType': dictInfo,
        }
        return data

    def create(self, db: Session, *, obj_in, creator_id: int = 0):
        obj_in_data = obj_in if isinstance(obj_in, dict) else jsonable_encoder(obj_in)
        db_obj = self.model(**obj_in_data)  # type: DictType
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(self, db: Session, *, _id: int, obj_in, modifier_id: int = 0):
        """ 更新 """
        obj_in_data = obj_in if isinstance(obj_in, dict) else jsonable_encoder(obj_in)
        custom_encoder_dict_fn = lambda x: x
        update_data = jsonable_encoder(obj_in_data, custom_encoder={dict: custom_encoder_dict_fn})
        update_data = {getattr(self.model, k): v for k, v in update_data.items() if hasattr(self.model, k)}
        res = db.query(self.model).filter(self.model.dict_id == _id).update(update_data)
        db.commit()
        return res

    def remove(self, db: Session, *, _id: int):
        """ 物理删除 """
        obj = db.query(self.model).filter(self.model.dict_id == _id).delete()
        db.commit()
        return obj

    def removes(self, db: Session, *, _ids):
        """ 物理删除 """
        obj = db.query(self.model).filter(self.model.dict_id.in_(str(_ids).split(","))).delete()
        db.commit()
        return obj


curd_dict = CURDDict(DictData)
curd_dict_type = CURDDictType(DictType)
