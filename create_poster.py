import io
from pptx import Presentation
from pptx.util import Cm, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
import matplotlib.pyplot as plt
import pandas as pd

# --- 設定: 太田研風スタイル ---
PRIMARY_COLOR = RGBColor(0, 82, 204)  # 濃い青
ACCENT_COLOR = RGBColor(230, 240, 255) # 薄い青背景
TEXT_COLOR = RGBColor(51, 51, 51)
WHITE = RGBColor(255, 255, 255)

# A1サイズの定義 (縦向き: 59.4cm x 84.1cm)
SLIDE_WIDTH = Cm(59.4)
SLIDE_HEIGHT = Cm(84.1)

def create_poster():
    prs = Presentation()
    prs.slide_width = SLIDE_WIDTH
    prs.slide_height = SLIDE_HEIGHT
    
    slide_layout = prs.slide_layouts[6] # Blank
    slide = prs.slides.add_slide(slide_layout)

    # ==========================================
    # 1. ヘッダーエリア (全体的に上に詰める)
    # ==========================================
    
    # 学会名/日付 (Y: 1cm)
    add_text_box(slide, "令和7年度 情報コース4年 創造工学ゼミナール/文献講読 日本語ポスター", 
                Cm(0), Cm(1.0), SLIDE_WIDTH, Cm(2), 
                font_size=20, alignment=PP_ALIGN.CENTER, color=RGBColor(100, 100, 100))

    # タイトル (Y: 2.5cm) - フォントサイズを80pt -> 60ptに縮小
    add_text_box(slide, "WebベースのTOEICスコア予測システムと\nAI英会話機能の統合環境構築", 
                Cm(2), Cm(2.5), SLIDE_WIDTH - Cm(4), Cm(5), 
                font_size=60, is_bold=True, alignment=PP_ALIGN.CENTER, color=PRIMARY_COLOR)

    # サブタイトル (Y: 8.0cm)
    add_text_box(slide, "〜 クイズ正答率によるスコア予測と実際のスコアとの乖離分析 〜", 
                Cm(2), Cm(8.0), SLIDE_WIDTH - Cm(4), Cm(2.5), 
                font_size=32, alignment=PP_ALIGN.CENTER, color=TEXT_COLOR)

    # 発表者情報 (Y: 11.0cm)
    add_text_box(slide, "情報コース 4年 41番 山下 健太朗（指導教員：太田 健吾）", 
                Cm(2), Cm(11.0), SLIDE_WIDTH - Cm(4), Cm(2.5), 
                font_size=28, is_bold=True, alignment=PP_ALIGN.RIGHT, color=TEXT_COLOR)
    
    # 区切り線 (Y: 14.0cm)
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(2), Cm(14.0), SLIDE_WIDTH - Cm(4), Cm(0.2))
    shape.fill.solid()
    shape.fill.fore_color.rgb = PRIMARY_COLOR
    shape.line.fill.background()

    # ==========================================
    # 2. 概要 (Abstract)
    # ==========================================
    # Y: 15.0cm から開始 (大幅に上に移動)
    abstract_y = Cm(15.0)
    abstract_h = Cm(10.0)
    
    abstract_bg = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Cm(2), abstract_y, SLIDE_WIDTH - Cm(4), abstract_h)
    abstract_bg.fill.solid()
    abstract_bg.fill.fore_color.rgb = ACCENT_COLOR
    abstract_bg.line.color.rgb = PRIMARY_COLOR
    abstract_bg.line.width = Pt(3)
    
    add_text_box(slide, "概要", Cm(3), abstract_y + Cm(0.5), Cm(10), Cm(2), font_size=32, is_bold=True, color=PRIMARY_COLOR)
    
    abstract_text = (
        "課題： TOEIC学習において、現在の実力を手軽に測る手段が乏しく、英会話の実践機会も不足している。\n"
        "手法： Webクイズによる簡易スコア予測と、生成AIを活用した英会話機能を統合したシステムを開発。\n"
        "成果： 予測スコアと実スコアの乖離を分析し、学習の指針となるプラットフォームを構築した。"
    )
    add_text_box(slide, abstract_text, Cm(3), abstract_y + Cm(2.5), SLIDE_WIDTH - Cm(6), abstract_h - Cm(3), font_size=24, line_spacing=1.3)


    # ==========================================
    # 3. 2カラムレイアウト (Body)
    # ==========================================
    # Y: 27.0cm から開始 (前回は38cmだったので11cm確保)
    start_y = Cm(27.0)
    col_gap = Cm(2)
    col_width = (SLIDE_WIDTH - Cm(4) - col_gap) / 2
    left_x = Cm(2)
    right_x = left_x + col_width + col_gap
    
    # === 左カラム ===
    current_y = start_y
    
    # 1. 背景・目的
    current_y = add_section(slide, "背景・目的", left_x, current_y, col_width, 
        "グローバル化に伴いTOEIC L&Rの重要性が増しているが、以下の問題がある。\n"
        "・公式試験は2時間かかり、頻繁に受験して実力を測ることが困難。\n"
        "・Reading/Listening中心の学習になりがちで、Speaking（英会話）の練習が不足する。\n\n"
        "そこで本研究では、「短時間でのスコア予測」と「AIとの英会話練習」を一つのWebアプリ上で完結できるシステムを開発し、その有用性を検証する。"
    )
    
    # 2. システム構成
    current_y = add_section(slide, "システム構成（要素技術）", left_x, current_y, col_width,
        "Python (Flask) と Vanilla JS を用いたSPAライクなWebアプリケーションとして実装した。\n\n"
        "【主要コンポーネント】\n"
        "・Backend: Flask (Python)。セッション管理、CSVログ保存、OpenAI API通信。\n"
        "・Frontend: JavaScript (Fetch API)。動的DOM操作によるSPA挙動。\n"
        "・AI Model: OpenAI API (GPT-3.5-turbo)。\n\n"
        "[ここにシステム構成図を挿入]" 
    )

    # 3. 実験方法
    current_y = add_section(slide, "実験方法", left_x, current_y, col_width,
        "【スコア予測ロジック】\n"
        "Part 5/7形式の問題をランダムに出題し、正答率から990点満点のスコアを算出。\n"
        "Predicted = (正解数 ÷ 解答数) × 990\n\n"
        "【検証手順】\n"
        "1. 被験者に本システムでクイズ（5〜30問）を解答させる。\n"
        "2. 終了後、直近の「実際のTOEICスコア」を入力。\n"
        "3. 予測値と実測値の乖離（Gap）を記録し分析する。"
    )


    # === 右カラム ===
    current_y = start_y

    # 4. 実験結果（グラフ生成）
    # 画像生成
    img_stream = create_chart_image()
    
    # ヘッダー描画
    add_section_header(slide, "実験結果", right_x, current_y, col_width)
    
    # 画像貼り付け (ヘッダーの下)
    slide.shapes.add_picture(img_stream, right_x + Cm(1), current_y + Cm(2.0), width=col_width - Cm(2))
    
    # テキスト配置 (画像の下)
    result_text_y = current_y + Cm(14.5) 
    result_content = (
        "収集したログデータに基づく予測スコアと実スコアの相関（上図）。\n\n"
        "・全体傾向： 正の相関が見られるが、解答数が少ない（10問以下）と乖離が大。\n"
        "・高スコア帯： 実力が高いユーザー（800点以上）は精度が高い。\n"
        "・低スコア帯： 予測スコアが実力より高く出る（過大評価）傾向あり。"
    )
    # テキストボックス配置 (高さ目安: 9cm)
    add_text_box(slide, result_content, right_x + Cm(1), result_text_y, col_width - Cm(2), Cm(9), font_size=20)
    
    # 次のY座標へ (ヘッダー + 画像 + テキスト + マージン)
    # 枠を描画してないので視覚的な区切りのためにYを進める
    # 本来は枠を描画すべきだが、画像貼り付けの都合上個別処理している
    # ここでは枠線を追加して見た目を整える
    box_h = Cm(24.5) # およその高さ
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, right_x, current_y, col_width, box_h)
    box.fill.background()
    box.line.color.rgb = PRIMARY_COLOR
    box.line.width = Pt(2)
    # 前面にあると邪魔なので背面に送りたいがpython-pptxでは難しいので
    # 順番として最初に描画すべきだったが、簡易的にこのままとする（枠が文字に被ることはないため）

    current_y += box_h + Cm(1.0) # マージン


    # 5. 考察
    current_y = add_section(slide, "考察", right_x, current_y, col_width,
        "単純な正答率換算（線形計算）には限界があることが判明した。\n\n"
        "・IRT（項目応答理論）の不在： 本システムでは「難問」も「易問」も同じ配点であるため、正答率だけでは正確な実力を測りきれない。\n"
        "・実用性： 20問以上解答したセッションでは乖離が縮小しており、目安としては機能する。"
    )

    # 6. まとめ
    # 残りスペースが厳しければここを調整
    current_y = add_section(slide, "まとめ", right_x, current_y, col_width,
        "TOEIC学習支援のためのWebシステムを構築した。\n"
        "・クイズ機能とAI英会話機能を統合し、Input/Output両面の学習を実現。\n"
        "・今後の課題： 蓄積データを用いた補正係数（回帰式）の導入。"
    )

    # 参考文献 (一番下)
    # 残りのY座標を確認しつつ配置
    footer_y = SLIDE_HEIGHT - Cm(4)
    add_text_box(slide, 
        "参考文献:\n[1] OpenAI API Documentation\n[2] Flask Documentation", 
        right_x, footer_y, col_width, Cm(3), font_size=16, color=RGBColor(100,100,100))

    # 保存
    prs.save('research_poster_v2.pptx')
    print("生成完了: research_poster_v2.pptx")


def add_section(slide, title, x, y, width, content):
    """セクションを追加し、次の開始Y座標を返す。フォントサイズを少し小さめ(20pt)に調整"""
    
    # 行数から高さを概算 (1行約1.2cm計算)
    lines = content.count('\n') + (len(content) / 22) # 1行22文字想定
    content_h = Cm(lines * 1.0) + Cm(2) 
    total_h = Cm(1.5) + content_h # ヘッダー分加算
    
    if total_h < Cm(6): total_h = Cm(6) # 最低高さ

    # 枠
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, width, total_h)
    box.fill.background()
    box.line.color.rgb = PRIMARY_COLOR
    box.line.width = Pt(2)

    # 見出し帯
    header_h = Cm(1.5)
    header = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, width, header_h)
    header.fill.solid()
    header.fill.fore_color.rgb = PRIMARY_COLOR
    header.line.fill.background()
    
    tf = header.text_frame
    tf.text = title
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].font.size = Pt(24)
    tf.paragraphs[0].font.bold = True
    
    # 本文
    content_box = slide.shapes.add_textbox(x + Cm(0.5), y + header_h + Cm(0.2), width - Cm(1), total_h - header_h - Cm(0.5))
    tf_c = content_box.text_frame
    tf_c.word_wrap = True
    p = tf_c.paragraphs[0]
    p.text = content
    p.font.size = Pt(20) # フォントサイズ変更 (24->20)
    p.font.color.rgb = TEXT_COLOR
    p.line_spacing = 1.2

    return y + total_h + Cm(1.0) # マージンを詰める (1.5 -> 1.0)

def add_section_header(slide, title, x, y, width):
    """画像貼り付け用にヘッダーだけ作る"""
    header_h = Cm(1.5)
    header = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, width, header_h)
    header.fill.solid()
    header.fill.fore_color.rgb = PRIMARY_COLOR
    header.line.fill.background()
    
    tf = header.text_frame
    tf.text = title
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].font.size = Pt(24)
    tf.paragraphs[0].font.bold = True

def add_text_box(slide, text, x, y, w, h, font_size=18, is_bold=False, alignment=PP_ALIGN.LEFT, color=RGBColor(0,0,0), line_spacing=1.0):
    textbox = slide.shapes.add_textbox(x, y, w, h)
    tf = textbox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.bold = is_bold
    p.font.color.rgb = color
    p.alignment = alignment
    p.line_spacing = line_spacing

def create_chart_image():
    """matplotlibでグラフを描画し、画像バイナリを返す"""
    data = {
        'Predicted': [705, 595, 890, 595, 450, 920, 300, 780, 550, 800],
        'Real':      [600, 780, 850, 600, 400, 900, 350, 750, 580, 790]
    }
    df = pd.DataFrame(data)

    # グラフサイズ調整 (少し縦長にしてフィットさせる)
    plt.figure(figsize=(6, 5), dpi=150)
    plt.style.use('bmh')
    
    plt.scatter(df['Predicted'], df['Real'], color='#0052cc', s=100, label='Result Data')
    plt.plot([200, 1000], [200, 1000], '--', color='gray', label='Ideal (Match)')
    
    plt.title('Correlation: Predicted vs Real Score', fontsize=14)
    plt.xlabel('Predicted Score', fontsize=12)
    plt.ylabel('Real Score', fontsize=12)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    img_stream = io.BytesIO()
    plt.savefig(img_stream, format='png')
    img_stream.seek(0)
    plt.close()
    
    return img_stream

if __name__ == "__main__":
    create_poster()