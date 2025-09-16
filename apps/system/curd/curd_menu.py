from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session
from models.menu import Menu
from models.role import RoleMenu, Role
from common.curd_base import CRUDBase


class CURDMenu(CRUDBase):
    def getTreeByRole(self, db: Session, _id: int):
        """ 获取角色菜单树形结构 """
        # 选中的菜单
        checkedKeys = db.query(self.model).join(RoleMenu, RoleMenu.menu_id == Menu.menu_id).join(Role,
                                                                                             Role.role_id == RoleMenu.role_id).filter(
            Role.role_id == _id).order_by(Menu.order_num).all()
        checkedKeysId = []
        if checkedKeys:
            for c in checkedKeys:
                checkedKeysId.append(c.menu_id)

        routers = db.query(self.model).filter(Menu.status == '0').order_by(Menu.order_num).all()
        list = self.treeselect_menu(routers)
        data = {
            'menuList': list,
            'checkedKeys': checkedKeysId,
        }
        return data

    def getTree(self, db: Session):
        """ 获取整体菜单树形结构 """
        routers = db.query(self.model).filter(Menu.status == '0').order_by(Menu.order_num).all()
        list = self.treeselect_menu(routers)
        data = {
            'menuList': list,
        }
        return data

    def create(self, db: Session, *, obj_in, creator_id: int = 0):
        obj_in_data = obj_in if isinstance(obj_in, dict) else jsonable_encoder(obj_in)

        db_obj = self.model(**obj_in_data)  # type: Menu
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
        res = db.query(self.model).filter(self.model.menu_id == _id).update(update_data)
        db.commit()
        return res

    def remove(self, db: Session, *, _id: int):
        """ 物理删除 """
        obj = db.query(self.model).filter(self.model.menu_id == _id).delete()
        db.commit()
        return obj

    def treeselect_menu(self, datas):
        lists = []
        tree = {}
        for i in datas:
            item = i
            arr = {}
            arr["id"] = item.menu_id
            arr["label"] = item.menu_name
            arr["parent_id"] = item.parent_id
            tree[item.menu_id] = arr
        for i in datas:
            obj = i
            if obj.parent_id == 0:
                root = tree[obj.menu_id]
                lists.append(root)
            else:
                parent_id = obj.parent_id
                if 'children' not in tree[parent_id]:
                    tree[parent_id]['children'] = []
                tree[parent_id]['children'].append(tree[obj.menu_id])
        return lists


curd_menu = CURDMenu(Menu)
