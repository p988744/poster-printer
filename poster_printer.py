#!/usr/bin/env python3
"""
大圖分割列印工具
將圖片依指定尺寸等比縮放後，分割成多張 A4 大小的 PDF 頁面
"""

import argparse
import math
from pathlib import Path
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas


# A4 尺寸 (mm)
A4_WIDTH_MM = 210
A4_HEIGHT_MM = 297

# 列印邊界 (mm) - 大多數印表機無法列印到邊緣
DEFAULT_MARGIN_MM = 5

# 重疊區域 (mm) - 方便拼接時對齊
DEFAULT_OVERLAP_MM = 10


def calculate_scaled_size(
    original_width: int,
    original_height: int,
    target_width_mm: float = None,
    target_height_mm: float = None
) -> tuple[float, float]:
    """
    計算等比縮放後的尺寸
    
    Args:
        original_width: 原始圖片寬度 (像素)
        original_height: 原始圖片高度 (像素)
        target_width_mm: 目標寬度 (mm)，與 target_height_mm 擇一指定
        target_height_mm: 目標高度 (mm)，與 target_width_mm 擇一指定
    
    Returns:
        (scaled_width_mm, scaled_height_mm): 縮放後的尺寸 (mm)
    """
    aspect_ratio = original_width / original_height
    
    if target_width_mm is not None and target_height_mm is not None:
        # 兩者都指定時，以較小的縮放比例為準（確保圖片完整顯示）
        scale_by_width = target_width_mm / original_width
        scale_by_height = target_height_mm / original_height
        if scale_by_width < scale_by_height:
            return target_width_mm, target_width_mm / aspect_ratio
        else:
            return target_height_mm * aspect_ratio, target_height_mm
    elif target_width_mm is not None:
        return target_width_mm, target_width_mm / aspect_ratio
    elif target_height_mm is not None:
        return target_height_mm * aspect_ratio, target_height_mm
    else:
        raise ValueError("必須指定 target_width_mm 或 target_height_mm")


def split_image_to_pdf(
    image_path: str,
    output_path: str,
    target_width_mm: float = None,
    target_height_mm: float = None,
    margin_mm: float = DEFAULT_MARGIN_MM,
    overlap_mm: float = DEFAULT_OVERLAP_MM,
    dpi: int = 150
):
    """
    將圖片分割成多張 A4 PDF 頁面
    
    Args:
        image_path: 輸入圖片路徑
        output_path: 輸出 PDF 路徑
        target_width_mm: 目標總寬度 (mm)
        target_height_mm: 目標總高度 (mm)
        margin_mm: 頁面邊界 (mm)
        overlap_mm: 頁面重疊區域 (mm)，方便拼接
        dpi: 輸出解析度
    """
    # 載入圖片
    img = Image.open(image_path)
    original_width, original_height = img.size
    
    print(f"原始圖片尺寸: {original_width} x {original_height} 像素")
    
    # 計算縮放後的實際尺寸
    scaled_width_mm, scaled_height_mm = calculate_scaled_size(
        original_width, original_height,
        target_width_mm, target_height_mm
    )
    
    print(f"目標輸出尺寸: {scaled_width_mm:.1f} x {scaled_height_mm:.1f} mm")
    
    # 計算可用的列印區域
    printable_width_mm = A4_WIDTH_MM - 2 * margin_mm
    printable_height_mm = A4_HEIGHT_MM - 2 * margin_mm
    
    # 考慮重疊後，每頁實際覆蓋的區域
    effective_width_mm = printable_width_mm - overlap_mm
    effective_height_mm = printable_height_mm - overlap_mm
    
    # 計算需要的頁數
    cols = math.ceil((scaled_width_mm - overlap_mm) / effective_width_mm)
    rows = math.ceil((scaled_height_mm - overlap_mm) / effective_height_mm)
    
    # 確保至少 1 頁
    cols = max(1, cols)
    rows = max(1, rows)
    
    total_pages = cols * rows
    print(f"將分割成 {cols} 列 x {rows} 行 = {total_pages} 頁")
    
    # 計算像素與 mm 的轉換比例
    px_per_mm = original_width / scaled_width_mm
    
    # 建立 PDF
    c = canvas.Canvas(output_path, pagesize=A4)
    
    page_num = 0
    for row in range(rows):
        for col in range(cols):
            page_num += 1
            
            # 計算這一頁對應的原圖區域 (mm)
            start_x_mm = col * effective_width_mm
            start_y_mm = row * effective_height_mm
            
            # 這一頁要顯示的區域寬高
            page_content_width_mm = min(printable_width_mm, scaled_width_mm - start_x_mm)
            page_content_height_mm = min(printable_height_mm, scaled_height_mm - start_y_mm)
            
            # 轉換為像素座標
            crop_x = int(start_x_mm * px_per_mm)
            crop_y = int(start_y_mm * px_per_mm)
            crop_width = int(page_content_width_mm * px_per_mm)
            crop_height = int(page_content_height_mm * px_per_mm)
            
            # 確保不超出圖片範圍
            crop_x = min(crop_x, original_width - 1)
            crop_y = min(crop_y, original_height - 1)
            crop_width = min(crop_width, original_width - crop_x)
            crop_height = min(crop_height, original_height - crop_y)
            
            # 裁切圖片
            cropped = img.crop((
                crop_x,
                crop_y,
                crop_x + crop_width,
                crop_y + crop_height
            ))
            
            # 暫存裁切後的圖片
            temp_path = f"/tmp/tile_{row}_{col}.png"
            cropped.save(temp_path, dpi=(dpi, dpi))
            
            # 在 PDF 頁面上繪製
            # reportlab 的座標系統是從左下角開始，但我們希望圖片從左上角開始
            # 所以 y 座標要從頁面頂部往下算
            x_pos = margin_mm * mm
            y_pos = (A4_HEIGHT_MM - margin_mm - page_content_height_mm) * mm
            
            c.drawImage(
                temp_path,
                x_pos,
                y_pos,
                width=page_content_width_mm * mm,
                height=page_content_height_mm * mm
            )
            
            # 加入頁碼和位置標記
            c.setFont("Helvetica", 8)
            c.drawString(
                margin_mm * mm,
                10 * mm,
                f"Page {page_num}/{total_pages} - Position: Row {row + 1}, Col {col + 1}"
            )
            
            # 加入對齊標記（四角的小十字）
            mark_size = 3 * mm
            c.setStrokeColorRGB(0.5, 0.5, 0.5)
            c.setLineWidth(0.5)
            
            # 左上角標記
            c.line(margin_mm * mm - mark_size, (A4_HEIGHT_MM - margin_mm) * mm,
                   margin_mm * mm + mark_size, (A4_HEIGHT_MM - margin_mm) * mm)
            c.line(margin_mm * mm, (A4_HEIGHT_MM - margin_mm) * mm - mark_size,
                   margin_mm * mm, (A4_HEIGHT_MM - margin_mm) * mm + mark_size)
            
            # 右上角標記
            c.line((A4_WIDTH_MM - margin_mm) * mm - mark_size, (A4_HEIGHT_MM - margin_mm) * mm,
                   (A4_WIDTH_MM - margin_mm) * mm + mark_size, (A4_HEIGHT_MM - margin_mm) * mm)
            c.line((A4_WIDTH_MM - margin_mm) * mm, (A4_HEIGHT_MM - margin_mm) * mm - mark_size,
                   (A4_WIDTH_MM - margin_mm) * mm, (A4_HEIGHT_MM - margin_mm) * mm + mark_size)
            
            # 左下角標記
            c.line(margin_mm * mm - mark_size, margin_mm * mm,
                   margin_mm * mm + mark_size, margin_mm * mm)
            c.line(margin_mm * mm, margin_mm * mm - mark_size,
                   margin_mm * mm, margin_mm * mm + mark_size)
            
            # 右下角標記
            c.line((A4_WIDTH_MM - margin_mm) * mm - mark_size, margin_mm * mm,
                   (A4_WIDTH_MM - margin_mm) * mm + mark_size, margin_mm * mm)
            c.line((A4_WIDTH_MM - margin_mm) * mm, margin_mm * mm - mark_size,
                   (A4_WIDTH_MM - margin_mm) * mm, margin_mm * mm + mark_size)
            
            c.showPage()
            print(f"  已處理第 {page_num} 頁 (Row {row + 1}, Col {col + 1})")
    
    c.save()
    print(f"\n完成！輸出檔案: {output_path}")
    print(f"\n拼接提示:")
    print(f"  - 每頁有 {overlap_mm}mm 的重疊區域，方便對齊")
    print(f"  - 頁面四角有對齊標記")
    print(f"  - 從左上角 (Row 1, Col 1) 開始，由左至右、由上至下拼接")


def main():
    parser = argparse.ArgumentParser(
        description="大圖分割列印工具 - 將圖片分割成多張 A4 頁面",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用範例:
  # 指定寬度為 500mm（約 50cm）
  python poster_printer.py image.jpg -w 500

  # 指定高度為 800mm（約 80cm）
  python poster_printer.py image.jpg -H 800

  # 同時指定寬高（會保持比例，取較小的縮放比例）
  python poster_printer.py image.jpg -w 500 -H 800

  # 自訂邊界和重疊區域
  python poster_printer.py image.jpg -w 500 -m 10 -o 15

  # 指定輸出檔名
  python poster_printer.py image.jpg -w 500 -O my_poster.pdf
        """
    )
    
    parser.add_argument("image", help="輸入圖片路徑")
    parser.add_argument("-w", "--width", type=float, help="目標寬度 (mm)")
    parser.add_argument("-H", "--height", type=float, help="目標高度 (mm)")
    parser.add_argument("-m", "--margin", type=float, default=DEFAULT_MARGIN_MM,
                        help=f"頁面邊界 (mm)，預設 {DEFAULT_MARGIN_MM}mm")
    parser.add_argument("-o", "--overlap", type=float, default=DEFAULT_OVERLAP_MM,
                        help=f"頁面重疊區域 (mm)，預設 {DEFAULT_OVERLAP_MM}mm")
    parser.add_argument("-d", "--dpi", type=int, default=150,
                        help="輸出解析度，預設 150")
    parser.add_argument("-O", "--output", help="輸出 PDF 檔名（預設為原檔名加 _poster.pdf）")
    
    args = parser.parse_args()
    
    if args.width is None and args.height is None:
        parser.error("必須指定 -w (寬度) 或 -H (高度) 至少其中一個")
    
    # 檢查輸入檔案
    input_path = Path(args.image)
    if not input_path.exists():
        print(f"錯誤: 找不到檔案 {args.image}")
        return 1
    
    # 決定輸出檔名
    if args.output:
        output_path = args.output
    else:
        output_path = str(input_path.stem) + "_poster.pdf"
    
    try:
        split_image_to_pdf(
            image_path=args.image,
            output_path=output_path,
            target_width_mm=args.width,
            target_height_mm=args.height,
            margin_mm=args.margin,
            overlap_mm=args.overlap,
            dpi=args.dpi
        )
    except Exception as e:
        print(f"錯誤: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
