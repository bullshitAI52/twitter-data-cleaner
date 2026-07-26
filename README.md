# Data Cleaning Tool Usage

## Script: `clean_chinese.py`

This script filters Twitter/X data to:
1. **Remove** Japanese tweets (containing Kana).
2. **Remove** Non-Chinese tweets (English, etc.).
3. **Remove** URLs (`https://...`).
4. **Keep** original Chinese text with punctuation.

## How to Run

### 1. Process a Single File
```bash
python3 clean_chinese.py input_file.csv output_file.txt
```
Example:
```bash
python3 clean_chinese.py "input/twitter-data.csv" "cleaned_output.txt"
```

### 2. Process a Whole Folder (Batch)
To process **all** CSV files in a directory at once:
```bash
python3 clean_chinese.py input_folder/ output_folder/
```
Example:
```bash
python3 clean_chinese.py input/ output/
```
*The script will automatically process every `.csv` file in `input/` and create a corresponding `.txt` file in `output/`.*

### 3. One-Click Run (Mac)
Double-click the **`一键清洗.command`** file in this folder. 
It will open a terminal window, run the cleaning process for the `input` folder, and show you the result.

## Requirements
- Python 3 installed.
- No external libraries required (uses standard `csv`, `re`, `sys`, `os`).
