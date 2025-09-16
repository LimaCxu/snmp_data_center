import json
from typing import Optional, Any

# import pika
import requests
from fastapi.encoders import jsonable_encoder
from motor.motor_asyncio import AsyncIOMotorDatabase

from apps.cmdb.schemas import task_schemas
from db.mongo_manage import MongoManage
from config.conf import settings

custom_encoder_dict_fn = lambda x: x


class CURDTask(MongoManage):
    def __init__(self, db: AsyncIOMotorDatabase):
        self.url = settings.TASK_URL
        super(CURDTask, self).__init__(db, settings.TASK_SYS_NAME, task_schemas.TaskSimpleOut)

    async def get_task(
            self,
            _id: str = None,
            v_return_none: bool = False,
            v_schema: Any = None,
            **kwargs
    ) -> Optional[dict]:
        """
        获取单个数据，默认使用 ID 查询，否则使用关键词查询

        包括临时字段 last_run_datetime，is_active
        is_active: 只有在 scheduler_task_jobs 任务运行表中存在相同 _id 才表示任务添加成功，任务状态才为 True
        last_run_datetime: 在 scheduler_task_record 中获取该任务最近一次执行完成的时间

        :param _id: 数据 ID
        :param v_return_none: 是否返回空 None，否则抛出异常，默认抛出异常
        :param v_schema: 指定使用的序列化对象
        """
        if _id:
            kwargs["_id"] = ("ObjectId", _id)

        params = self.filter_condition(**kwargs)
        pipeline = [
            {
                '$addFields': {
                    'str_id': {'$toString': '$_id'}
                }
            },
            {
                '$lookup': {
                    'from': settings.TASK_JOBS_NAME,
                    'localField': 'str_id',
                    'foreignField': '_id',
                    'as': 'matched_jobs'
                }
            },
            {
                '$lookup': {
                    'from': settings.TASK_RECORD_NAME,
                    'localField': 'str_id',
                    'foreignField': 'job_id',
                    'as': 'matched_records'
                }
            },
            {
                '$addFields': {
                    'is_active': {
                        '$cond': {
                            'if': {'$ne': ['$matched_jobs', []]},
                            'then': True,
                            'else': False
                        }
                    },
                    'last_run_datetime': {
                        '$ifNull': [
                            {'$arrayElemAt': ['$matched_records.create_datetime', -1]},
                            None
                        ]
                    }
                }
            },
            {
                '$project': {
                    'matched_records': 0,
                    'matched_jobs': 0
                }
            },
            {
                '$match': params
            },
            {
                '$facet': {
                    'documents': [
                        {'$limit': 1},
                    ]
                }
            }
        ]
        # 执行聚合查询
        cursor = self.collection.aggregate(pipeline)
        result = await cursor.to_list(length=None)
        data = result[0]['documents']
        if not data and v_return_none:
            return None
        data = data[0]
        if data and v_schema:
            return jsonable_encoder(v_schema(**data))
        return data

    async def get_tasks(
            self,
            page: int = 1,
            limit: int = 10,
            v_schema: Any = None,
            v_order: str = None,
            v_order_field: str = None,
            **kwargs
    ):
        """
        获取任务信息列表

        添加了两个临时字段
        is_active: 只有在 scheduler_task_jobs 任务运行表中存在相同 _id 才表示任务添加成功，任务状态才为 True
        last_run_datetime: 在 scheduler_task_record 中获取该任务最近一次执行完成的时间
        """
        v_order_field = v_order_field if v_order_field else 'create_datetime'
        v_order = -1 if v_order in self.ORDER_FIELD else 1
        params = self.filter_condition(**kwargs)
        pipeline = [
            {
                '$addFields': {
                    'str_id': {'$toString': '$_id'}
                }
            },
            {
                '$lookup': {
                    'from': 'scheduler_task_jobs',
                    'localField': 'str_id',
                    'foreignField': '_id',
                    'as': 'matched_jobs'
                }
            },
            {
                '$lookup': {
                    'from': 'scheduler_task_record',
                    'localField': 'str_id',
                    'foreignField': 'job_id',
                    'as': 'matched_records'
                }
            },
            {
                '$addFields': {
                    'is_active': {
                        '$cond': {
                            'if': {'$ne': ['$matched_jobs', []]},
                            'then': True,
                            'else': False
                        }
                    },
                    'last_run_datetime': {
                        '$ifNull': [
                            {'$arrayElemAt': ['$matched_records.create_datetime', -1]},
                            None
                        ]
                    }
                }
            },
            {
                '$project': {
                    'matched_records': 0,
                    'matched_jobs': 0
                }
            },
            {
                '$match': params
            },
            {
                '$facet': {
                    'documents': [
                        {'$sort': {v_order_field: v_order}},
                        {'$limit': limit},
                        {'$skip': (page - 1) * limit}
                    ],
                    'count': [{'$count': 'total'}]
                }
            }
        ]

        # 执行聚合查询
        cursor = self.collection.aggregate(pipeline)
        result = await cursor.to_list(length=None)
        datas = result[0]['documents']
        count = result[0]['count'][0]['total'] if result[0]['count'] else 0
        if count == 0:
            return [], 0
        elif v_schema:
            datas = [jsonable_encoder(v_schema(**data)) for data in datas]
        elif self.schema:
            datas = [jsonable_encoder(self.schema(**data)) for data in datas]
        return datas, count

    async def CreateTask(self, rabbitMQ, data):
        # data_dict = data.dumps()
        data_dict = {
            "name": data.name,
            "group": data.group,
            "exec_strategy": data.exec_strategy,
            "expression": data.expression,
            "temp_id": data.temp_id,
            "table_name": data.table_name,
            "is_active": data.is_active,
            "remark": data.remark,
            # "start_date": data.start_date,
            # "end_date": data.end_date,
        }
        is_active = data_dict.pop('is_active')
        insert_result = await super().create_data(data_dict)
        obj = await self.get_task(insert_result.inserted_id, v_schema=task_schemas.TaskSimpleOut)

        # 如果分组不存在则新增分组
        group = await TaskGroupDal(self.db).get_data(value=data.group, v_return_none=True)
        if not group:
            await TaskGroupDal(self.db).create_data({"value": data.group})

        result = {
            "subscribe_number": 0,
            "is_active": is_active,
            "_id": insert_result.inserted_id
        }

        if is_active:
            # 创建任务成功后, 如果任务状态为 True，则向消息队列中发送任务
            result['subscribe_number'] = await self.AddTask(rabbitMQ, obj, insert_result.inserted_id)
        return result

    async def AddTask(self, rabbitMQ, data, id):
        """
        添加任务到消息队列

        使用消息无保留策略：无保留是指当发送者向某个频道发送消息时，如果没有订阅该频道的调用方，就直接将该消息丢弃。

        :params rabbit: rabbit 对象
        :params data: 行数据字典
        :return: 接收到消息的订阅者数量。
        """

        exec_strategy = data.get("exec_strategy")
        job_params = {
            "name": str(id),
            "temp_id": data.get("temp_id"),
            "table_name": data.get("table_name"),
            "expression": data.get("expression")
        }
        message = {
            "operation": "add_job",
            "task": {
                "exec_strategy": data.get("exec_strategy"),
                "job_params": job_params
            }
        }
        print("---------添加消息队列-------------")
        data = {
            "task_id": str(id)
        }
        json_data = json.dumps(data)
        response = requests.post(self.url+"/task", data=json_data)
        print(data)
        if response.status_code == 200:
            print("successful")
            print("response:", response.text)
        else:
            print("status code:", response.status_code)
        print("----------------------")
        # rabbitMQ.queue_delete(queue=settings.SUBSCRIBE)
        # rabbitMQ.queue_declare(queue=settings.SUBSCRIBE, durable=True)
        # rabbitMQ.basic_publish(exchange='', routing_key=settings.SUBSCRIBE, body=json.dumps(message).encode('utf-8'),properties=pika.BasicProperties(
        #                       delivery_mode=2,  # 使消息持久化
        #                   ))
        # rabbitMQ.close()
        return True

    async def set_task(self, rabbitMQ, _id: str, data) -> dict:
        """
        更新任务状态
        """
        data_dict = {
            "is_active": data.is_active
        }
        is_active = data_dict.pop('is_active')
        await super(CURDTask, self).put_data(_id, data_dict)
        obj: dict = await self.get_task(_id, v_schema=task_schemas.TaskSimpleOut)

        try:
            # 删除正在运行中的 Job
            await SchedulerTaskJobsDal(self.db).delete_data(_id)
        except:
            pass

        result = {
            "subscribe_number": 0,
            "is_active": is_active
        }

        if is_active:
            # 更新任务成功后, 如果任务状态为 True，则向消息队列中发送任务
            result['subscribe_number'] = await self.AddTask(rabbitMQ=rabbitMQ, data=obj, id=_id)
        return result

    async def put_task(self, rabbitMQ, _id: str, data) -> dict:
        """
        更新任务
        """
        data_dict = {
            "name": data.name,
            "group": data.group,
            "exec_strategy": data.exec_strategy,
            "expression": data.expression,
            "is_active": data.is_active,
            "remark": data.remark,
            "temp_id": data.temp_id,
            "table_name": data.table_name,
        }
        is_active = data_dict.pop('is_active')
        await super(CURDTask, self).put_data(_id, data_dict)
        obj: dict = await self.get_task(_id, v_schema=task_schemas.TaskSimpleOut)
        # 如果分组不存在则新增分组
        group = await TaskGroupDal(self.db).get_data(value=data.group, v_return_none=True)
        if not group:
            await TaskGroupDal(self.db).create_data({"value": data.group})

        try:
            # 删除正在运行中的 Job
            await SchedulerTaskJobsDal(self.db).delete_data(_id)
        except:
            pass

        result = {
            "subscribe_number": 0,
            "is_active": is_active
        }

        if is_active:
            # 更新任务成功后, 如果任务状态为 True，则向消息队列中发送任务
            result['subscribe_number'] = await self.AddTask(rabbitMQ=rabbitMQ, data=obj, id=_id)
        return result

    async def delete_task(self, _id: str) -> bool:
        """
        删除任务
        """
        result = await super(CURDTask, self).delete_data(_id)

        try:
            # 删除正在运行中的 Job
            await SchedulerTaskJobsDal(self.db).delete_data(_id)
        except:
            pass
        return result

    async def run_once_task(self, rabbitMQ, _id: str) -> int:
        """
        执行一次任务
        """
        obj: dict = await self.get_data(_id)
        message = {
            "operation": "add_job",
            "task": {
                "exec_strategy": "once",
                "job_params": {
                    "name": _id,
                    "job_class": obj.get("job_class")
                }
            }
        }

        rabbitMQ.queue_declare(queue=settings.SUBSCRIBE, durable=True)
        rabbitMQ.basic_publish(exchange='', routing_key=settings.SUBSCRIBE, body=json.dumps(message).encode('utf-8'))
        # rabbitMQ.close()
        return True


class TaskGroupDal(MongoManage):

    def __init__(self, db: AsyncIOMotorDatabase):
        super(TaskGroupDal, self).__init__(db, "server_room_system_task_group")


class TaskRecordDal(MongoManage):

    def __init__(self, db: AsyncIOMotorDatabase):
        super(TaskRecordDal, self).__init__(db, "scheduler_task_record")


class SchedulerTaskJobsDal(MongoManage):

    def __init__(self, db: AsyncIOMotorDatabase):
        super(SchedulerTaskJobsDal, self).__init__(db, "scheduler_task_jobs", is_object_id=False)
