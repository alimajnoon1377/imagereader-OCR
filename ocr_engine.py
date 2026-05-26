"""
ocr_engine.py — هسته اصلی موتور OCR
پشتیبانی از EasyOCR و Tesseract با زبان‌های فارسی، انگلیسی و ترکیبی
"""

import os
import sys
import logging
from typing import Optional, Tuple
from PIL import Image
import numpy as np

logger = logging.getLogger(__name__)


class OCREngine:
    """
    کلاس مدیریت موتورهای OCR.
    engine: 'easyocr' | 'tesseract'
    lang:   'fa' | 'en' | 'both'
    """

    SUPPORTED_ENGINES = ('easyocr', 'tesseract')
    LANG_MAP_EASYOCR = {
        'fa':   ['fa'],
        'en':   ['en'],
        'both': ['fa', 'en'],
    }
    LANG_MAP_TESSERACT = {
        'fa':   'fas',
        'en':   'eng',
        'both': 'fas+eng',
    }

    def __init__(self, engine: str = 'easyocr', lang: str = 'both',
                 gpu: bool = False):
        engine = engine.lower().strip()
        if engine not in self.SUPPORTED_ENGINES:
            raise ValueError(f"موتور '{engine}' پشتیبانی نمی‌شود. گزینه‌ها: {self.SUPPORTED_ENGINES}")
        if lang not in self.LANG_MAP_EASYOCR:
            raise ValueError(f"زبان '{lang}' پشتیبانی نمی‌شود. گزینه‌ها: fa | en | both")

        self.engine = engine
        self.lang = lang
        self.gpu = gpu
        self._reader = None   # lazy load

    # ------------------------------------------------------------------ #
    #  Public API                                                          #
    # ------------------------------------------------------------------ #

    def process_image(self, image: Image.Image) -> str:
        """
        یک PIL Image می‌گیرد و متن استخراج‌شده را برمی‌گرداند.
        """
        if self.engine == 'easyocr':
            return self._easyocr_process(image)
        else:
            return self._tesseract_process(image)

    def is_available(self) -> Tuple[bool, str]:
        """
        بررسی می‌کند که آیا موتور انتخابی نصب و در دسترس است.
        برمی‌گرداند: (True/False, پیام خطا در صورت عدم دسترسی)
        """
        if self.engine == 'easyocr':
            try:
                import easyocr  # noqa: F401
                return True, ""
            except ImportError:
                return False, "EasyOCR نصب نیست. دستور: pip install easyocr"
        else:
            try:
                import pytesseract
                pytesseract.get_tesseract_version()
                # بررسی وجود فایل زبان
                lang_code = self.LANG_MAP_TESSERACT[self.lang]
                langs = pytesseract.get_languages(config='')
                required = [l for l in lang_code.split('+')]
                missing = [l for l in required if l not in langs]
                if missing:
                    return False, (
                        f"فایل زبان Tesseract یافت نشد: {missing}\n"
                        "برای فارسی: tessdata-fast/fas.traineddata را دانلود کنید."
                    )
                return True, ""
            except Exception as e:
                return False, f"Tesseract در دسترس نیست: {e}"

    # ------------------------------------------------------------------ #
    #  EasyOCR                                                             #
    # ------------------------------------------------------------------ #

    def _get_easyocr_reader(self):
        """Lazy-load reader (مدل را فقط یک‌بار بارگذاری می‌کند)"""
        if self._reader is None:
            import easyocr
            langs = self.LANG_MAP_EASYOCR[self.lang]
            logger.info(f"بارگذاری مدل EasyOCR برای زبان‌های: {langs}")
            self._reader = easyocr.Reader(langs, gpu=self.gpu, verbose=False)
        return self._reader

    def _easyocr_process(self, image: Image.Image) -> str:
        reader = self._get_easyocr_reader()
        img_array = np.array(image.convert('RGB'))
        results = reader.readtext(img_array, detail=0, paragraph=True)
        return '\n'.join(results)

    # ------------------------------------------------------------------ #
    #  Tesseract                                                           #
    # ------------------------------------------------------------------ #

    def _tesseract_process(self, image: Image.Image) -> str:
        import pytesseract
        lang = self.LANG_MAP_TESSERACT[self.lang]
        # PSM 3: تشخیص خودکار صفحه‌بندی
        config = '--psm 3 --oem 3'
        text = pytesseract.image_to_string(
            image.convert('RGB'),
            lang=lang,
            config=config
        )
        return text.strip()
