from fastapi import APIRouter
router = APIRouter()
from apps.cmdb.brands_view import *
from apps.cmdb.device_view import *
from apps.cmdb.key_view import *
from apps.cmdb.snmp_view import *
from apps.cmdb.mib_view import *
from apps.cmdb.temp_view import *
from apps.cmdb.task_view import *
from apps.cmdb.room_view import *