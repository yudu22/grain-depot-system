"""
粮库物资管理系统 - 主程序
"""
from flask import Flask, render_template, request, redirect, url_for, send_file
import models
import config
from utils.export_excel import export_stock_report, export_inout_report

app = Flask(__name__)


# ========================================
# 全局上下文：所有页面都能用这些变量
# ========================================
@app.context_processor
def inject_config():
    return {
        'warehouses': models.get_warehouses(),   # 从数据库读仓号
        'grain_types': config.GRAIN_TYPES,
        'change_types': config.MATERIAL_CHANGE_TYPES,
    }


# ========================================
# 首页 - 数据看板
# ========================================

@app.route('/')
def index():
    stock_list = models.get_stock_summary()
    material_list = models.get_material_list()
    total_stock = sum(s['current_stock'] for s in stock_list)
    low_stock_count = sum(1 for m in material_list if m['is_low_stock'])
    alert_count = len(models.get_alert_logs())
    return render_template('index.html',
                           stock_list=stock_list,
                           material_list=material_list,
                           total_stock=round(total_stock, 2),
                           low_stock_count=low_stock_count,
                           alert_count=alert_count)


# ========================================
# 粮食入库
# ========================================

@app.route('/grain-in', methods=['GET', 'POST'])
def grain_in():
    if request.method == 'POST':
        models.add_grain_in(
            grain_type=request.form['grain_type'],
            quantity=float(request.form['quantity']),
            source=request.form['source'],
            warehouse_no=request.form['warehouse_no'],
            moisture=float(request.form.get('moisture', 0) or 0),
            impurity=float(request.form.get('impurity', 0) or 0),
            operator=request.form['operator'],
            in_date=request.form['in_date'],
            remark=request.form.get('remark', '')
        )
        return redirect(url_for('grain_in'))
    records = models.get_grain_in_list()
    return render_template('grain_in.html', records=records)


# ========================================
# 粮食出库
# ========================================

@app.route('/grain-out', methods=['GET', 'POST'])
def grain_out():
    message = None
    message_type = None
    if request.method == 'POST':
        success, msg = models.add_grain_out(
            grain_type=request.form['grain_type'],
            quantity=float(request.form['quantity']),
            destination=request.form['destination'],
            warehouse_no=request.form['warehouse_no'],
            operator=request.form['operator'],
            out_date=request.form['out_date'],
            remark=request.form.get('remark', '')
        )
        message = msg
        message_type = 'success' if success else 'error'
    records = models.get_grain_out_list()
    stock_data = {}
    for r in records:
        if r['warehouse_no'] not in stock_data:
            stock_data[r['warehouse_no']] = models.get_stock_by_warehouse(r['warehouse_no'])
    return render_template('grain_out.html', records=records, message=message,
                           message_type=message_type, stock_data=stock_data)


# ========================================
# 库存查询
# ========================================

@app.route('/stock')
def stock():
    stock_list = models.get_stock_summary()
    warehouses = {}
    for s in stock_list:
        if s['warehouse_no'] not in warehouses:
            warehouses[s['warehouse_no']] = []
        warehouses[s['warehouse_no']].append(s)
    return render_template('stock.html', stock_list=stock_list, warehouses=warehouses)


# ========================================
# 物资管理
# ========================================

@app.route('/material', methods=['GET', 'POST'])
def material():
    if request.method == 'POST':
        models.add_material_log(
            material_id=int(request.form['material_id']),
            type_=request.form['type'],
            quantity=int(request.form['quantity']),
            operator=request.form['operator'],
            remark=request.form.get('remark', '')
        )
        return redirect(url_for('material'))
    material_list = models.get_material_list()
    logs = models.get_material_logs()
    return render_template('material.html', material_list=material_list, logs=logs)


# ========================================
# 报表统计
# ========================================

@app.route('/report')
def report():
    stock_list = models.get_stock_summary()
    in_list = models.get_grain_in_list()
    out_list = models.get_grain_out_list()
    return render_template('report.html', stock_list=stock_list, in_list=in_list, out_list=out_list)


# ========================================
# Excel 导出
# ========================================

@app.route('/export/stock')
def export_stock():
    filepath = export_stock_report(models.get_stock_summary())
    return send_file(filepath, as_attachment=True, download_name='库存报表.xlsx')


@app.route('/export/inout')
def export_inout():
    filepath = export_inout_report(models.get_grain_in_list(), models.get_grain_out_list())
    return send_file(filepath, as_attachment=True, download_name='出入库明细.xlsx')


# ========================================
# 环境监测
# ========================================

@app.route('/environment')
def environment():
    logs = models.get_environment_logs()
    alert_logs = models.get_alert_logs()
    return render_template('environment.html', logs=logs, alert_logs=alert_logs)


# ========================================
# 库点管理
# ========================================

@app.route('/warehouse', methods=['GET', 'POST'])
def warehouse():
    message = None
    message_type = None
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            success, msg = models.add_warehouse(
                name=request.form['name'].strip(),
                location=request.form.get('location', '').strip(),
                remark=request.form.get('remark', '').strip()
            )
            message = msg
            message_type = 'success' if success else 'error'
        elif action == 'delete':
            success, msg = models.delete_warehouse(int(request.form['id']))
            message = msg
            message_type = 'success' if success else 'error'
        return redirect(url_for('warehouse'))
    wh_list = models.get_warehouses()
    return render_template('warehouse.html', wh_list=wh_list, message=message, message_type=message_type)


# ========================================
# 启动
# ========================================

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
