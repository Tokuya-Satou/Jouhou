import os
import requests

SOURCES = {
    "MEXT_実施大綱.pdf": "https://www.mext.go.jp/content/20211021-mxt_daigakuc02-000018569_3.pdf",
    "NIER_学習評価ハンドブック_情報.pdf": "https://www.nier.go.jp/kaihatsu/pdf/hyouka/r030831_houkoku_06jouhou.pdf" # NIERの正しいURL
}

def download_pdfs():
    os.makedirs("data/raw", exist_ok=True)
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    for name, url in SOURCES.items():
        print(f"Downloading {name}...")
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            with open(os.path.join("data/raw", name), "wb") as f:
                f.write(response.content)
            print(f"Saved {name}")
        except Exception as e:
            print(f"Failed to download {name}: {e}")

if __name__ == "__main__":
    download_pdfs()
