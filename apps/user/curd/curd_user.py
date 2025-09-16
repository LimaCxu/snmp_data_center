from sqlalchemy import distinct, desc, asc, func
from sqlalchemy.orm import Session
from models.menu import Menu
from models.role import RoleMenu, Role

from models.user import User, UserRole, Logininfor
from common.curd_base import CRUDBase
from common.security import verify_password, get_password_hash
from fastapi.encoders import jsonable_encoder


class CURDUser(CRUDBase):
    def get(self, db: Session, _id: int, to_dict: bool = True):
        """ 通过id获取 """
        user = db.query(self.model).filter(self.model.user_id == _id).first()  # type: User
        userRole = db.query(User.user_id).join(UserRole, UserRole.user_id == User.user_id).join(Role,
                                                                                            Role.role_id == UserRole.role_id).filter(
            User.user_id == _id, Role.role_key == 'admin').first()
        isadmin = False
        if userRole: isadmin = True
        return user if not to_dict else {
            'id': user.user_id,
            'username': user.username,
            'dept_id': user.dept_id,
            'nickname': user.nickname,
            'phone': user.phonenumber,
            'email': user.email,
            'sex': user.sex,
            'avatar': user.avatar,
            'is_active': 1,
            'status': user.status,
            'is_superuser': isadmin,
            'roles': [1]
        }

    def getByUsername(self, db: Session, *, username: str):
        """
        通过用户名获取用户
        """
        return db.query(User).filter(User.username == username).first()

    def getByPhone(self, db: Session, *, phone: str):
        """
        通过手机号获取用户
        """
        return db.query(User).filter(User.phonenumber == phone).first()

    def authenticate(self, db: Session, *, user: str, password: str):

        u = self.getByUsername(db, username=user)

        if not u:
            return None
        if not verify_password(password, u.password, u.salt):
            return None
        return u

    def checkUsernameAvailability(self, db: Session, *, username: str, exclude_id: int = None):
        obj = db.query(func.count(self.model.id).label('count')).filter(
            self.model.is_deleted == 0, self.model.username == username)
        if exclude_id:
            obj.filter(self.model.id != exclude_id)
        return obj.scalar() == 0

    def checkEmailAvailability(self, db: Session, *, email: str, exclude_id: int = None):
        obj = db.query(func.count(self.model.id).label('count')).filter(
            self.model.is_deleted == 0, self.model.email == email)
        if exclude_id:
            obj.filter(self.model.id != exclude_id)
        return obj.scalar() == 0

    def checkPhoneAvailability(self, db: Session, *, phone: str, exclude_id: int = None):
        obj = db.query(func.count(self.model.id).label('count')).filter(
            self.model.is_deleted == 0, self.model.phone == phone)
        if exclude_id:
            obj.filter(self.model.id != exclude_id)
        return obj.scalar() == 0


    def saveLoginLog(self, db: Session, username: str, ipaddr: str, browser: str, status: str, msg: str):
        add = Logininfor(username=username, ipaddr=ipaddr, browser=browser, status=status, msg=msg)
        db.add(add)
        db.commit()


curd_user = CURDUser(User)
