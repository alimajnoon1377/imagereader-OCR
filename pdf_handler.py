"""
pdf_handler.py — بارگذاری و پیش‌پردازش فایل‌های PDF و تصویر
"""

import os
from pathlib import Path
from typing import Generator, Tuple
from PIL import Image, ImageFilter, ImageOps
import logging

logger = logging.getLogger(__name__)

# فرمت‌های تصویری پشتیبانی‌شده
IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.tif',
                    '.webp', '.gif'}
PDF_EXTENSION = '.pdf'


def is_supported(filepath: str) -> bool:
    """بررسی می‌کند که فایل پشتیبانی می‌شود یا نه"""
    ext = Path(filepath).suffix.lower()
    return ext in IMAGE_EXTENSIONS or ext == PDF_EXTENSION


def load_pages(filepath: str,
               dpi: int = 300,
               preprocess: bool = True) -> Generator[Tuple[int, Image.Image], None, None]:
    """
    فایل PDF یا تصویر را می‌گیرد و صفحه‌به‌صفحه PIL Image برمی‌گرداند.

    Args:
        filepath:   مسیر فایل ورودی
        dpi:        وضوح رندر PDF (پیشنهاد: 300)
        preprocess: پیش‌پردازش تصویر برای بهبود OCR

    Yields:
        (شماره صفحه از ۱, PIL Image)
    """
    ext = Path(filepath).suffix.lower()

    if ext == PDF_EXTENSION:
        yield from _load_pdf(filepath, dpi=dpi, preprocess=preprocess)
    elif ext in IMAGE_EXTENSIONS:
        yield from _load_image(filepath, preprocess=preprocess)
    else:
        raise ValueError(
            f"فرمت '{ext}' پشتیبانی نمی‌شود.\n"
            f"فرمت‌های مجاز: PDF, {', '.join(IMAGE_EXTENSIONS)}"
        )


def _load_pdf(filepath: str, dpi: int, preprocess: bool):
    """PDF → لیست PIL Image با استفاده از PyMuPDF"""
    try:
        import fitz  # PyMuPDF
    except ImportError:
        raise ImportError(
            "PyMuPDF نصب نیست. دستور: pip install pymupdf"
        )

    doc = fitz.open(filepath)
    total = len(doc)
    logger.info(f"PDF بارگذاری شد: {total} صفحه — {filepath}")

    mat = fitz.Matrix(dpi / 72, dpi / 72)  # scale factor

    for page_num in range(total):
        page = doc[page_num]
        # رندر صفحه به تصویر (همیشه از OCR pipeline استفاده می‌کنیم
        # تا یکپارچگی برای PDF متنی و اسکن‌شده حفظ شود)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        img = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)

        if preprocess:
            img = enhance_image(img)

        yield page_num + 1, img

    doc.close()


def _load_image(filepath: str, preprocess: bool):
    """تصویر → PIL Image"""
    img = Image.open(filepath)

    # تبدیل فرمت‌های خاص
    if img.mode in ('RGBA', 'LA'):
        background = Image.new('RGB', img.size, (255, 255, 255))
        background.paste(img, mask=img.split()[-1])
        img = background
    elif img.mode == 'P':
        img = img.convert('RGB')

    if preprocess:
        img = enhance_image(img)

    yield 1, img


def enhance_image(img: Image.Image) -> Image.Image:
    """
    پیش‌پردازش تصویر برای بهبود دقت OCR:
    - تبدیل به grayscale
    - بهبود کنتراست
    - حذف نویز
    """
    # تبدیل به خاکستری
    gray = img.convert('L')

    # حذف نویز
    denoised = gray.filter(ImageFilter.MedianFilter(size=3))

    # بهبود کنتراست خودکار
    enhanced = ImageOps.autocontrast(denoised, cutoff=1)

    # تبدیل مجدد به RGB (برای سازگاری با همه موتورها)
    return enhanced.convert('RGB')


def get_page_count(filepath: str) -> int:
    """تعداد صفحات فایل را برمی‌گرداند"""
    ext = Path(filepath).suffix.lower()
    if ext == PDF_EXTENSION:
        try:
            import fitz
            doc = fitz.open(filepath)
            count = len(doc)
            doc.close()
            return count
        except Exception:
            return 0
    else:
        return 1
