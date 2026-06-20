"""
配置文件模板
使用前请重命名为 config.py 并填入你的 MySQL 密码
"""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# MySQL 连接信息
MYSQL_CONFIG = {
    'host': '127.0.0.1',
    'port': 3306,
    'user': 'root',
    'password': '',          # 👈 改成你的 MySQL 密码
    'database': 'grain_depot',
    'charset': 'utf8mb4',
}

# 粮食品种列表
GRAIN_TYPES = ['玉米', '水稻', '大豆', '小麦']

# 物资变动类型
MATERIAL_CHANGE_TYPES = ['入库', '领用', '归还', '报废']
