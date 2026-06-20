"""
数据库操作层 —— 所有 SQL 都写在这里，方便统一管理
"""
import pymysql
from datetime import datetime
import config


class DB:
    """轻量数据库包装，让 PyMySQL 用起来像 SQLite 一样简单"""

    def __init__(self):
        self.conn = pymysql.connect(
            host=config.MYSQL_CONFIG['host'],
            port=config.MYSQL_CONFIG['port'],
            user=config.MYSQL_CONFIG['user'],
            password=config.MYSQL_CONFIG['password'],
            database=config.MYSQL_CONFIG['database'],
            charset=config.MYSQL_CONFIG['charset'],
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=False
        )
        self.cur = self.conn.cursor()

    def execute(self, sql, params=None):
        return self.cur.execute(sql, params)

    def fetchone(self):
        return self.cur.fetchone()

    def fetchall(self):
        return self.cur.fetchall()

    def commit(self):
        self.conn.commit()

    def close(self):
        self.cur.close()
        self.conn.close()


def get_db():
    """获取数据库连接"""
    return DB()


# ========================================
# 粮食入库
# ========================================

def add_grain_in(grain_type, quantity, source, warehouse_no, moisture, impurity, operator, in_date, remark=''):
    conn = get_db()
    conn.execute(
        '''INSERT INTO grain_in (grain_type, quantity, source, warehouse_no,
            moisture, impurity, operator, in_date, remark)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)''',
        (grain_type, quantity, source, warehouse_no, moisture, impurity, operator, in_date, remark))
    conn.commit()
    conn.close()


def get_grain_in_list():
    """获取所有入库记录"""
    conn = get_db()
    conn.execute('SELECT * FROM grain_in ORDER BY in_date DESC')
    rows = conn.fetchall()
    conn.close()
    return rows


# ========================================
# 粮食出库（含库存校验）
# ========================================

def get_stock_by_warehouse(warehouse_no):
    """查某个仓号的当前库存（入库总量 - 出库总量）"""
    conn = get_db()
    conn.execute(
        'SELECT COALESCE(SUM(quantity), 0) as total FROM grain_in WHERE warehouse_no = %s', (warehouse_no,)
    )
    total_in = conn.fetchone()['total']
    conn.execute(
        'SELECT COALESCE(SUM(quantity), 0) as total FROM grain_out WHERE warehouse_no = %s', (warehouse_no,)
    )
    total_out = conn.fetchone()['total']
    conn.close()
    return total_in - total_out


def add_grain_out(grain_type, quantity, destination, warehouse_no, operator, out_date, remark=''):
    """出库登记，返回 (success, message)"""
    current_stock = get_stock_by_warehouse(warehouse_no)
    if quantity > current_stock:
        return False, f'库存不足！当前 {warehouse_no} 仓库存为 {current_stock} 吨，出库 {quantity} 吨超出可用量'
    conn = get_db()
    conn.execute(
        '''INSERT INTO grain_out (grain_type, quantity, destination, warehouse_no,
            operator, out_date, remark)
            VALUES (%s, %s, %s, %s, %s, %s, %s)''',
        (grain_type, quantity, destination, warehouse_no, operator, out_date, remark))
    conn.commit()
    conn.close()
    return True, '出库登记成功'


def get_grain_out_list():
    """获取所有出库记录"""
    conn = get_db()
    conn.execute('SELECT * FROM grain_out ORDER BY out_date DESC')
    rows = conn.fetchall()
    conn.close()
    return rows


# ========================================
# 库存查询
# ========================================

def get_stock_summary():
    """所有仓的库存概览"""
    conn = get_db()
    conn.execute('''
        SELECT warehouse_no, grain_type,
               SUM(quantity) as total_in
        FROM grain_in
        GROUP BY warehouse_no, grain_type
        ORDER BY warehouse_no
    ''')
    rows = conn.fetchall()
    summary = []
    for r in rows:
        conn.execute(
            'SELECT COALESCE(SUM(quantity), 0) as total FROM grain_out WHERE warehouse_no = %s AND grain_type = %s',
            (r['warehouse_no'], r['grain_type'])
        )
        out_qty = conn.fetchone()['total']
        stock = r['total_in'] - out_qty
        summary.append({
            'warehouse_no': r['warehouse_no'],
            'grain_type': r['grain_type'],
            'total_in': round(r['total_in'], 2),
            'total_out': round(out_qty, 2),
            'current_stock': round(stock, 2)
        })
    conn.close()
    return summary


# ========================================
# 物资管理
# ========================================

def get_material_list():
    """获取物资列表（含低库存预警标记）"""
    conn = get_db()
    conn.execute('SELECT * FROM material ORDER BY id')
    rows = conn.fetchall()
    conn.close()
    for r in rows:
        r['is_low_stock'] = r['quantity'] <= r['safe_stock']
    return rows


def add_material_log(material_id, type_, quantity, operator, remark=''):
    """新增物资变动记录，同时更新物资库存数量"""
    conn = get_db()
    conn.execute(
        '''INSERT INTO material_log (material_id, type, quantity, operator, change_date, remark)
            VALUES (%s, %s, %s, %s, %s, %s)''',
        (material_id, type_, quantity, operator, datetime.now().strftime('%Y-%m-%d'), remark))
    # 更新物资库存
    if type_ in ('入库', '归还'):
        conn.execute('UPDATE material SET quantity = quantity + %s WHERE id = %s', (quantity, material_id))
    elif type_ in ('领用', '报废'):
        conn.execute('UPDATE material SET quantity = quantity - %s WHERE id = %s', (quantity, material_id))
    conn.commit()
    conn.close()


def get_material_logs(material_id=None):
    """获取物资变动记录"""
    conn = get_db()
    if material_id:
        conn.execute('''
            SELECT ml.*, m.name as material_name
            FROM material_log ml
            LEFT JOIN material m ON ml.material_id = m.id
            WHERE ml.material_id = %s
            ORDER BY ml.change_date DESC
        ''', (material_id,))
    else:
        conn.execute('''
            SELECT ml.*, m.name as material_name
            FROM material_log ml
            LEFT JOIN material m ON ml.material_id = m.id
            ORDER BY ml.change_date DESC
        ''')
    rows = conn.fetchall()
    conn.close()
    return rows


# ========================================
# 环境监测
# ========================================

def get_environment_logs(warehouse_no=None, limit=50):
    """获取环境监测记录"""
    conn = get_db()
    if warehouse_no:
        conn.execute(
            'SELECT * FROM environment_log WHERE warehouse_no = %s ORDER BY record_time DESC LIMIT %s',
            (warehouse_no, limit)
        )
    else:
        conn.execute(
            'SELECT * FROM environment_log ORDER BY record_time DESC LIMIT %s', (limit,)
        )
    rows = conn.fetchall()
    conn.close()
    return rows


def get_alert_logs():
    """获取预警记录"""
    conn = get_db()
    conn.execute('SELECT * FROM environment_log WHERE is_alert = 1 ORDER BY record_time DESC')
    rows = conn.fetchall()
    conn.close()
    return rows


# ========================================
# 仓号库点管理
# ========================================

def get_warehouses():
    """获取所有仓号"""
    conn = get_db()
    conn.execute('SELECT * FROM warehouse ORDER BY name')
    rows = conn.fetchall()
    conn.close()
    return rows


def add_warehouse(name, location='', remark=''):
    """添加仓号，返回 (success, message)"""
    conn = get_db()
    conn.execute('SELECT COUNT(*) as cnt FROM warehouse WHERE name = %s', (name,))
    if conn.fetchone()['cnt'] > 0:
        conn.close()
        return False, f'仓号 {name} 已存在'
    conn.execute('INSERT INTO warehouse (name, location, remark) VALUES (%s, %s, %s)',
                 (name, location, remark))
    conn.commit()
    conn.close()
    return True, f'仓号 {name} 添加成功'


def delete_warehouse(warehouse_id):
    """删除仓号，返回 (success, message)"""
    conn = get_db()
    conn.execute('SELECT name FROM warehouse WHERE id = %s', (warehouse_id,))
    wh = conn.fetchone()
    if not wh:
        conn.close()
        return False, '仓号不存在'
    name = wh['name']
    # 检查是否有粮食库存
    conn.execute('SELECT COALESCE(SUM(quantity),0) as total FROM grain_in WHERE warehouse_no = %s', (name,))
    total_in = conn.fetchone()['total']
    conn.execute('SELECT COALESCE(SUM(quantity),0) as total FROM grain_out WHERE warehouse_no = %s', (name,))
    total_out = conn.fetchone()['total']
    if total_in - total_out > 0:
        conn.close()
        return False, f'仓号 {name} 还有库存粮，不能删除'
    conn.execute('DELETE FROM warehouse WHERE id = %s', (warehouse_id,))
    conn.commit()
    conn.close()
    return True, f'仓号 {name} 已删除'
