from datetime import timedelta
import os
def find_project_root():
    max_levels = 2
    current_path = os.path.abspath(__file__)
    levels = 0

    # 逐级向上查找包含项目标识的目录，最多查找 max_levels 层
    while levels < max_levels and not os.path.exists(os.path.join(current_path, 'directory')):
        current_path = os.path.dirname(current_path)
        levels += 1

    return current_path

BASE_DIR = find_project_root()
# BASE_DIR = os.path.abspath(os.path.join(os.path.abspath(os.path.dirname(__file__)), '../../api'))
DEFAULT_ENV_FILE = os.path.abspath(os.path.join(BASE_DIR, "./envs/.env"))  # default env file path: './configs/.env' when run "python main.py", you can change in this if you want



ACCESS_TOKEN_EXPIRE_MINUTES = 60*60*24*7
REGISTER_TOKEN_EXPIRE_HOURS = 24
USER_CAPTCHA_CODE_EXPIRE_MINUTES = 15
USER_REGISTER_SUBMIT_NUM_LIMIT = 5
USER_REGISTER_SUBMIT_EXPIRE_MINUTES = 5
FORGET_PWD_TOKEN_EXPIRE_HOURS = 24
USER_FORGET_PWD_SUBMIT_NUM_LIMIT = 2
USER_FORGET_PWD_SUBMIT_EXPIRE_MINUTES = 5
USER_PERM_LABEL_CACHE_EXPIRE_MINUTES = 3

CELERY_PRINT_DATETIME = timedelta(seconds=10)


REDIS_KEY_LOGIN_TOKEN_KEY_PREFIX = "user_login_token_"
REDIS_KEY_REGISTER_TOKEN_KEY_PREFIX = "user_register_token_"
REDIS_KEY_FORGET_PWD_TOKEN_KEY_PREFIX = "user_forget_pwd_token_"
REDIS_KEY_USER_CAPTCHA_CODE_KEY_PREFIX = "user_captcha_code_"
REDIS_KEY_USER_REGISTER_NUM_OF_TIME = "user_register_time_num_IP_"
REDIS_KEY_USER_FORGET_PWD_NUM_OF_TIME = "user_forget_pwd_time_num_EMAIL_"
REDIS_KEY_USER_PERM_LABEL_CACHE = "user_perm_label_cache_"

# 用户按钮权限缓存key
REDIS_KEY_USER_PERMISSIONS_CACHE = "user_permissions_"
# 用户角色信息缓存key
REDIS_KEY_USER_ROLE_CACHE = "user_role_"
# 用户路由权限
REDIS_KEY_USER_ROUTER_CACHE = "user_router_"
# 用户单位权限
REDIS_KEY_USER_DEPT_CACHE = "user_dept_"
# 设备相关
DEVICE_SETTING_CACHE = "device-setting_"
MEDIA_BASE_PATH = os.path.join(BASE_DIR, 'media/')
MEDIA_AVATAR_BASE_DIR = "images/avatar/"