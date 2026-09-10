import os
import requests
import PyPDF2
from io import BytesIO
import google.generativeai as genai
from dotenv import load_dotenv
import time

# 環境変数の読み込み
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("Error: GEMINI_API_KEY is not set.")
    exit(1)

genai.configure(api_key=API_KEY)

# ダウンロード対象のPDF URL
SOURCES = {
    "MEXT_実施大綱": "https://www.mext.go.jp/content/20211021-mxt_daigakuc02-000018569_3.pdf",
    "NIER_学習評価ハンドブック": "https://www.nier.go.jp/kaihatsu/pdf/shido_h_jouhou.pdf"
}

def download_and_extract_text(url, name):
    print(f"Downloading {name} from {url}...")
    headers = {'User-Agent': 'Mozilla/5.0'}
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        print(f"Extracting text from {name}...")
        pdf_file = BytesIO(response.content)
        reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
        print(f"Extracted {len(text)} characters from {name}.")
        return text
    except Exception as e:
        print(f"Failed to process {name}: {e}")
        return ""

def analyze_with_gemini(combined_text):
    print("Starting Gemini API analysis...")
    # 無料枠の制限（1分あたり2リクエスト、RPM制限）を考慮して少し待機
    time.sleep(2)
    
    prompt = f"""
あなたは日本の高校情報科教育および大学入試の専門家です。
以下のテキストは、文部科学省および国立教育政策研究所が発行した、令和7年度以降の大学入学共通テスト「情報Ⅰ」の導入や学習評価に関する一次ソース（の一部または全体）です。

これらの資料の内容と、あなたの持つ大学入試センター（DNC）の問題作成方針や試作問題に関する専門知識を統合して、以下の分析を行ってください。

【分析の指示】
共通テスト「情報Ⅰ」の**各大問ごと**（例：第1問 小問集合、第2問 プログラミング、第3問 データ活用など）に分けて、以下の観点で出題方針と評価基準を詳細に分析してください。
1. その大問のテーマと概要
2. 評価される資質・能力（知識・技能、思考力・判断力・表現力など）
3. 具体的な出題イメージ・留意点（特に疑似言語やアルゴリズム、データ分析の扱いについて）

出力はMarkdown形式で、見出しや箇条書きを用いて見やすく整理してください。

【一次ソースのテキスト】
{combined_text[:60000]} # 文字数制限（トークン制限）の安全のためのスライス
"""
    
    try:
        # Gemini 2.5 Pro (利用可能なモデル)
        model = genai.GenerativeModel('gemini-2.5-pro')
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Gemini API request failed: {e}")
        return None

def main():
    os.makedirs("docs", exist_ok=True)
    os.makedirs("data/raw", exist_ok=True)
    
    combined_text = ""
    for name, url in SOURCES.items():
        text = download_and_extract_text(url, name)
        combined_text += f"\n\n--- {name} ---\n\n{text}"
        
    if not combined_text.strip():
        print("No text extracted. Exiting.")
        return

    print("Analyzing text...")
    analysis_result = analyze_with_gemini(combined_text)
    
    if analysis_result:
        output_path = "docs/Information1_Policy_Analysis.md"
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(analysis_result)
        print(f"Analysis successfully saved to {output_path}")
    else:
        print("Failed to get analysis result.")

if __name__ == "__main__":
    main()
