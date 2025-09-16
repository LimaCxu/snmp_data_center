from typing import Optional

from fastapi.encoders import jsonable_encoder
from sqlalchemy import func
from sqlalchemy.orm import Session

from common.curd_base import CRUDBase
from models.cmdb import SnmpMib

custom_encoder_dict_fn = lambda x: x


class CURDMib(CRUDBase):
    def MibTree(self, db: Session):
        """mib树形结构"""
        SnmpMibList = db.query(SnmpMib).all()
        list = self.treeselect_SnmpMib(SnmpMibList)
        data = {
            'mibList': list
        }
        return data

    def MibListEx(self, db: Session, id: int):
        """mib列表-排除节点"""
        mibList = db.query(SnmpMib).filter(SnmpMib.id != id).all()
        list = []
        if mibList:
            for d in mibList:
                dataDict = self.model_to_dict(d)
                dataDict["children"] = []
                list.append(dataDict)
        data = {
            'mibList': list
        }
        return data

    def treeselect_SnmpMib(self, datas):
        lists = []
        tree = {}
        for i in datas:
            item = i
            arr = {}
            arr["id"] = item.id
            arr["label"] = item.name
            arr["parent_id"] = item.parent_id
            arr["describe"] = item.describe
            tree[item.id] = arr

        for i in datas:
            obj = i
            if obj.parent_id == 0:
                root = tree[obj.id]
                lists.append(root)
            else:
                parent_id = obj.parent_id
                if 'children' not in tree[parent_id]:
                    tree[parent_id]['children'] = []
                tree[parent_id]['children'].append(tree[obj.id])
        return lists


curd_mib = CURDMib(SnmpMib)
