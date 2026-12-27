import os
from pathlib import Path
import pypdfium2 as pdfium
from yomitoku import DocumentAnalyzer

# --- 設定 ---
PDF_PATH = r"D:\iCloud\Drive\iCloudDrive\book\Trade\x.pdf"
OUTPUT_MD = r"D:\iCloud\Drive\iCloudDrive\book\Trade\大相場の先頭を走る先導株の探し方-md\大相場の先頭を走る先導株の探し方　──物理学から生まれた「クリアトレード理論」.md"

# 1始まりでページ番号を指定（今回のPDFの第1章は 25〜54 ページ付近）
START_PAGE = 1
END_PAGE = 442

# レンダリング解像度倍率（2.0〜3.0 がOCR精度と速度のバランス良好）
SCALE = 2.5

# GPUがない場合は "cpu" に変更
DEVICE = "cuda"
# ------------

def main():
    pdf_path = Path(PDF_PATH)
    if not pdf_path.exists():
        print(f"エラー: {pdf_path} が見つかりません。")
        return

    print("YomiTokuモデルをロード中...")
    analyzer = DocumentAnalyzer(configs={}, device=DEVICE)

    pdf = pdfium.PdfDocument(str(pdf_path))
    total_pages = len(pdf)
    start_idx = max(0, START_PAGE - 1)
    end_idx = min(total_pages, END_PAGE)

    print(f"処理対象: {START_PAGE} 〜 {end_idx} ページ（全 {total_pages} ページ中）")

    md_parts = [f"# 第1章 OCR結果 ({START_PAGE}〜{end_idx}ページ)\n"]

    for page_idx in range(start_idx, end_idx):
        page_num = page_idx + 1
        print(f"[{page_num}/{end_idx}] ページを処理中...")

        # ページをPIL画像に変換
        page = pdf[page_idx]
        bitmap = page.render(scale=SCALE)
        pil_image = bitmap.to_pil()

        # YomiTokuで解析（yomitokuはnumpy配列またはPIL相当のOpenCV形式を受け取る）
        import numpy as np
        import cv2
        img_cv = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)

        results, _, _ = analyzer(img_cv)

        # Markdown形式で一時ファイルに出力して読み込む
        tmp_md = Path(f"_tmp_page_{page_num}.md")
        results.to_markdown(str(tmp_md), img=img_cv, export_figure=True)
        page_text = tmp_md.read_text(encoding="utf-8")
        tmp_md.unlink()  # 一時ファイル削除

        md_parts.append(f"\n---\n<!-- PDF Page {page_num} -->\n\n{page_text}\n")

    output_path = Path(OUTPUT_MD)
    output_path.write_text("\n".join(md_parts), encoding="utf-8")
    print(f"完了しました: {output_path.resolve()}")

if __name__ == "__main__":
    main()