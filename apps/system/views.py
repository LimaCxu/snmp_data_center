from fastapi import APIRouter
router = APIRouter()
from apps.system.menu_view import *
from apps.system.dict_view import *
from apps.system.dept_view import *
from apps.system.post_view import *
from apps.system.user_view import *
from apps.system.role_view import *