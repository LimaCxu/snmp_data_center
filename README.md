# 机房简单设备管理系统 / Simple Data Center Device Management System

## 项目简介 / Project Introduction

### 中文
这是一个基于FastAPI开发的机房设备管理系统，主要用于通过SNMP协议监控和管理机房内的网络设备。系统支持自定义SNMP标签表达式，提供设备状态监控、性能数据采集、定时任务管理等功能。

### English
This is a data center device management system developed with FastAPI, primarily used for monitoring and managing network devices in data centers through SNMP protocol. The system supports custom SNMP tag expressions and provides device status monitoring, performance data collection, and scheduled task management.

## 主要功能 / Main Features

### 中文
- **设备管理**: 支持设备的增删改查，包括设备基本信息、品牌型号等
- **SNMP监控**: 支持SNMP v1/v2c/v3版本，可自定义MIB表达式
- **实时监控**: 设备在线状态检测、CPU使用率、内存使用率监控
- **网络接口监控**: 网口状态、流量统计、接口类型识别
- **进程管理**: 设备运行进程监控和已安装软件查询
- **定时任务**: 支持定时采集设备数据，可配置采集间隔
- **机房管理**: 机房信息管理和机柜管理
- **用户权限**: 完整的用户认证和权限管理系统

### English
- **Device Management**: Support CRUD operations for devices, including basic information, brand models, etc.
- **SNMP Monitoring**: Support SNMP v1/v2c/v3 versions with custom MIB expressions
- **Real-time Monitoring**: Device online status detection, CPU usage, memory usage monitoring
- **Network Interface Monitoring**: Interface status, traffic statistics, interface type identification
- **Process Management**: Device running process monitoring and installed software query
- **Scheduled Tasks**: Support scheduled device data collection with configurable intervals
- **Data Center Management**: Data center information management and cabinet management
- **User Permissions**: Complete user authentication and permission management system

## 技术栈 / Technology Stack

### 中文
- **后端框架**: FastAPI
- **数据库**: MySQL (关系型数据) + MongoDB (任务管理) + InfluxDB (时序数据)
- **缓存**: Redis
- **消息队列**: RabbitMQ
- **SNMP库**: pysnmp-lextudio
- **认证**: JWT
- **容器化**: Docker

### English
- **Backend Framework**: FastAPI
- **Databases**: MySQL (relational data) + MongoDB (task management) + InfluxDB (time series data)
- **Cache**: Redis
- **Message Queue**: RabbitMQ
- **SNMP Library**: pysnmp-lextudio
- **Authentication**: JWT
- **Containerization**: Docker

## 系统架构 / System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   FastAPI       │    │   MySQL         │    │   MongoDB       │
│   Web API       │◄──►│   Device Info   │    │   Task Mgmt     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   SNMP Utils    │    │   InfluxDB      │    │   RabbitMQ      │
│   Device Query  │    │   Time Series   │    │   Task Queue    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │
         ▼                       ▼
┌─────────────────┐    ┌─────────────────┐
│   Network       │    │   Redis         │
│   Devices       │    │   Cache         │
└─────────────────┘    └─────────────────┘
```

## 安装部署 / Installation & Deployment

### 环境要求 / Requirements

- Python 3.8+
- MySQL 5.7+
- MongoDB 4.0+
- InfluxDB 2.0+
- Redis 6.0+
- RabbitMQ 3.8+

### 安装步骤 / Installation Steps

1. **克隆项目 / Clone Project**
```bash
git clone <repository-url>
cd bbw_api
```

2. **安装依赖 / Install Dependencies**
```bash
pip install -r requirements.txt
```

3. **配置环境变量 / Configure Environment**
```bash
# 复制环境配置文件
cp envs/.env.example envs/.env

# 编辑配置文件，填入数据库连接信息
vim envs/.env
```

4. **初始化数据库 / Initialize Database**
```bash
# 创建数据库表
python -c "from db.session import engine; from models import *; Base.metadata.create_all(bind=engine)"
```

5. **启动服务 / Start Service**
```bash
# 开发环境
python main.py

# 生产环境
uvicorn main:app --host 0.0.0.0 --port 9898
```

### Docker部署 / Docker Deployment

```bash
# 构建镜像
docker build -t bbw-api .

# 运行容器
docker run -d -p 9898:5555 --name bbw-api bbw-api
```

## 配置说明 / Configuration

### 主要配置项 / Main Configuration Items

```python
# 数据库配置 / Database Configuration
SQL_HOST = "127.0.0.1"
SQL_PORT = 3306
SQL_DATABASE = "bbw_api"
SQL_USERNAME = "your_username"
SQL_PASSWORD = "your_password"

# Redis配置 / Redis Configuration
REDIS_HOST = "127.0.0.1"
REDIS_PORT = 6379

# InfluxDB配置 / InfluxDB Configuration
INFLUXDB_HOST = "http://127.0.0.1:8086"
INFLUXDB_ORG = "server_room"
INFLUXDB_BUCKET = "machineRoom"

# MongoDB配置 / MongoDB Configuration
MONGO_DB_URL = "mongodb://localhost:27017"
MONGO_DB_NAME = "server_room_task"
```

## API接口 / API Endpoints

### 设备管理 / Device Management
- `GET /device` - 获取设备列表
- `POST /device` - 添加设备
- `PUT /device` - 更新设备信息
- `DELETE /device` - 删除设备

### SNMP监控 / SNMP Monitoring
- `GET /snmp/status` - 查询设备在线状态
- `GET /snmp/def` - 查询设备基本信息
- `GET /snmp/cpuUsed` - 设备CPU使用率
- `GET /snmp/memUsed` - 设备内存使用率
- `GET /snmp/interface` - 设备网口信息

### 任务管理 / Task Management
- `GET /task` - 定时任务列表
- `POST /task` - 添加定时任务
- `PUT /task` - 修改定时任务
- `DELETE /task` - 删除定时任务
- `POST /task_once` - 执行一次任务

## 使用示例 / Usage Examples

### 添加设备 / Add Device

```python
# 添加SNMP设备
device_data = {
    "name": "Switch-01",
    "ip": "192.168.1.100",
    "brand": "Cisco",
    "model": "WS-C2960-24TC-L",
    "key_id": 1  # SNMP凭证ID
}
```

### 创建监控任务 / Create Monitoring Task

```python
# 创建CPU监控任务
task_data = {
    "name": "CPU监控",
    "group": "system",
    "exec_strategy": "interval",
    "expression": "*/5 * * * *",  # 每5分钟执行
    "temp_id": 1,  # 监控模板ID
    "is_active": True
}
```

## 开发指南 / Development Guide

### 项目结构 / Project Structure

```
bbw_api/
├── apps/                    # 应用模块
│   ├── cmdb/               # 设备管理模块
│   ├── system/             # 系统管理模块
│   └── user/               # 用户管理模块
├── common/                 # 公共组件
├── config/                 # 配置文件
├── db/                     # 数据库连接
├── models/                 # 数据模型
├── utils/                  # 工具类
└── main.py                 # 应用入口
```

### 添加新的SNMP监控项 / Adding New SNMP Monitoring Items

1. 在`models/cmdb.py`中定义新的MIB模型
2. 在`apps/cmdb/schemas/`中添加对应的Schema
3. 在`apps/cmdb/curd/`中实现CRUD操作
4. 在`apps/cmdb/`中添加API视图

## 贡献指南 / Contributing

### 中文
1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

### English
1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 许可证 / License

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 更新日志 / Changelog

### v1.0.0 (2024-01-01)
- 初始版本发布
- 支持基本的设备管理和SNMP监控功能

### v1.0.0 (2024-01-01)
- Initial release
- Support basic device management and SNMP monitoring features
