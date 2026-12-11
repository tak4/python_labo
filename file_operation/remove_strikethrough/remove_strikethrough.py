import argparse
from copy import copy
import openpyxl
from openpyxl.utils import range_boundaries
from openpyxl.cell.rich_text import CellRichText
from pathlib import Path

def remove_strikethrough(input_wb_name: str, 
               input_ws_name: str, 
               top_left_cell: str, 
               down_right_cell: str, 
               output_dir: str):

    input_wb_path = Path(input_wb_name).resolve()
    output_dir_path = Path(output_dir).resolve()
    output_dir_path.mkdir(exist_ok=True)
    output_path = output_dir_path / f"remove_{input_ws_name}_{input_wb_path.name}"

    input_wb = openpyxl.load_workbook(input_wb_path, data_only=True, rich_text=True) # Excelファイルの読み込み
    input_ws = input_wb[input_ws_name] # シートの取得

    output_wb = openpyxl.Workbook()
    output_ws = output_wb.active
    output_ws.title = 'remove'

    min_col, min_row, max_col, max_row = range_boundaries(
        f"{top_left_cell}:{down_right_cell}"
    )

    for row in input_ws.iter_rows(
        min_row=min_row,
        max_row=max_row,
        min_col=min_col,
        max_col=max_col,
    ):
        for cell in row:
            # セルの座標と値を確認するために表示
            print(cell.coordinate, cell.value)

            # セルに格納されている値を取得
            value = cell.value

            # リッチテキストかどうかを判定
            # リッチテキストでは、文字列の一部だけに書式を設定できる
            if isinstance(value, CellRichText):
                kept = []

                for item in value:
                    if isinstance(item, str):
                        kept.append(item)
                        continue

                    if item.font.strike is not True:
                        kept.append(item)
                        continue

                    # 取り消し線付きの文字列から改行だけを抽出
                    line_breaks = "".join(
                        char for char in item.text if char in "\r\n"
                    )
                    if line_breaks:
                        kept.append(line_breaks)

                output_value = CellRichText(kept)

            # リッチテキストではない場合
            elif cell.font.strike is not True:
                # 取り消し線がないセルの値をそのまま使用する
                output_value = value

            # セル全体に取り消し線が設定されている場合
            else:
                output_value = None

            output_cell = output_ws.cell(
                row=cell.row,
                column=cell.column,
                value=output_value,
            )
            # セルの折り返しなど、書式のコピー
            output_cell.alignment = copy(cell.alignment)

    # Excel ワークブック保存
    output_wb.save(output_path)


def main():
    parser = argparse.ArgumentParser(description="")
    parser.add_argument("--wb", type=str, default="./input/wb.xlsx", help="入力ワークブック名")
    parser.add_argument("--ws", type=str, default="data", help="入力ワークブックのシート名")
    parser.add_argument("--top_left_cell", type=str, default="B3", help="左上セル")
    parser.add_argument("--down_right_cell", type=str, default="I12", help="右下セル")
    parser.add_argument("--output_dir", type=str, default="./output", help="出力先ディレクトリ")

    args = parser.parse_args()

    remove_strikethrough(args.wb, 
               args.ws, 
               args.top_left_cell, 
               args.down_right_cell, 
               args.output_dir)


if __name__ == "__main__":
    main()
