from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill


HEADER_FILL = PatternFill(fill_type="solid", start_color="1F4E78", end_color="1F4E78")
HEADER_FONT = Font(color="FFFFFF", bold=True)
WRAP_ALIGNMENT = Alignment(vertical="top", wrap_text=True)


def export_results_to_excel(results, prompt: str, model_name: str, save_path: Path) -> None:
    workbook = Workbook()

    summary_sheet = workbook.active
    summary_sheet.title = "Summary"
    summary_sheet.append(["字段", "值"])
    summary_sheet.append(["模型", model_name])
    summary_sheet.append(["提示词", prompt])
    summary_sheet.append(["总图片数", len(results)])
    summary_sheet.append(["成功数量", sum(item["status"] == "success" for item in results)])
    summary_sheet.append(["失败数量", sum(item["status"] == "error" for item in results)])

    result_sheet = workbook.create_sheet("Results")
    headers = ["文件名", "相对路径", "状态", "AI 生成内容", "错误信息"]
    result_sheet.append(headers)

    for item in results:
        result_sheet.append(
            [
                item["filename"],
                item["relative_path"],
                item["status"],
                item["generated_text"],
                item["error"],
            ]
        )

    for sheet in (summary_sheet, result_sheet):
        for cell in sheet[1]:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT
        for column_cells in sheet.columns:
            column_letter = column_cells[0].column_letter
            max_length = max(len(str(cell.value or "")) for cell in column_cells)
            sheet.column_dimensions[column_letter].width = min(max(max_length + 2, 14), 60)
        for row in sheet.iter_rows():
            for cell in row:
                cell.alignment = WRAP_ALIGNMENT

    save_path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(save_path)
