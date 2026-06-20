"""
Excel 导出工具
"""
import os
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from config import BASE_DIR


def _style_sheet(ws, headers, data, title):
    """统一设置表格样式"""
    # 标题行合并
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))
    title_cell = ws.cell(row=1, column=1, value=title)
    title_cell.font = Font(name='微软雅黑', size=16, bold=True)
    title_cell.alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 40

    # 表头
    header_font = Font(name='微软雅黑', size=11, bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='2F5496', end_color='2F5496', fill_type='solid')
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=3, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[3].height = 30

    # 数据行
    thin_border = Border(
        left=Side(style='thin'), right=Side(style='thin'),
        top=Side(style='thin'), bottom=Side(style='thin')
    )
    for row_idx, row_data in enumerate(data, 4):
        for col_idx, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.font = Font(name='微软雅黑', size=10)
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = thin_border

    # 列宽自适应（跳过合并单元格）
    from openpyxl.utils import get_column_letter
    for col_idx in range(1, len(headers) + 1):
        max_length = max(len(str(ws.cell(row=r, column=col_idx).value or '')) for r in range(3, len(data) + 4))
        col_letter = get_column_letter(col_idx)
        ws.column_dimensions[col_letter].width = min(max_length + 8, 30)


def export_stock_report(stock_list):
    """导出库存报表"""
    wb = Workbook()
    ws = wb.active
    ws.title = '库存报表'

    headers = ['仓号', '粮食品种', '入库总量(吨)', '出库总量(吨)', '当前库存(吨)']
    data = [[s['warehouse_no'], s['grain_type'], s['total_in'], s['total_out'], s['current_stock']]
            for s in stock_list]
    _style_sheet(ws, headers, data, f'粮库库存报表（生成时间：{datetime.now().strftime("%Y-%m-%d %H:%M")}）')

    filepath = os.path.join(BASE_DIR, 'temp_report.xlsx')
    wb.save(filepath)
    return filepath


def export_inout_report(in_list, out_list):
    """导出出入库明细"""
    wb = Workbook()

    # 入库明细
    ws_in = wb.active
    ws_in.title = '入库明细'
    headers_in = ['日期', '品种', '数量(吨)', '来源', '仓号', '水分(%)', '杂质(%)', '经办人', '备注']
    data_in = [[r['in_date'], r['grain_type'], r['quantity'], r['source'], r['warehouse_no'],
                r['moisture'], r['impurity'], r['operator'], r['remark']] for r in in_list]
    _style_sheet(ws_in, headers_in, data_in, '粮食入库明细')

    # 出库明细
    ws_out = wb.create_sheet('出库明细')
    headers_out = ['日期', '品种', '数量(吨)', '去向', '仓号', '经办人', '备注']
    data_out = [[r['out_date'], r['grain_type'], r['quantity'], r['destination'], r['warehouse_no'],
                 r['operator'], r['remark']] for r in out_list]
    _style_sheet(ws_out, headers_out, data_out, '粮食出库明细')

    filepath = os.path.join(BASE_DIR, 'temp_report.xlsx')
    wb.save(filepath)
    return filepath
