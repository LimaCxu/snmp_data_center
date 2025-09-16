# -*- coding: utf-8 -*-
import asyncio
import json
import operator
import math
import re

import numpy as np
from aioredis import Redis
from sqlalchemy.orm import Session
from common.curd_base import CRUDBase
from config import constants
from models.cmdb import SnmpMib, SnmpKey, Device, SnmpTemp
from utils import snmpUtils
import string

custom_encoder_dict_fn = lambda x: x


class SnmpHandlers(CRUDBase):
    async def ParseOidJson(self, db: Session, redis: Redis, obj=None):
        """
            解析OID表达式
            {
                "key":"value+-*/计算函数||unit(单位)"
            }
        """
        deviceInfo = await self.DeviceCache(db, redis, device_id=obj.id, type=1)
        letters = [chr(i) for i in range(ord('a'), ord('z') + 1)]
        if deviceInfo:
            # 认证信息
            key_info = deviceInfo["key_info"]
            # 版本
            version = int(key_info["agreement"])
            oidJson = json.loads(obj.oid)
            arr = {}
            arr["ip"] = deviceInfo["ip"]
            ex_ = {}
            oid_walk_list = []
            number = 0
            array = []
            for key, value in oidJson.items():
                unit = ""
                # 结果表达式
                key_match = self.extract_content(key)
                oid_ex, oid_list = self.replace_oid(value)
                # 匹配单位
                unit_p = r'(.*)\|\|unit\((.*?)\)$'
                unt_match = re.search(unit_p, oid_ex)
                if unt_match:
                    unit = unt_match.group(2)
                    oid_ex = unt_match.group(1)

                if obj.method == "GET":
                    arr[key] = ""
                    res = self.getSnmpResponse(resType=2, type="OID", version=version, oid_list=oid_list,
                                               method="GET",
                                               data=key_info,
                                               ip=deviceInfo["ip"], timeout=int(obj.timeout),
                                               retries=int(obj.retries))
                    response = None
                    if res:
                        ex_res = {}
                        for k, v in enumerate(oid_list):
                            strNum = self.str_to_num(res[k]["res"])
                            if strNum:
                                ex_res[letters[k]] = self.str_to_num(res[k]["res"]) if res else None
                            else:
                                ex_res[letters[k]] = res[k]["res"] if res else None

                        response = self.evaluate_expression(oid_ex, ex_res)
                    arr[key] = str(response) + unit if unit else str(response)

                    if key_match:
                        ex_res = eval(self.trans_cond_expr(key_match), {'x': self.str_to_num(response)}) if response else None
                        if response:
                            arr[key] = str(ex_res) + unit if unit else str(ex_res)
                        else:
                            arr[key] = None
                elif obj.method == "WALK":
                    pass
                elif obj.method == "TABLE":
                    oid_walk_list.append(oid_list[0])
                    if obj.res_ex == None or obj.res_ex == "":
                        arr[letters[number]] = key
                number += 1

            if obj.method == "TABLE":
                res = self.getSnmpResponse(resType=2, type="OID", version=version, oid_list=oid_walk_list,
                                           method="WALK",
                                           data=key_info,
                                           ip=deviceInfo["ip"], timeout=int(obj.timeout),
                                           retries=int(obj.retries))
                if 'code' in res and res['code'] == 200 and 'result' in res:
                    n = 0
                    print(res)
                    for k, v in res["result"].items():
                        res_arr = {}
                        result = [value for dictionary in v for value in dictionary.values()]
                        if obj.res_ex == None or obj.res_ex == "":
                            res_arr["name"] = letters[n]
                            res_arr["res"] = result
                            array.append(res_arr)
                        else:
                            ex_[letters[n]] = np.sum(np.array(result).astype(np.float64))
                        n += 1
                b = []
                if array:
                    num_cols = len(array[0]['res'])
                    for col in range(num_cols):
                        data = {a['name']: str(a['res'][col]) for a in array}
                        b.append(data)
                if obj.method == "TABLE":
                    arr["table"] = b
                """
                table类型求和计算
                """
                if obj.res_ex and obj.method != "GET" and ex_:
                    unit_p = r'(.*)\|\|unit\((.*?)\)$'
                    unt_match = re.search(unit_p, obj.res_ex)
                    res_ex = obj.res_ex
                    unit = None
                    if unt_match:
                        unit = unt_match.group(2)
                        res_ex = unt_match.group(1)
                    res = eval(res_ex, ex_)
                    if res:
                        res = str(res) + unit if unit else res
                    else:
                        res = None
                    arr["result"] = res
            return arr

    async def ParseOidJson2(self, db: Session, redis: Redis, obj=None):
        """
            解析OID表达式
            {
                "key":"value+-*/计算函数||unit(单位)"
            }
        """
        deviceInfo = await self.DeviceCache(db, redis, device_id=obj.id, type=1)
        letters = [chr(i) for i in range(ord('a'), ord('z') + 1)]
        if deviceInfo:
            # 认证信息
            key_info = deviceInfo["key_info"]
            # 版本
            version = int(key_info["agreement"])
            oidJson = json.loads(obj.oid)
            arr = {}
            arr["ip"] = deviceInfo["ip"]
            for key, value in oidJson.items():
                oid_str = ""
                resType = 2
                unit = ""
                expression = ""
                pattern = r"^\(.*\)\|\|unit\(GB\)$"
                match = re.match(pattern, value)
                # key_match = re.search(r'\((.*?)\)', key)
                # 结果表达式
                key_match = self.extract_content(key)

                if match:
                    p = r"\((.*?)\)(?:([-+*/])|$)"
                    matches = re.findall(p, value)
                    ex_arr = {}
                    ex_str = ""
                    for k, m in enumerate(matches):
                        string = m[0]
                        # 判断是否包含计算符号
                        match_calculation = re.search(r"(.*?)([-+*/^%].+)", string)
                        if match_calculation:
                            extracted_string = match_calculation.group(1)
                            calculation_substring = match_calculation.group(2)
                            oid_str = extracted_string
                            match_unit = re.search(r"(.*?)\|\|unit\((.*?)\)", calculation_substring)

                            expression = calculation_substring
                            if match_unit:
                                expression = match_unit.group(1)
                                unit = match_unit.group(2)
                        else:
                            # 判断是否有 ||unit(*) 并输出内容
                            match_unit = re.search(r"(.*?)\|\|unit\((.*?)\)", string)
                            if match_unit:
                                oid_str = match_unit.group(1)
                                unit = match_unit.group(2)
                            else:
                                oid_str = string

                        pattern = r"\)\|\|unit\("
                        split_values = re.split(pattern, expression)
                        if split_values:
                            expression = split_values[0]
                            if len(split_values) > 1:
                                unit = split_values[1]
                        if oid_str.endswith("0"):
                            pass
                        else:
                            resType = 1
                        res = self.getSnmpResponse(resType=resType, type="OID", version=version, OID=oid_str,
                                                   method="GET",
                                                   data=key_info,
                                                   ip=deviceInfo["ip"], timeout=int(obj.timeout),
                                                   retries=int(obj.retries))

                        if res:
                            if res["code"] == 200:
                                result = res["result"]
                                if expression:
                                    variables = {'x': self.str_to_num(result)}
                                    r = self.evaluate_expression("x" + (expression), variables)
                                else:
                                    r = result
                                ex_arr[letters[k]] = self.str_to_num(r)
                                if m[1]:
                                    ex = m[1]
                                    ex_str += letters[k] + ex
                                else:
                                    ex_str += letters[k]
                    response = self.evaluate_expression(ex_str, ex_arr)
                    response = round(response, 2)
                    arr[key] = str(response) + unit if unit else response
                    if key_match:
                        ex_res = eval(self.trans_cond_expr(key_match), {'x': response})
                        arr[key] = str(ex_res) + unit if unit else ex_res
                else:
                    # 判断是否包含计算符号
                    match_calculation = re.search(r"(.*?)([-+*/^%].+)", value)
                    if match_calculation:
                        extracted_string = match_calculation.group(1)
                        calculation_substring = match_calculation.group(2)
                        oid_str = extracted_string
                        match_unit = re.search(r"(.*?)\|\|unit\((.*?)\)", calculation_substring)

                        expression = calculation_substring
                        if match_unit:
                            expression = match_unit.group(1)
                            unit = match_unit.group(2)
                    else:
                        # 判断是否有 ||unit(*) 并输出内容
                        match_unit = re.search(r"(.*?)\|\|unit\((.*?)\)", value)
                        if match_unit:
                            oid_str = match_unit.group(1)
                            unit = match_unit.group(2)
                        else:
                            oid_str = value
                    if oid_str.endswith("0"):
                        pass
                    else:
                        resType = 1
                    res = self.getSnmpResponse(resType=resType, type="OID", version=version, OID=oid_str, method="GET",
                                               data=key_info,
                                               ip=deviceInfo["ip"], timeout=int(obj.timeout), retries=int(obj.retries))
                    r = ""

                    if res:
                        if res["code"] == 200:
                            result = res["result"]
                            if expression:
                                variables = {'x': self.str_to_num(result)}
                                r = self.evaluate_expression("x" + (expression), variables)
                            else:
                                r = result
                            if key_match:
                                ex_res = eval(self.trans_cond_expr(key_match), {'x': r})
                                r = ex_res
                            if unit:
                                r = round(r, 2)
                                r = str(r) + str(unit)

                    arr[key] = r

            return arr

    def extract_content(self, text):
        match = re.search(r'[\w\.]+\((\S+)\)', text)
        if match:
            content = match.group(1)
            return content
        return None

    def trans_cond_expr(self, expr):
        pattern = r'(.*)\s?(\W?\w+\W?\w+)?\?(.*):(.*)'
        match = re.search(pattern, expr)
        if match:
            var, op, v1, v2 = match.groups()
            if op:
                return '{} if {} else {}'.format(v1, op, v2)
            else:
                return '{} if {} else {}'.format(v1, var, v2)

        else:
            return expr

    def replace_oid(self, expr):
        """
        :param expr: 字符串
        :return: 输出匹配到的oid，以及最终的结果表达式
        """
        # pattern = r'\.(?<!\d)\d+(?:\.\d+)+(?!\d)'
        # pattern = r'\.\b(?:\d+\.)*\d+\b'
        pattern = r'\.(?<!\d)\d+(?:\.\d+)+(?!\d)'
        match = re.findall(pattern, expr)
        counter = 0

        def replace(match):
            nonlocal counter
            variable_name = chr(ord('a') + counter)
            counter += 1
            return variable_name

        result = re.sub(pattern, replace, expr)
        return result, match

    async def GetTempInfo(self, db: Session, device_id=None, temp_id=None):
        """获取模板"""
        if temp_id is None:
            return False
        defTemp = db.query(SnmpTemp).filter(SnmpTemp.id == temp_id).first()
        obj = {
            "id": device_id,
            "oid": defTemp.oid,
            "timeout": defTemp.timeout,
            "retries": defTemp.retries,
            "method": defTemp.method,
            "res_ex": defTemp.res_ex,
        }
        return obj

    async def GetTemp(self, db: Session, redis: Redis, device_id=None, temp_id=None, resType=1):
        """获取模板"""
        if device_id is None or temp_id is None:
            return False
        deviceInfo = await self.DeviceCache(db, redis, device_id=device_id, type=1)
        arrRes = []
        if deviceInfo:
            arr = {}
            arr["ip"] = deviceInfo["ip"]
            # 认证信息
            key_info = deviceInfo["key_info"]
            # 版本
            version = int(key_info["agreement"])

            # 系统基本信息
            defTemp = db.query(SnmpTemp).filter(SnmpTemp.id == temp_id).first()
            timeout = defTemp.timeout if defTemp else 3
            retries = defTemp.retries if defTemp else 0

            get_mib_list = []
            walk_mib_list = []
            get_oid_list = []
            walk_oid_list = []
            result_exp = []

            response = []
            if defTemp:
                mib = db.query(SnmpMib).filter(SnmpMib.id.in_(tuple(defTemp.mib_ids.split(',')))).all()
                # 基本信息全是get请求的mib
                if mib:
                    for m in mib:
                        arr = {}
                        expression = m.expression
                        unit = m.unit
                        is_truncate = m.is_truncate
                        arr["expression"] = expression
                        arr["unit"] = unit
                        arr["is_truncate"] = is_truncate
                        a = {}
                        a["name"] = m.name if m.type == "0" else m.oid
                        a["expression"] = expression
                        a["unit"] = unit
                        a["is_truncate"] = is_truncate
                        result_exp.append(a)
                        parentInfo = db.query(SnmpMib).filter(SnmpMib.id == m.parent_id).first()
                        m_key = None
                        if parentInfo:
                            m_key = parentInfo.name
                        if m.type == "0":
                            if m.method == "GET":
                                get_mib_list.append({"key": m_key, "value": m.name})
                            else:
                                walk_mib_list.append({"key": m_key, "value": m.name})
                        else:
                            if m.method == "GET":
                                if m.oid:
                                    get_oid_list.append(m.oid)
                            else:
                                if m.oid:
                                    walk_oid_list.append(m.oid)
                    if get_mib_list:
                        res = self.getSnmpResponse(resType=resType, type="MIB", version=version, mib_list=get_mib_list,
                                                   data=key_info, ip=deviceInfo["ip"],
                                                   timeout=timeout,
                                                   retries=retries)
                        response.append(res)
                    if walk_mib_list:
                        res = self.getSnmpResponse(resType=resType, type="MIB", method="WALK", version=version,
                                                   mib_list=walk_mib_list,
                                                   data=key_info, ip=deviceInfo["ip"],
                                                   timeout=timeout,
                                                   retries=retries)
                        response.append(res)
                    if get_oid_list:
                        res = self.getSnmpResponse(resType=resType, type="OID", version=version, oid_list=get_oid_list,
                                                   data=key_info, ip=deviceInfo["ip"],
                                                   timeout=timeout,
                                                   retries=retries)
                        response.append(res)
                    if walk_oid_list:
                        res = self.getSnmpResponse(resType=resType, type="OID", version=version, oid_list=walk_oid_list,
                                                   method="WALK",
                                                   data=key_info, ip=deviceInfo["ip"],
                                                   timeout=timeout,
                                                   retries=retries)
                        response.append(res)
                    if resType == 1:
                        if response is not None:
                            if response["code"] == 200:
                                for key, value in enumerate(response["result"]):
                                    e = result_exp[key]["expression"]
                                    is_truncate = result_exp[key]["is_truncate"]
                                    unit = result_exp[key]["unit"]
                                    if e:
                                        variables = {'x': self.str_to_num(value["res"])}
                                        r = self.evaluate_expression(e, variables)
                                        if is_truncate == 0:
                                            r = math.ceil(r)
                                        value["res"] = str(r) + unit if unit else r
                    else:
                        if response:
                            for r in response:
                                for i in r:
                                    arrRes.append(i)
                        if arrRes:
                            for value in arrRes:
                                key = value["name"]
                                for r_exp in result_exp:
                                    if r_exp["name"] == key:
                                        e = r_exp["expression"]
                                        is_truncate = r_exp["is_truncate"]
                                        unit = r_exp["unit"]
                                        if e:
                                            variables = {'x': self.str_to_num(value["res"])}
                                            r = self.evaluate_expression(e, variables)
                                            if r:
                                                if is_truncate == 0:
                                                    r = math.ceil(r)
                                            else:
                                                r = value["res"]
                                            value["res"] = str(r) + unit if unit else r
        return arrRes

    async def DeviceCache(self, db: Session, redis: Redis, device_id, ip=None, key_id=None, type=0):
        """缓存设备基本数据"""
        is_has = await redis.get(constants.DEVICE_SETTING_CACHE + str(device_id))
        if is_has:
            return json.loads(is_has)
        else:
            if type == 0:
                key = SnmpKey.query.get(key_id)
                if key:
                    cache_data = {
                        "device_id": device_id,
                        "ip": ip,
                        "key_info": key,
                    }
                    await redis.set(constants.DEVICE_SETTING_CACHE + str(device_id), json.dumps(cache_data))
                    return cache_data
                else:
                    return None
            else:
                deviceInfo = db.query(SnmpKey, self.model).join(SnmpKey, SnmpKey.id == self.model.key_id).filter(
                    self.model.id == device_id).first()
                if deviceInfo:
                    cache_data = {
                        "device_id": device_id,
                        "ip": deviceInfo[1].ip,
                        "key_info": self.model_to_dict(deviceInfo[0]),
                    }
                    await redis.set("device_setting-" + str(device_id), json.dumps(cache_data))
                    return cache_data
                else:
                    return None

    def evaluate_expression(self, expression, variables):
        """# 动态表达式处理"""
        # 定义可用的运算符和函数
        operators = {
            '+': operator.add,
            '-': operator.sub,
            '*': operator.mul,
            '/': operator.truediv,
            '%': operator.mod,
            '**': operator.pow,
            'neg': operator.neg,
            'pos': operator.pos,
        }
        functions = {
            'abs': abs,
            'round': round,
            'max': max,
            'min': min,
            'sum': sum,
        }

        # 定义变量字典
        env = dict(variables)
        env.update(operators)
        env.update(functions)
        # 计算表达式
        try:
            result = eval(expression, env)
            return result
        except (SyntaxError, TypeError, NameError) as e:
            # raise ValueError('表达式错误: {}'.format(str(e)))
            return None

    def getSnmpResponse(self, resType=1, type="MIB", version=1, MIB=None, OID=None, method="GET", data=None, ip=None,
                        mib_list=None,
                        oid_list=None, timeout=1, retries=0) -> None:
        """
        @params
        type(MIB、OID)
        version(1、2、3)
        MIB
        OID
        method(GET、WALK)
        data 认证参数
        """
        ip = ip
        port = data["port"]
        data = {
            "port": port,
            "pwd": data["community"],
            "authProtocol": data["authkey"],
            "privProtocol": data["privkey"],
            "user": data["user"],
            "authKey": data["authpwd"],
            "privKey": data["privpwd"],
        }
        res = None
        if type == "MIB":
            if method == "GET":
                if mib_list is not None:
                    if resType == 1:
                        getList = snmpUtils.NetSNMP(version=version, ip=ip, data=data, mib_list=mib_list,
                                                    timeout=timeout,
                                                    retries=retries)
                        res_get = getList.getListSnmp()

                        res = res_get
                    else:
                        r = []
                        for m in mib_list:
                            getList = snmpUtils.NetSNMP(version=version, ip=ip, data=data, mibName=m["key"],
                                                        objectName=m["value"],
                                                        timeout=timeout,
                                                        retries=retries)
                            res_get = getList.getSnmp()
                            arr = {}
                            arr["ip"] = ip
                            if res_get["code"] == 200:
                                arr["name"] = m["value"]
                                arr["res"] = res_get["result"]
                                r.append(arr)
                        res = r
                else:
                    get = snmpUtils.NetSNMP(version=version, ip=ip, data=data, mibName=MIB["key"],
                                            objectName=MIB["value"],
                                            timeout=timeout, retries=retries)
                    res_get = get.getSnmp()
                    res = res_get
            else:
                if mib_list is not None:
                    walkList = snmpUtils.NetSNMP(version=version, ip=ip, data=data, mib_list=mib_list, timeout=timeout,
                                                 retries=retries)
                    res_get = walkList.walkListSnmp()
                    res = res_get
                else:
                    walk = snmpUtils.NetSNMP(version=version, ip=ip, data=data, mibName=MIB["key"],
                                             objectName=MIB["value"],
                                             timeout=timeout, retries=retries)
                    res_get = walk.walkSnmp()
                    res = res_get
        else:
            if method == "GET":
                if oid_list is not None:
                    if resType == 1:
                        getList = snmpUtils.NetSNMP(version=version, ip=ip, data=data, oid_list=oid_list,
                                                    timeout=timeout,
                                                    retries=retries)
                        res_get = getList.getListSnmp()

                        res = res_get
                    else:
                        r = []
                        for m in oid_list:
                            getList = snmpUtils.NetSNMP(version=version, ip=ip, data=data, oid=m,
                                                        timeout=timeout,
                                                        retries=retries)
                            res_get = getList.getSnmp()

                            arr = {}
                            arr["ip"] = ip
                            if res_get["code"] == 200:
                                arr["name"] = m
                                arr["res"] = res_get["result"]
                                r.append(arr)
                        res = r
                else:
                    get = snmpUtils.NetSNMP(version=version, ip=ip, data=data, oid=OID, timeout=timeout,
                                            retries=retries)
                    res_get = get.getSnmp()
                    res = res_get
            else:
                if oid_list is not None:
                    walkList = snmpUtils.NetSNMP(version=version, ip=ip, data=data, oid_list=oid_list, timeout=timeout,
                                                 retries=retries)
                    res_get = walkList.walkListSnmp()
                    res = res_get
                else:
                    walk = snmpUtils.NetSNMP(version=version, ip=ip, data=data, oid=OID, timeout=timeout,
                                             retries=retries)
                    res_get = walk.walkSnmp()
                    res = res_get
        return res

    def getSnmpRes(self, db: Session, device_id=None, mib_id=None, resType=1):
        """自定义信息"""
        if device_id is None or mib_id is None:
            return False
        deviceInfo = db.query(SnmpKey, self.model).join(SnmpKey, SnmpKey.id == self.model.key_id).filter(
            self.model.id == device_id).first()
        res = None
        if deviceInfo:
            arr = {}
            arr["ip"] = deviceInfo[1].ip
            arr["name"] = deviceInfo[1].name
            # 版本
            version = int(deviceInfo[0].agreement)
            # 认证信息
            key_info = deviceInfo[0]
            # 系统基本信息
            mibList = SnmpMib.query.filter(SnmpMib.id == mib_id).first()
            timeout = 3
            retries = 0

            get_mib_list = []
            walk_mib_list = []
            get_oid_list = []
            walk_oid_list = []
            result_exp = []

            if mibList:
                arr = {}
                expression = mibList.expression
                unit = mibList.unit
                is_truncate = mibList.is_truncate
                arr["expression"] = expression
                arr["unit"] = unit
                arr["is_truncate"] = is_truncate
                a = {}
                a["name"] = mibList.name if mibList.type == "0" else mibList.oid
                a["expression"] = expression
                a["unit"] = unit
                a["is_truncate"] = is_truncate
                result_exp = a
                parentInfo = SnmpMib.query.filter(SnmpMib.id == mibList.parent_id).first()
                m_key = None
                if parentInfo:
                    m_key = parentInfo.name
                if mibList.type == "0":
                    if mibList.method == "GET":
                        get_mib_list = {"key": m_key, "value": mibList.name}
                    else:
                        walk_mib_list = {"key": m_key, "value": mibList.name}
                else:
                    if mibList.method == "GET":
                        if mibList.oid:
                            get_oid_list = mibList.oid
                    else:
                        if mibList.oid:
                            walk_oid_list = mibList.oid
            if get_mib_list:
                res = self.getSnmpResponse(resType=resType, type="MIB", version=version, MIB=get_mib_list,
                                           data=self.model_to_dict(key_info), ip=deviceInfo[1].ip, timeout=timeout,
                                           retries=retries)
            if walk_mib_list:
                res = self.getSnmpResponse(resType=resType, type="MIB", method="WALK", version=version,
                                           MIB=walk_mib_list,
                                           data=self.model_to_dict(key_info), ip=deviceInfo[1].ip, timeout=timeout,
                                           retries=retries)
            if get_oid_list:
                res = self.getSnmpResponse(resType=resType, type="OID", version=version, OID=get_oid_list,
                                           data=self.model_to_dict(key_info), ip=deviceInfo[1].ip, timeout=timeout,
                                           retries=retries)
            if walk_oid_list:
                res = self.getSnmpResponse(resType=resType, type="OID", version=version, OID=walk_oid_list,
                                           method="WALK",
                                           data=self.model_to_dict(key_info), ip=deviceInfo[1].ip, timeout=timeout,
                                           retries=retries)
            if res is not None:
                if res["code"] == 200:
                    e = result_exp["expression"]
                    is_truncate = result_exp["is_truncate"]
                    unit = result_exp["unit"]
                    if e:
                        if "sum" in e:
                            new_list = list(map(int, res["result"]))
                            variables = {'x': new_list}

                            r = self.evaluate_expression(e, variables)
                            if is_truncate == 0:
                                r = math.ceil(r)
                            res["result"] = r
                    else:
                        for key, value in enumerate(res["result"]):
                            if e:
                                variables = {'x': self.str_to_num(value["res"])}
                                r = self.evaluate_expression(e, variables)
                                if is_truncate == 0:
                                    r = math.ceil(r)
                                value["res"] = str(r) + unit if unit else r

        return res

    def str_to_num(self, s):
        """字符串转数字"""
        try:
            if '.' in str(s):
                numeric_number = float(str(s))
                return numeric_number
            else:
                numeric_number = int(str(s))
                return numeric_number
        except ValueError:
            return None


curd_snmp = SnmpHandlers(Device)
