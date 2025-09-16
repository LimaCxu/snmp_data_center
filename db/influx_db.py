from .influxDatabase import InfluxDataBase

from config.conf import settings

server_URL = settings.INFLUXDB_HOST
token = settings.INFLUXDB_TOKEN
org = settings.INFLUXDB_ORG
Influx = InfluxDataBase(server_URL, token, org)
