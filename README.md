# 粮库物资管理系统

面向粮库日常业务管理的信息化系统，实现粮食出入库、库存查询、物资台账、环境监测、报表统计等功能。

## 技术栈

- **后端**：Python + Flask
- **数据库**：MySQL
- **前端**：HTML + CSS + JavaScript
- **报表**：openpyxl（Excel 导出）

## 功能模块

| 模块 | 功能 |
|------|------|
| 📥 粮食入库 | 品种/数量/来源/仓号/水分/杂质登记 |
| 📤 粮食出库 | 出库登记 + 库存不足自动拦截 |
| 📦 库存查询 | 分仓号实时库存展示 |
| 🔧 物资管理 | 器材/药剂/设备台账 + 变动记录 + 低库存预警 |
| 🌡️ 环境监测 | 仓房温湿度记录 + 超阈值预警 |
| 📋 报表统计 | 出入库汇总 + 一键导出 Excel |
| 🏭 库点管理 | 网页端动态增删仓号 |

## 快速启动

### 1. 准备环境

```bash
pip install flask pymysql openpyxl
```

### 2. 创建数据库

用 `sql/init_db.sql` 在 MySQL 中初始化数据库：

```sql
source sql/init_db.sql;
```

或使用 Navicat 右键运行 SQL 文件。

### 3. 配置数据库连接

修改 `config.py`，填入你的 MySQL 密码：

```python
MYSQL_CONFIG = {
    'host': '127.0.0.1',
    'port': 3306,
    'user': 'root',
    'password': '你的密码',   # 👈 改这里
    'database': 'grain_depot',
    'charset': 'utf8mb4',
}
```

### 4. 启动

```bash
python app.py
```

浏览器打开 `http://127.0.0.1:5000`

## 项目结构

```
├── app.py                    # Flask 主程序
├── config.py                 # 配置文件（数据库、仓号、品种）
├── models.py                 # 数据库操作层
├── sql/
│   └── init_db.sql           # MySQL 建表 + 测试数据
├── utils/
│   └── export_excel.py       # Excel 报表导出
├── templates/                # 前端页面
│   ├── base.html             # 公共布局
│   ├── index.html            # 数据看板
│   ├── grain_in.html         # 粮食入库
│   ├── grain_out.html        # 粮食出库
│   ├── stock.html            # 库存查询
│   ├── material.html         # 物资管理
│   ├── environment.html      # 环境监测
│   ├── report.html           # 报表统计
│   └── warehouse.html        # 库点管理
└── static/
    └── css/
        └── style.css         # 统一样式
```

## 作者

个人项目 · 仅供学习参考
