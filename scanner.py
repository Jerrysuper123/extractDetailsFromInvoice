from paddleocr import PaddleOCR
import requests
import json
import csv
import os

# initialize OCR
ocr = PaddleOCR(use_textline_orientation=True, lang='en')

# load image
img_path = "invoice2.jpg"

# run OCR
result = ocr.predict(img_path)

texts = result[0]['rec_texts']
print("TEXT FROM SCANNER.PY","\n".join(texts))
ocr_text = "\n".join(texts)

prompt = f"""
Return ONLY valid JSON. No explanation. No extra text.

For date, copy the exact value from the text.
Return ONLY valid JSON.
Do not include:
- explanations
- markdown
- extra text
- code blocks

Format:
{{
  "invoice_number": "",
  "date": "",
  "vendor": "",
  "total_amount": ""
}}

Invoice text:
{ocr_text}
"""

# Start "ollama serve" server on compute before running below
# below run phi3 LLM as a lightweight LLM
response = requests.post(
    "http://localhost:11434/api/generate",
    json={
        "model": "phi3",
        "prompt": prompt,
        "stream": False
    }
)

data = response.json()["response"]
print("JSON DATA FROM OLLAMA SERVER",data)

def extract_json(text):
    # remove markdown
    text = text.replace("```json", "").replace("```", "").strip()

    # extract first JSON block
    start = text.find("{")
    end = text.rfind("}") + 1

    if start == -1 or end == -1:
        raise ValueError("No JSON found")

    return json.loads(text[start:end])

# convert json into csv data

fieldnames = ["invoice_number", "date", "vendor", "total_amount"]

print("CHECKING IF CSV FILE EXISTS, IF NOT CREATE ONE")
if not os.path.exists("invoice_data.csv"):
    with open("invoice_data.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

def append_invoice_to_csv(json_data, file_path="invoice_data.csv"):
    # If json_data is a string, convert it
    if isinstance(json_data, str):
        json_data = extract_json(json_data)

    with open(file_path, mode="a", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        # ❗ DO NOT write header here (assumes already created once)
        writer.writerow({
            "invoice_number": json_data.get("invoice_number"),
            "date": json_data.get("date"),
            "vendor": json_data.get("vendor"),
            "total_amount": json_data.get("total_amount"),
        })

    print("Invoice appended successfully")

# data = {
#   "invoice_number": "000002",
#   "date": "03 June, 2030",
#   "vendor": "ABC Supplies",
#   "total_amount": "$120"
# }
print("APPENDING DATA TO CSV")
append_invoice_to_csv(data)

# small LLM like phi3 usually hallucinating on the date, we can use regex + LLM to improve the accuracy
# so the architecture looks like below
# OCR → raw text
#    ↓
# Regex extractor (high precision fields)
#    ↓
# LLM extractor (semantic fields)
#    ↓
# Merge + validate
#    ↓
# Final JSON

