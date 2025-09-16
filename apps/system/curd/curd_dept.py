from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session

from models.dept import Dept
from common.curd_base import CRUDBase


class CURDDept(CRUDBase):
    def getDeptExclude(self, db: Session, dept_id: int):
        """ 单位列表-排除节点 """
        deptList = db.query(self.model).query.filter(Dept.status == "0", Dept.dept_id != dept_id).order_by(
            Dept.order_num).all()
        list = []
        if deptList:
            for d in deptList:
                dataDict = self.model_to_dict(d)
                dataDict["create_time"] = str(dataDict["create_time"])
                dataDict["children"] = []
                list.append(dataDict)
        data = {
            'deptList': list
        }
        return data

    def getDeptByID(self, db: Session, dept_id: int):
        """ 通过id获取单位信息 """
        deptList = db.query(self.model).get(dept_id)
        data = {
            'deptInfo': self.model_to_dict(deptList)
        }
        return data

    def getDeptTree(self, db: Session):
        """ 单位树形结构 """
        deptList = db.query(self.model).filter(Dept.status == "0").order_by(Dept.order_num).all()
        list = self.treeselect_dept(deptList)
        data = {
            'deptList': list
        }
        return data

    def treeselect_dept(self, datas):
        lists = []
        tree = {}
        for i in datas:
            item = i
            arr = {}
            arr["id"] = item.dept_id
            arr["label"] = item.dept_name
            arr["parent_id"] = item.parent_id
            tree[item.dept_id] = arr

        for i in datas:
            obj = i
            if obj.parent_id == 0:
                root = tree[obj.dept_id]
                lists.append(root)
            else:
                parent_id = obj.parent_id
                if 'children' not in tree[parent_id]:
                    tree[parent_id]['children'] = []
                tree[parent_id]['children'].append(tree[obj.dept_id])
        return lists

    def create(self, db: Session, *, obj_in, creator_id: int = 0):
        obj_in_data = obj_in if isinstance(obj_in, dict) else jsonable_encoder(obj_in)

        db_obj = self.model(**obj_in_data)  # type: Dept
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
        res = db.query(self.model).filter(self.model.dept_id == _id).update(update_data)
        db.commit()
        return res

    def remove(self, db: Session, *, _id: int):
        """ 物理删除 """
        obj = db.query(self.model).filter(self.model.dept_id == _id).delete()
        db.commit()
        return obj

    def removes(self, db: Session, *, _ids):
        """ 物理删除 """
        obj = db.query(self.model).filter(self.model.dept_id.in_(str(_ids).split(","))).delete()
        db.commit()
        return obj


curd_dept = CURDDept(Dept)
