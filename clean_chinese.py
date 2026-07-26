import sys
import os
import re
import csv
from datetime import datetime

# Increase CSV field size limit just in case
csv.field_size_limit(sys.maxsize)

def is_japanese(text):
    # Hiragana and Katakana range
    return bool(re.search(r'[\u3040-\u30ff]', text))

def has_chinese(text):
    # CJK Unified Ideographs
    return bool(re.search(r'[\u4e00-\u9fa5]', text))

def is_meaningless_chat(text):
    # Filter out common chat patterns
    if text.startswith('@'):
        return True
    
    meaningless_phrases = {
        '嘉禾望岗', '哈哈哈', '哈哈哈哈', '确实', '没问题', '太强了', 
        '好主意', '谢谢分享', '收藏了', '赞', '顶', '已安装', '蹲一个'
    }
    if text.strip() in meaningless_phrases:
        return True
    
    return False

def clean_tweet_text(text, preserve_newlines=True):
    # 1. 修复转义字符
    text = text.replace('\\n', '\n').replace('\\t', '\t')
    
    # 2. 移除 URL
    text = re.sub(r'https?://\S+', '', text)
    
    # 3. 处理换行
    if not preserve_newlines:
        text = text.replace('\n', ' ').replace('\r', '')
    
    return text.strip()

def clean_file(input_path, output_dir):
    try:
        data = []
        filename = os.path.basename(input_path).replace('.csv', '')
        
        with open(input_path, 'r', encoding='utf-8', errors='replace') as f:
            reader = csv.DictReader(f)
            for row in reader:
                tweet_text = row.get('full_text', '')
                
                # Filter Logic
                if is_japanese(tweet_text): continue
                if not has_chinese(tweet_text): continue
                
                cleaned_text = clean_tweet_text(tweet_text, preserve_newlines=True)
                
                if is_meaningless_chat(cleaned_text): continue
                if len(cleaned_text) < 5: continue # Too short
                
                # Extract interesting metadata
                entry = {
                    'id': row.get('id', ''),
                    'date': row.get('created_at', ''),
                    'content': cleaned_text,
                    'favorites': row.get('favorite_count', 0),
                    'retweets': row.get('retweet_count', 0),
                    'url': row.get('url', '')
                }
                data.append(entry)

        if not data:
            print(f"No valid data found in {input_path}")
            return

        # 1. Write Clean CSV
        csv_output = os.path.join(output_dir, f"{filename}_cleaned.csv")
        with open(csv_output, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['id', 'date', 'content', 'favorites', 'retweets', 'url'])
            writer.writeheader()
            writer.writerows(data)

        # 2. Write Markdown for Reading
        md_output = os.path.join(output_dir, f"{filename}_readable.md")
        with open(md_output, 'w', encoding='utf-8') as f:
            f.write(f"# Twitter 数据导出 - {filename}\n\n")
            f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n---\n\n")
            
            for i, entry in enumerate(data):
                f.write(f"### 条目 {i+1}\n")
                f.write(f"- **日期**: {entry['date']}\n")
                f.write(f"- **互动**: ❤️ {entry['favorites']} | 🔄 {entry['retweets']}\n")
                f.write(f"- **链接**: [点此查看原文]({entry['url']})\n\n")
                f.write(f"**内容**:\n\n{entry['content']}\n\n")
                f.write("---\n\n")
                
        # 3. Keep old TXT output for compatibility (optional but good)
        txt_output = os.path.join(output_dir, f"{filename}.txt")
        with open(txt_output, 'w', encoding='utf-8') as f:
            for entry in data:
                # For TXT we replace inner newlines to keep one-line-per-entry style if needed
                # but let's make it a bit better by adding separation
                f.write(entry['content'].replace('\n', ' ') + "\n\n")

        print(f"Processed: {input_path}")
        print(f"  -> CSV: {csv_output}")
        print(f"  -> MD : {md_output}")
        print(f"  -> TXT: {txt_output}")
        
    except Exception as e:
        print(f"Error processing {input_path}: {e}")

def main():
    if len(sys.argv) < 3:
        print("Usage: python clean_chinese.py <input_file_or_dir> <output_dir>")
        sys.exit(1)
        
    input_path = sys.argv[1]
    output_dir = sys.argv[2]
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
            
    if os.path.isfile(input_path):
        clean_file(input_path, output_dir)
    elif os.path.isdir(input_path):
        for fname in os.listdir(input_path):
            if fname.startswith('.') or not fname.lower().endswith('.csv'): continue
            src = os.path.join(input_path, fname)
            if os.path.isfile(src):
                clean_file(src, output_dir)
    else:
        print("Input path not found.")

if __name__ == "__main__":
    main()

