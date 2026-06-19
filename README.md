# 📄 Invoice OCR + LLM Parser

## 🧠 Overview

This project is a simple **invoice processing pipeline** that:

1. Uses **PaddleOCR** to extract text from an invoice image
2. Sends the extracted text to a **local LLM (Phi-3 via Ollama)**
3. Returns structured **JSON output** (invoice number, date, vendor, total)
4. Convert Json into data and append to "invoice_data.csv" file

---

## 🎯 Purpose

The goal of this app is to:

- Automate invoice data extraction
- Avoid manual data entry
- Demonstrate a real-world **OCR → AI → structured data pipeline**

---

## 🏗️ Architecture

```text
Invoice Image
   ↓
PaddleOCR (text extraction)
   ↓
Raw OCR Text
   ↓
Phi-3 (via Ollama)
   ↓
Structured JSON
```

⚠️ Note:
Small LLMs like Phi-3 may **hallucinate values** (especially dates or numbers).
A more robust approach is (we did not implement regex expression in MVP):

```text
OCR → text
   ↓
Regex (numbers, dates)
   ↓
LLM (vendor, semantics)
   ↓
Merge + validation
```

---

## 📦 Requirements

- Python 3.10+ (recommended 3.11)
- Ollama installed
- Phi-3 model pulled locally

---

## ⚙️ Setup Instructions

### 1. Create virtual environment

```bash
python3.11 -m venv ocr-env
```

---

### 2. Activate virtual environment

#### macOS / Linux:

```bash
source ocr-env/bin/activate
```

You should see:

```text
(ocr-env)
```

---

### 3. Install dependencies

```bash
pip install paddleocr paddlepaddle opencv-python-headless requests
```

---

## 🤖 Setup Ollama (LLM)

### 1. Start Ollama server

```bash
ollama serve
```

👉 **Important:**
You must run this **before executing your Python script**

---

### 2. Pull Phi-3 model (if not already installed)

```bash
ollama run phi3
```

This will download the model the first time.

---

## 🚀 Running the App

Make sure:

- virtual environment is activated ✅
- Ollama server is running ✅

Then run:

```bash
python scanner.py
```

---

## 📂 Code Explanation

### OCR Step

```python
ocr = PaddleOCR(use_textline_orientation=True, lang='en')
result = ocr.predict(img_path)
texts = result[0]['rec_texts']
```

👉 Extracts raw text from the invoice image

---

### LLM Step

```python
response = requests.post(
    "http://localhost:11434/api/generate",
    json={
        "model": "phi3",
        "prompt": prompt,
        "stream": False
    }
)
```

👉 Sends OCR text to Phi-3 via Ollama

---

### Output

```json
{
  "invoice_number": "000001",
  "date": "02 June, 2030",
  "vendor": "Studio Shodwe",
  "total_amount": "$755"
}
```

---

## ⚠️ Known Limitations

- Small LLM (Phi-3) may:
  - hallucinate dates
  - slightly modify numbers

- OCR may:
  - misread low-quality images
  - produce noisy text

---

## 💡 Recommended Improvements

- Add **regex extraction** for:
  - dates
  - invoice numbers
  - totals

- Add **validation layer**
- Extract **line items**
- Build UI (e.g. Streamlit)
- Use GPU instead of intel CPU to process (yes, this app works on intel CPU)
- Use caching to speed up the process

---

## 🧠 Key Insight

> OCR extracts text accurately, but LLMs interpret text probabilistically.
> Combining **deterministic rules (regex)** with **LLM reasoning** gives the best results.

---

## 👍 Summary

This project demonstrates a real-world AI workflow:

```text
Image → OCR → LLM → JSON
```

It’s a strong foundation for:

- invoice automation
- document processing
- fintech tools
