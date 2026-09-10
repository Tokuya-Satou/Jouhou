import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re

URLS = {
    "R7_本試験": "https://www.dnc.ac.jp/kyotsu/kako_mondai/r7/r7_mondai/index.html",
    "R7_評価報告書": "https://www.dnc.ac.jp/kyotsu/kako_mondai/r7/r7_hyouka.html",
    "R8_本試験": "https://www.dnc.ac.jp/kyotsu/shiken_jouhou/r8/mondai_seikai/index.html",
    "R4_試作問題": "https://www.dnc.ac.jp/kyotsu/shiken_jouhou/r7/shisaku.html",
}

def download_pdfs():
    output_dir = "data/raw/exam_data"
    os.makedirs(output_dir, exist_ok=True)
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    downloaded_count = 0

    for category, base_url in URLS.items():
        print(f"\nScraping {category}: {base_url}")
        try:
            res = requests.get(base_url, headers=headers)
            if res.status_code != 200:
                print(f"  -> Failed to access (Status: {res.status_code})")
                continue
            
            soup = BeautifulSoup(res.content, "html.parser")
            # PDFのリンクを探す
            for a_tag in soup.find_all('a', href=True):
                href = a_tag['href']
                text = a_tag.get_text(strip=True)
                
                # 情報関係基礎は除外
                if "情報関係基礎" in text or "jouhoukankei" in href.lower():
                    continue
                
                # 「情報」または「試作問題」に関連するPDFを抽出
                is_target = False
                if href.endswith('.pdf'):
                    # リンクテキストかURLに情報っぽいキーワードがあるか
                    if "情報" in text or "試作" in text or "jouhou" in href.lower() or "jyoho" in href.lower() or "shisaku" in href.lower() or "info" in href.lower():
                        is_target = True
                    # または親の要素（テーブル行など）に「情報」が含まれるか
                    elif a_tag.find_parent('tr') and "情報" in a_tag.find_parent('tr').get_text():
                        is_target = True
                        
                if is_target:
                    pdf_url = urljoin(base_url, href)
                    # ファイル名に使えない文字を置換
                    safe_text = re.sub(r'[\\/*?:"<>|]', "_", text)
                    if not safe_text:
                        safe_text = pdf_url.split("/")[-1].replace(".pdf", "")
                        
                    filename = f"{category}_{safe_text}.pdf"
                    filepath = os.path.join(output_dir, filename)
                    
                    if not os.path.exists(filepath):
                        print(f"  -> Downloading {filename} ...")
                        pdf_res = requests.get(pdf_url, headers=headers)
                        with open(filepath, "wb") as f:
                            f.write(pdf_res.content)
                        downloaded_count += 1
                    else:
                        print(f"  -> Skipping {filename} (already exists)")
                            
        except Exception as e:
            print(f"  -> Error processing {category}: {e}")
            
    print(f"\nFinished. Downloaded {downloaded_count} new files.")

if __name__ == "__main__":
    download_pdfs()
