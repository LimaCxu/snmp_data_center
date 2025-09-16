import hashlib

import faker


def md5(str):
    hl = hashlib.md5()
    hl.update(str.encode(encoding='utf-8'))
    return hl.hexdigest()

# 随机密码盐
def randomSalt():
    f = faker.Faker(locale='zh-CN')
    salt = f.pystr(min_chars=5, max_chars=5)
    return salt