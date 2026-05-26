<div align="center">

# 📄 emagereader

**Offline OCR for Persian, English & Mixed-Language Documents**

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![OCR Engine](https://img.shields.io/badge/OCR-EasyOCR%20%7C%20Tesseract-orange)](https://github.com/JaidedAI/EasyOCR)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)](https://github.com)
[![Stars](https://img.shields.io/github/stars/alimajnoon3/emagereader?style=social)](https://github.com/alimajnoon3/emagereader)

A fully **offline** Python tool that extracts text from PDF files and images using state-of-the-art OCR engines — with first-class support for **Persian (Farsi)**, **English**, and **mixed-language** documents. Available as both a clean **GUI application** and a powerful **CLI tool**.

[English](#english) · [فارسی](#فارسی)

</div>

---

<a name="english"></a>

## ✨ Features

- 🔒 **100% Offline** — no internet connection needed after first setup
- 🇮🇷 **Persian / Farsi support** — right-to-left text, mixed scripts, complex typography
- 🔀 **Mixed language** — handles Persian + English on the same page
- 📄 **PDF & Image input** — PDF, PNG, JPG, JPEG, BMP, TIFF, WebP
- ⚙️ **Dual OCR engine** — switch between EasyOCR (deep learning) and Tesseract
- 🖥️ **GUI + CLI** — graphical interface for everyday use, CLI for automation
- 🎨 **Image preprocessing** — automatic contrast enhancement and noise removal
- 💾 **Export to .txt** — save output with UTF-8 encoding, copy to clipboard
- 🖱️ **Drag & Drop** — drop files directly onto the GUI window (optional)
- 🚀 **GPU acceleration** — optional CUDA support for EasyOCR

---

## 🖥️ Screenshots

> GUI running on Windows with a mixed Persian/English invoice:

<!-- Add screenshot here -->
```
[ Screenshot placeholder — add your own after first run ]
```

---

## 🚀 Quick Start

### Prerequisites

- Python **3.9** or higher
- pip (latest recommended)

### 1. Clone the repository

```bash
git clone https://github.com/alimajnoon3/emagereader.git
cd emagereader
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

> **Note:** EasyOCR will automatically download its language models (~200 MB) on **first run only**. After that, everything works offline.

### 3. (Optional) Install Tesseract

Tesseract is only required if you want to use the Tesseract engine. EasyOCR works out-of-the-box with pip.

**Windows:**
1. Download the installer from [UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract/wiki)
2. During setup, select **Persian (fas)** and **English (eng)** under "Additional language data"
3. Add Tesseract to your system `PATH`

**Linux (Ubuntu/Debian):**
```bash
sudo apt install tesseract-ocr tesseract-ocr-fas tesseract-ocr-eng
```

**macOS:**
```bash
brew install tesseract tesseract-lang
```

---

## 📖 Usage

### GUI Mode

Launch the graphical interface by running without arguments:

```bash
python main.py
```

In the GUI you can:
- Browse or drag-and-drop a PDF/image file
- Select OCR engine (EasyOCR / Tesseract)
- Select language (Persian, English, or both)
- Start processing and watch progress in real time
- Copy the result or save it as a `.txt` file

---

### CLI Mode

```bash
python main.py <file> [options]
```

**Examples:**

```bash
# Process a PDF with EasyOCR (default), bilingual
python main.py document.pdf

# Persian-only scan with Tesseract
python main.py scan.jpg --engine tesseract --lang fa

# Save output to a specific file
python main.py report.pdf --engine easyocr --lang both --output result.txt

# Print result to terminal as well
python main.py invoice.png --print

# Higher DPI for better accuracy on small text
python main.py form.pdf --dpi 400

# GPU acceleration (requires CUDA)
python main.py book.pdf --engine easyocr --gpu
```

**All CLI options:**

| Option | Description | Default |
|--------|-------------|---------|
| `input` | Path to PDF or image file | *(required)* |
| `--engine` | OCR engine: `easyocr` or `tesseract` | `easyocr` |
| `--lang` | Language: `fa`, `en`, or `both` | `both` |
| `--output`, `-o` | Output `.txt` file path | next to input file |
| `--dpi` | Render resolution for PDF pages | `300` |
| `--no-preprocess` | Skip image preprocessing | off |
| `--gpu` | Use GPU for EasyOCR (requires CUDA) | off |
| `--print` | Also print result to terminal | off |
| `--gui` | Force open GUI | off |

---

## 🔬 OCR Engine Comparison

| Feature | EasyOCR | Tesseract |
|---------|---------|-----------|
| Persian accuracy | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| English accuracy | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| Mixed language | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| CPU speed | Moderate | Fast |
| GPU support | ✅ | ❌ |
| Installation | `pip install` only | Requires binary |
| Model size | ~200 MB | ~50 MB |
| Handwriting | ⭐⭐⭐ | ⭐ |

**Recommendation:** Use **EasyOCR** for Persian content, scanned documents, photos, and mixed-language files. Use **Tesseract** for fast batch processing of clean, typed English documents.

---

## 🗂️ Project Structure

```
emagereader/
├── main.py          # Entry point — GUI launcher + CLI argument parser
├── ocr_engine.py    # OCR abstraction layer (EasyOCR & Tesseract)
├── pdf_handler.py   # PDF/image loading and image preprocessing
├── requirements.txt # Python dependencies
├── INSTALL.md       # Detailed installation guide
└── README.md        # This file
```

---

## 🛠️ Requirements

```
pymupdf>=1.23.0       # PDF rendering
Pillow>=10.0.0        # Image processing
numpy>=1.24.0         # Array operations
easyocr>=1.7.0        # Deep learning OCR
pytesseract>=0.3.10   # Tesseract Python wrapper
```

Optional:
```
tkinterdnd2           # Drag & Drop support in GUI
```

---

## 🤝 Contributing

Contributions are welcome! Here's how to get started:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes and write clear commit messages
4. Open a pull request with a description of what you've added

Possible contributions:
- Support for additional languages (Arabic, Urdu, etc.)
- Better RTL text rendering in the GUI output area
- Batch processing of multiple files
- Export to PDF, DOCX formats
- Docker container setup

---

## 📝 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [EasyOCR](https://github.com/JaidedAI/EasyOCR) by JaidedAI — deep learning OCR engine
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) by Google — open-source OCR engine
- [PyMuPDF](https://github.com/pymupdf/PyMuPDF) — fast PDF rendering library

---

<br>
<br>

---

<div dir="rtl">

<a name="فارسی"></a>

## 📄 emagereader — راهنمای فارسی

ابزاری کاملاً **آفلاین** برای استخراج متن از فایل‌های PDF و تصاویر، با پشتیبانی کامل از **فارسی**، **انگلیسی** و **متون ترکیبی**. دارای رابط گرافیکی (GUI) و خط فرمان (CLI).

---

### ✨ ویژگی‌ها

- 🔒 **کاملاً آفلاین** — بعد از نصب اولیه، هیچ اتصال اینترنتی لازم نیست
- 🇮🇷 **پشتیبانی کامل فارسی** — متن راست‌به‌چپ، خطوط درهم، اسکن
- 🔀 **متن ترکیبی** — فارسی و انگلیسی همزمان در یک صفحه
- 📄 **ورودی PDF و تصویر** — PDF، PNG، JPG، BMP، TIFF، WebP
- ⚙️ **دو موتور OCR** — EasyOCR (یادگیری عمیق) و Tesseract
- 🖥️ **GUI و CLI** — رابط گرافیکی برای استفاده روزانه، CLI برای اتوماسیون
- 💾 **خروجی TXT** — ذخیره با UTF-8، کپی در کلیپ‌بورد

---

### 🚀 نصب سریع

```bash
# کلون پروژه
git clone https://github.com/alimajnoon3/emagereader.git
cd emagereader

# نصب وابستگی‌ها
pip install -r requirements.txt

# اجرای رابط گرافیکی
python main.py
```

> **نکته:** EasyOCR در اولین اجرا مدل‌ها را دانلود می‌کند (~200 مگابایت). بعد از آن کاملاً آفلاین کار می‌کند.

---

### 📖 نحوه استفاده

**رابط گرافیکی:**
```bash
python main.py
```

**خط فرمان:**
```bash
# PDF با EasyOCR
python main.py سند.pdf

# تصویر فارسی با Tesseract
python main.py اسکن.jpg --engine tesseract --lang fa

# ذخیره خروجی در فایل مشخص
python main.py گزارش.pdf --engine easyocr --lang both --output نتیجه.txt
```

---

### ⚙️ نصب Tesseract (اختیاری)

اگر می‌خواهید از موتور Tesseract استفاده کنید:

**ویندوز:**
1. دانلود installer از [اینجا](https://github.com/UB-Mannheim/tesseract/wiki)
2. هنگام نصب، گزینه **Persian (fas)** را انتخاب کنید
3. مسیر نصب را به PATH اضافه کنید

**لینوکس:**
```bash
sudo apt install tesseract-ocr tesseract-ocr-fas tesseract-ocr-eng
```

**مک:**
```bash
brew install tesseract tesseract-lang
```

---

### 🔬 مقایسه موتورها

| ویژگی | EasyOCR | Tesseract |
|-------|---------|-----------|
| دقت فارسی | عالی ⭐⭐⭐⭐⭐ | خوب ⭐⭐⭐ |
| دقت انگلیسی | خوب ⭐⭐⭐⭐ | عالی ⭐⭐⭐⭐⭐ |
| متن ترکیبی | عالی | متوسط |
| سرعت CPU | متوسط | سریع |
| نصب | فقط pip | نصب جداگانه |

**توصیه:** برای محتوای فارسی، EasyOCR انتخاب بهتری است.

---

### 🗂️ ساختار پروژه

```
emagereader/
├── main.py          # نقطه ورود — GUI + CLI
├── ocr_engine.py    # لایه انتزاع OCR (EasyOCR و Tesseract)
├── pdf_handler.py   # بارگذاری PDF/تصویر و پیش‌پردازش
├── requirements.txt # وابستگی‌های Python
├── INSTALL.md       # راهنمای نصب کامل
└── README.md        # این فایل
```

---

### 🤝 مشارکت

از Pull Request خوشامد می‌گویم! ایده‌ها و پیشنهادات را در بخش Issues مطرح کنید.

---

### 📝 مجوز

این پروژه تحت مجوز **MIT** منتشر شده است.

</div>

---

<div align="center">

Made with ❤️ for the Persian developer community

**[⬆ Back to top](#-emagereader)**

</div>
