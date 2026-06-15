"""Export recommendations to Excel."""
import os
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from app.data.models import StudentProfile


def export_to_excel(recommendations: list, profile: StudentProfile,
                    output_dir: str = '') -> str:
    """Export recommendation list to Excel file. Returns file path."""
    wb = Workbook()
    ws = wb.active
    ws.title = '志愿推荐表'

    header_font = Font(bold=True, size=12, color='FFFFFF')
    header_fill = PatternFill(start_color='2B579A', end_color='2B579A', fill_type='solid')
    chong_fill = PatternFill(start_color='FFF2CC', end_color='FFF2CC', fill_type='solid')
    wen_fill = PatternFill(start_color='D9EAD3', end_color='D9EAD3', fill_type='solid')
    bao_fill = PatternFill(start_color='D9D9E9', end_color='D9D9E9', fill_type='solid')
    thin_border = Border(
        left=Side(style='thin'), right=Side(style='thin'),
        top=Side(style='thin'), bottom=Side(style='thin')
    )

    ws.merge_cells('A1:I1')
    title_cell = ws['A1']
    title_cell.value = f'河南高考志愿推荐表 — {profile.category} {profile.score}分 位次{profile.rank}名'
    title_cell.font = Font(bold=True, size=14, color='2B579A')
    title_cell.alignment = Alignment(horizontal='center')

    ws.merge_cells('A2:I2')
    ws['A2'].value = f'生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M")}'
    ws['A2'].alignment = Alignment(horizontal='center')

    headers = ['梯度', '院校名称', '专业名称', '院校层次', '所在城市', '去年最低分',
               '去年最低位次', '学历绑定指数', '推荐理由']
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=4, column=col, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = thin_border

    for i, rec in enumerate(recommendations):
        row = 5 + i
        fill = {'冲': chong_fill, '稳': wen_fill, '保': bao_fill}.get(rec.category, None)
        values = [
            rec.category, rec.school_name, rec.major_name, rec.school_level,
            rec.city, rec.last_year_score, rec.last_year_rank,
            f'{rec.degree_binding}分', rec.reason
        ]
        for col, val in enumerate(values, 1):
            cell = ws.cell(row=row, column=col, value=val)
            cell.border = thin_border
            if fill:
                cell.fill = fill
            cell.alignment = Alignment(vertical='center', wrap_text=(col == 9))

    widths = [6, 22, 22, 8, 8, 10, 10, 12, 50]
    for col, w in enumerate(widths, 1):
        ws.column_dimensions[ws.cell(row=4, column=col).column_letter].width = w

    ws.freeze_panes = 'A5'

    os.makedirs(output_dir or os.path.expanduser('~/Desktop'), exist_ok=True)
    output_path = os.path.join(
        output_dir or os.path.expanduser('~/Desktop'),
        f'河南高考志愿推荐_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    )
    wb.save(output_path)
    return output_path
