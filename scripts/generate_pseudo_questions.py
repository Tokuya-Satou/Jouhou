import os
import time
import argparse
import google.generativeai as genai

# Gemini APIキーの設定 (環境変数から取得)
# 事前に `set GEMINI_API_KEY=your_api_key` などで設定しておく必要があります
api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    print("WARNING: GEMINI_API_KEY environment variable not set. API calls will fail.")
else:
    genai.configure(api_key=api_key)

def load_prompt_template(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()

def load_python_code(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()

def generate_question(python_code, prompt_template):
    # プロンプトの {python_code} 部分を置換
    prompt = prompt_template.replace("{python_code}", python_code)
    
    # Geminiモデルの初期化 (思考や推論に長けたProモデルを推奨)
    model = genai.GenerativeModel('gemini-1.5-pro-latest')
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Error generating content: {e}")
        return None

def main():
    parser = argparse.ArgumentParser(description="Generate pseudo-language questions from Python code.")
    parser.add_argument("--input", "-i", type=str, required=True, help="Path to the target Python file (e.g., 'バブルソート.py')")
    parser.add_argument("--output", "-o", type=str, help="Path to save the generated Markdown file")
    args = parser.parse_args()

    input_path = args.input
    if not os.path.exists(input_path):
        print(f"Error: Input file '{input_path}' not found.")
        return

    # プロンプトテンプレートの読み込み
    prompt_path = os.path.join("docs", "prompt_pseudo_question_generator.md")
    if not os.path.exists(prompt_path):
        print(f"Error: Prompt template '{prompt_path}' not found.")
        return
    
    prompt_template = load_prompt_template(prompt_path)
    python_code = load_python_code(input_path)
    
    print(f"Generating question for '{input_path}'...")
    
    # レートリミット対策のための短い待機 (連続実行時の安全策)
    time.sleep(2)
    
    result_md = generate_question(python_code, prompt_template)
    
    if result_md:
        output_dir = os.path.join("data", "generated_questions")
        os.makedirs(output_dir, exist_ok=True)
        
        # デフォルトの出力ファイル名: 入力ファイル名_問題.md
        if args.output:
            output_path = args.output
        else:
            base_name = os.path.splitext(os.path.basename(input_path))[0]
            output_path = os.path.join(output_dir, f"{base_name}_疑似言語問題.md")
            
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(result_md)
        print(f"Successfully generated question and saved to: {output_path}")
    else:
        print("Failed to generate question.")

if __name__ == "__main__":
    main()
