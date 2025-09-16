from typing import Optional

from fastapi.encoders import jsonable_encoder
from sqlalchemy import func
from sqlalchemy.orm import Session

from common.curd_base import CRUDBase
from models.cmdb import DeviceBrand

custom_encoder_dict_fn = lambda x: x


class CURDBrand(CRUDBase):
    def BrandsList(self, db: Session, parent_id: int = 0):
        filter = []
        if parent_id is not None:
            filter.append(DeviceBrand.parent_id == parent_id)
        else:
            filter.append(DeviceBrand.parent_id == 0)
        brandsList = db.query(self.model).filter(*filter).all()
        list = []
        if brandsList:
            for p in brandsList:
                arr = self.model_to_dict(p)
                arr["hasChildren"] = False
                list.append(arr)
        data = {
            'brandList': list,
        }
        return data

    def create(self, db: Session, *, obj_in, creator_id: int = 0):
        """ 创建 """
        obj_in_data = jsonable_encoder(obj_in, custom_encoder={dict: custom_encoder_dict_fn})
        db_obj = self.model(**obj_in_data)  # type: DeviceBrand
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(self, db: Session, *, _id: int, obj_in,
               modifier_id: int = 0):
        """ 更新 """
        update_data = jsonable_encoder(obj_in, custom_encoder={dict: custom_encoder_dict_fn})
        update_data = {getattr(self.model, k): v for k, v in update_data.items() if hasattr(self.model, k)}
        obj = db.query(self.model).filter(self.model.id == _id).update(update_data)
        db.commit()
        return obj


curd_brand = CURDBrand(DeviceBrand)
