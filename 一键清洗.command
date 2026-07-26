#!/bin/bash

# Ensure we are in the script's directory
cd "$(dirname "$0")"

echo "========================================"
echo "      Twitter 数据中文清洗工具"
echo "========================================"
echo ""

# Check if input folder exists
if [ ! -d "input" ]; then
    echo "错误: 找不到 'input' 文件夹。"
    echo "请确保 'input' 文件夹存在并放入了 CSV 文件。"
else
    echo "正在处理 'input' 文件夹中的所有文件..."
    echo "----------------------------------------"
    
    # Run the python script
    python3 clean_chinese.py input/ output/
    
    echo "----------------------------------------"
    echo "✅ 处理完成！"
    echo "📄 结果已保存在 'output' 文件夹中："
    echo "   - _cleaned.csv: 纯净数据版 (适合看板分析)"
    echo "   - _readable.md: 阅读优化版 (带标题和互动数据)"
    echo "   - .txt: 传统纯文本版"
fi

echo ""
echo "按任意键关闭窗口..."
read -n 1 -s -r -p ""
