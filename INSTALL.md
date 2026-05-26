# راهنمای نصب emagereader

## پیش‌نیاز

- Python 3.9 یا بالاتر
- pip به‌روز: `python -m pip install --upgrade pip`

---

## نصب سریع (فقط EasyOCR)

```bash
pip install -r requirements.txt
```

مدل‌های EasyOCR اولین بار هنگام اجرا دانلود می‌شوند (~200MB)  
پس از آن **کاملاً آفلاین** کار می‌کند.

---

## نصب Tesseract (اختیاری)

### ویندوز
1. دانلود installer: https://github.com/UB-Mannheim/tesseract/wiki  
   (نسخه پیشنهادی: tesseract-ocr-w64-setup-5.x.x.exe)
2. هنگام نصب، در بخش "Additional language data" گزینه‌های زیر را تیک بزنید:
   - **Persian** (fas)
   - **English** (eng) — معمولاً پیش‌فرض است
3. مسیر نصب را به PATH اضافه کنید یا در `main.py` تعریف کنید:
   ```python
   import pytesseract
   pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
   ```

### لینوکس (Ubuntu/Debian)
```bash
sudo apt install tesseract-ocr tesseract-ocr-fas tesseract-ocr-eng
```

### macOS
```bash
brew install tesseract
brew install tesseract-lang  # همه زبان‌ها
```

---

## اجرا

### رابط گرافیکی (GUI)
```bash
python main.py
```

### خط فرمان (CLI)
```bash
# پردازش PDF با EasyOCR
python main.py document.pdf

# فارسی با Tesseract
python main.py scan.jpg --engine tesseract --lang fa

# خروجی در فایل مشخص
python main.py report.pdf --engine easyocr --lang both --output result.txt

# نمایش نتیجه در ترمینال هم
python main.py photo.png --print
```

---

## گزینه‌های CLI

| گزینه | توضیح | پیش‌فرض |
|-------|-------|---------|
| `--engine` | موتور OCR: `easyocr` یا `tesseract` | `easyocr` |
| `--lang` | زبان: `fa`, `en`, `both` | `both` |
| `--output` | مسیر فایل خروجی txt | کنار فایل ورودی |
| `--dpi` | وضوح رندر PDF | `300` |
| `--no-preprocess` | غیرفعال کردن پیش‌پردازش تصویر | — |
| `--gpu` | استفاده از GPU برای EasyOCR | — |
| `--print` | نمایش نتیجه در ترمینال | — |

---

## مقایسه موتورها

| ویژگی | EasyOCR | Tesseract |
|-------|---------|-----------|
| دقت فارسی | عالی | خوب |
| سرعت (CPU) | متوسط | سریع |
| نصب | فقط pip | نیاز به نصب جداگانه |
| حجم مدل | ~200MB | ~50MB |
| GPU | پشتیبانی می‌کند | ندارد |
| متن ترکیبی | عالی | قابل قبول |

**توصیه:** برای اکثر موارد EasyOCR انتخاب بهتری است.

---

## عیب‌یابی

**خطا: `No module named 'easyocr'`**
```bash
pip install easyocr
```

**خطا: `TesseractNotFoundError`**  
مسیر Tesseract را در `main.py` تنظیم کنید (ببینید بالا).

**خطا: زبان فارسی در Tesseract پیدا نشد**  
فایل `fas.traineddata` را از اینجا دانلود کنید:  
https://github.com/tesseract-ocr/tessdata_fast  
و در پوشه tessdata کنار Tesseract قرار دهید.

**GPU برای EasyOCR:**  
CUDA و PyTorch با پشتیبانی GPU نصب کنید، سپس `--gpu` را استفاده کنید.
