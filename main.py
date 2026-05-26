"""
main.py — نقطه ورود برنامه OCR فارسی/انگلیسی

حالت‌های اجرا:
  GUI  : python main.py
  CLI  : python main.py <فایل> [گزینه‌ها]

مثال CLI:
  python main.py doc.pdf --engine easyocr --lang both --output result.txt
  python main.py photo.jpg --engine tesseract --lang fa
"""

import sys
import os
import argparse
import logging
from pathlib import Path

# ──────────────────────────────────────────────
#  تنظیم لاگ
# ──────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)


# ══════════════════════════════════════════════
#  حالت CLI
# ══════════════════════════════════════════════

def run_cli(args):
    from ocr_engine import OCREngine
    from pdf_handler import load_pages, get_page_count, is_supported

    filepath = args.input
    if not os.path.isfile(filepath):
        print(f"خطا: فایل یافت نشد → {filepath}")
        sys.exit(1)
    if not is_supported(filepath):
        print(f"خطا: فرمت پشتیبانی نمی‌شود → {filepath}")
        sys.exit(1)

    engine = OCREngine(engine=args.engine, lang=args.lang, gpu=args.gpu)

    # بررسی در دسترس بودن موتور
    ok, msg = engine.is_available()
    if not ok:
        print(f"خطا: {msg}")
        sys.exit(1)

    total_pages = get_page_count(filepath)
    print(f"\nفایل: {filepath}")
    print(f"موتور: {args.engine.upper()}  |  زبان: {args.lang}  |  صفحات: {total_pages}\n")

    all_text = []
    for page_num, img in load_pages(filepath, dpi=args.dpi,
                                    preprocess=not args.no_preprocess):
        print(f"  پردازش صفحه {page_num}/{total_pages} ...", end='\r')
        text = engine.process_image(img)
        if text.strip():
            all_text.append(f"{'─'*50}\n[ صفحه {page_num} ]\n{'─'*50}\n{text}")

    print("\n")
    final_text = '\n\n'.join(all_text)

    if args.output:
        out_path = args.output
    else:
        stem = Path(filepath).stem
        out_path = str(Path(filepath).parent / f"{stem}_ocr.txt")

    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(final_text)

    print(f"نتیجه ذخیره شد: {out_path}")
    print(f"تعداد کاراکتر: {len(final_text)}")

    if args.print:
        print("\n" + "═"*60)
        print(final_text)


# ══════════════════════════════════════════════
#  حالت GUI
# ══════════════════════════════════════════════

def run_gui():
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox, scrolledtext
    import threading
    import queue

    # ── رنگ‌ها و استایل ──
    BG        = "#1e1e2e"
    BG_CARD   = "#2a2a3e"
    BG_INPUT  = "#313145"
    FG        = "#cdd6f4"
    FG_DIM    = "#7f849c"
    ACCENT    = "#89b4fa"
    GREEN     = "#a6e3a1"
    RED       = "#f38ba8"
    YELLOW    = "#f9e2af"
    BORDER    = "#45475a"

    result_queue = queue.Queue()

    root = tk.Tk()
    root.title("emagereader — OCR فارسی/انگلیسی")
    root.geometry("820x680")
    root.configure(bg=BG)
    root.resizable(True, True)
    root.minsize(640, 500)

    # ── فونت (بررسی واقعی وجود فونت فارسی) ──
    import tkinter.font as tkfont
    available_families = tkfont.families()
    PERSIAN_FONT = next(
        (f for f in ('Vazirmatn', 'IRANSans', 'B Nazanin', 'Tahoma', 'Arial')
         if f in available_families),
        'TkDefaultFont'
    )
    FONT_MAIN  = (PERSIAN_FONT, 12)
    FONT_TITLE = (PERSIAN_FONT, 15, 'bold')
    FONT_MONO  = ('Courier New', 11)
    FONT_BTN   = (PERSIAN_FONT, 11, 'bold')
    FONT_SMALL = (PERSIAN_FONT, 10)

    # ─────────────────────────────────────────
    #  سربرگ
    # ─────────────────────────────────────────
    header = tk.Frame(root, bg=BG, pady=12)
    header.pack(fill='x', padx=20)
    tk.Label(header, text="📄  emagereader", font=FONT_TITLE,
             bg=BG, fg=ACCENT).pack(side='left')
    tk.Label(header, text="OCR آفلاین — فارسی | انگلیسی | ترکیبی",
             font=FONT_SMALL, bg=BG, fg=FG_DIM).pack(side='left', padx=12)

    ttk.Separator(root, orient='horizontal').pack(fill='x', padx=20)

    # ─────────────────────────────────────────
    #  کارت تنظیمات
    # ─────────────────────────────────────────
    card = tk.Frame(root, bg=BG_CARD, bd=0, relief='flat',
                    highlightbackground=BORDER, highlightthickness=1)
    card.pack(fill='x', padx=20, pady=12)

    # ── ردیف ۱: فایل ──
    row1 = tk.Frame(card, bg=BG_CARD, pady=8)
    row1.pack(fill='x', padx=14)
    tk.Label(row1, text="فایل ورودی:", font=FONT_MAIN,
             bg=BG_CARD, fg=FG, width=14, anchor='w').pack(side='right')

    file_var = tk.StringVar(value="")
    file_entry = tk.Entry(row1, textvariable=file_var, font=FONT_SMALL,
                          bg=BG_INPUT, fg=FG, insertbackground=FG,
                          relief='flat', bd=4)
    file_entry.pack(side='right', fill='x', expand=True, padx=(0, 8))

    def browse_file():
        path = filedialog.askopenfilename(
            title="انتخاب فایل",
            filetypes=[
                ("فایل‌های پشتیبانی‌شده", "*.pdf *.png *.jpg *.jpeg *.bmp *.tiff *.tif *.webp"),
                ("PDF", "*.pdf"),
                ("تصویر", "*.png *.jpg *.jpeg *.bmp *.tiff *.tif *.webp"),
            ]
        )
        if path:
            file_var.set(path)

    tk.Button(row1, text="انتخاب...", font=FONT_SMALL,
              bg=ACCENT, fg=BG, relief='flat', padx=10, pady=3,
              cursor='hand2', command=browse_file).pack(side='right')

    # ── ردیف ۲: موتور و زبان ──
    row2 = tk.Frame(card, bg=BG_CARD, pady=6)
    row2.pack(fill='x', padx=14)

    # موتور
    tk.Label(row2, text="موتور OCR:", font=FONT_MAIN,
             bg=BG_CARD, fg=FG, width=14, anchor='w').pack(side='right')
    engine_var = tk.StringVar(value='easyocr')
    for val, lbl in [('easyocr', 'EasyOCR'), ('tesseract', 'Tesseract')]:
        tk.Radiobutton(row2, text=lbl, variable=engine_var, value=val,
                       font=FONT_MAIN, bg=BG_CARD, fg=FG,
                       selectcolor=BG_INPUT, activebackground=BG_CARD,
                       activeforeground=ACCENT).pack(side='right', padx=6)

    # ── ردیف ۳: زبان ──
    row3 = tk.Frame(card, bg=BG_CARD, pady=6)
    row3.pack(fill='x', padx=14)
    tk.Label(row3, text="زبان:", font=FONT_MAIN,
             bg=BG_CARD, fg=FG, width=14, anchor='w').pack(side='right')
    lang_var = tk.StringVar(value='both')
    for val, lbl in [('both', 'فارسی + انگلیسی'), ('fa', 'فقط فارسی'), ('en', 'فقط انگلیسی')]:
        tk.Radiobutton(row3, text=lbl, variable=lang_var, value=val,
                       font=FONT_MAIN, bg=BG_CARD, fg=FG,
                       selectcolor=BG_INPUT, activebackground=BG_CARD,
                       activeforeground=ACCENT).pack(side='right', padx=6)

    # ── ردیف ۴: تنظیمات اضافی ──
    row4 = tk.Frame(card, bg=BG_CARD, pady=6)
    row4.pack(fill='x', padx=14)
    tk.Label(row4, text="تنظیمات:", font=FONT_MAIN,
             bg=BG_CARD, fg=FG, width=14, anchor='w').pack(side='right')

    preprocess_var = tk.BooleanVar(value=True)
    tk.Checkbutton(row4, text="پیش‌پردازش تصویر",
                   variable=preprocess_var, font=FONT_MAIN,
                   bg=BG_CARD, fg=FG, selectcolor=BG_INPUT,
                   activebackground=BG_CARD, activeforeground=ACCENT).pack(side='right', padx=6)

    gpu_var = tk.BooleanVar(value=False)
    tk.Checkbutton(row4, text="استفاده از GPU (EasyOCR)",
                   variable=gpu_var, font=FONT_MAIN,
                   bg=BG_CARD, fg=FG, selectcolor=BG_INPUT,
                   activebackground=BG_CARD, activeforeground=ACCENT).pack(side='right', padx=6)

    # دکمه‌های عمل
    row5 = tk.Frame(card, bg=BG_CARD, pady=10)
    row5.pack(fill='x', padx=14)

    def check_engine_btn():
        """بررسی سریع موتور"""
        from ocr_engine import OCREngine
        e = engine_var.get()
        l = lang_var.get()
        try:
            eng = OCREngine(engine=e, lang=l, gpu=gpu_var.get())
            ok, msg = eng.is_available()
            if ok:
                messagebox.showinfo("بررسی موتور", f"{e.upper()} آماده است!")
            else:
                messagebox.showwarning("بررسی موتور", msg)
        except Exception as ex:
            messagebox.showerror("خطا", str(ex))

    tk.Button(row5, text="بررسی موتور", font=FONT_SMALL,
              bg=BG_INPUT, fg=YELLOW, relief='flat', padx=10, pady=4,
              cursor='hand2', command=check_engine_btn).pack(side='right', padx=4)

    # ─────────────────────────────────────────
    #  نوار پیشرفت و وضعیت
    # ─────────────────────────────────────────
    status_frame = tk.Frame(root, bg=BG)
    status_frame.pack(fill='x', padx=20, pady=(0, 4))

    status_var = tk.StringVar(value="آماده")
    status_lbl = tk.Label(status_frame, textvariable=status_var,
                          font=FONT_SMALL, bg=BG, fg=FG_DIM, anchor='w')
    status_lbl.pack(side='left')

    progress = ttk.Progressbar(root, mode='indeterminate', length=400)
    progress.pack(fill='x', padx=20, pady=(0, 8))

    # ─────────────────────────────────────────
    #  ناحیه نمایش نتیجه
    # ─────────────────────────────────────────
    result_frame = tk.Frame(root, bg=BG)
    result_frame.pack(fill='both', expand=True, padx=20, pady=(0, 4))

    # نوار ابزار
    toolbar = tk.Frame(result_frame, bg=BG)
    toolbar.pack(fill='x', pady=(0, 4))
    tk.Label(toolbar, text="متن استخراج‌شده:", font=FONT_MAIN,
             bg=BG, fg=FG).pack(side='right')

    def copy_text():
        txt = result_text.get('1.0', 'end').strip()
        if txt:
            root.clipboard_clear()
            root.clipboard_append(txt)
            status_var.set("متن کپی شد!")

    def save_text():
        txt = result_text.get('1.0', 'end').strip()
        if not txt:
            messagebox.showwarning("ذخیره", "متنی برای ذخیره وجود ندارد.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension='.txt',
            filetypes=[("متن", "*.txt"), ("همه", "*.*")],
            title="ذخیره نتیجه"
        )
        if path:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(txt)
            status_var.set(f"ذخیره شد: {path}")

    def clear_text():
        result_text.delete('1.0', 'end')
        status_var.set("پاک شد")

    tk.Button(toolbar, text="پاک کردن", font=FONT_SMALL,
              bg=BG_INPUT, fg=FG_DIM, relief='flat', padx=8, pady=3,
              cursor='hand2', command=clear_text).pack(side='left', padx=2)
    tk.Button(toolbar, text="ذخیره .txt", font=FONT_SMALL,
              bg=BG_INPUT, fg=GREEN, relief='flat', padx=8, pady=3,
              cursor='hand2', command=save_text).pack(side='left', padx=2)
    tk.Button(toolbar, text="کپی", font=FONT_SMALL,
              bg=BG_INPUT, fg=ACCENT, relief='flat', padx=8, pady=3,
              cursor='hand2', command=copy_text).pack(side='left', padx=2)

    result_text = scrolledtext.ScrolledText(
        result_frame, font=FONT_MONO, bg=BG_INPUT, fg=FG,
        insertbackground=FG, relief='flat', bd=4,
        wrap='word', undo=True
    )
    result_text.pack(fill='both', expand=True)

    # ─────────────────────────────────────────
    #  دکمه اصلی: شروع پردازش
    # ─────────────────────────────────────────
    def start_processing():
        filepath = file_var.get().strip()
        if not filepath:
            messagebox.showwarning("فایل", "لطفاً یک فایل انتخاب کنید.")
            return
        if not os.path.isfile(filepath):
            messagebox.showerror("خطا", f"فایل یافت نشد:\n{filepath}")
            return

        engine_name = engine_var.get()
        lang        = lang_var.get()
        use_gpu     = gpu_var.get()
        do_preproc  = preprocess_var.get()

        result_text.delete('1.0', 'end')
        status_var.set("در حال پردازش...")
        start_btn.config(state='disabled')
        progress.start(10)

        def worker():
            try:
                from ocr_engine import OCREngine
                from pdf_handler import load_pages, get_page_count, is_supported

                if not is_supported(filepath):
                    result_queue.put(('error', 'فرمت فایل پشتیبانی نمی‌شود.'))
                    return

                eng = OCREngine(engine=engine_name, lang=lang, gpu=use_gpu)
                ok, msg = eng.is_available()
                if not ok:
                    result_queue.put(('error', msg))
                    return

                total = get_page_count(filepath)
                texts = []
                for page_num, img in load_pages(filepath, preprocess=do_preproc):
                    result_queue.put(('status', f"صفحه {page_num} از {total}..."))
                    text = eng.process_image(img)
                    if text.strip():
                        header = f"{'─'*40}\n[ صفحه {page_num} ]\n{'─'*40}"
                        texts.append(f"{header}\n{text}")

                final = '\n\n'.join(texts) if texts else "(متنی تشخیص داده نشد)"
                result_queue.put(('done', final))

            except Exception as ex:
                result_queue.put(('error', str(ex)))

        threading.Thread(target=worker, daemon=True).start()

        def poll():
            try:
                while True:
                    msg_type, payload = result_queue.get_nowait()
                    if msg_type == 'status':
                        status_var.set(payload)
                    elif msg_type == 'done':
                        progress.stop()
                        start_btn.config(state='normal')
                        result_text.insert('end', payload)
                        status_var.set(f"پردازش کامل شد  |  {len(payload)} کاراکتر")
                        return
                    elif msg_type == 'error':
                        progress.stop()
                        start_btn.config(state='normal')
                        status_var.set("خطا")
                        messagebox.showerror("خطا در پردازش", payload)
                        return
            except Exception:
                pass
            root.after(150, poll)

        root.after(150, poll)

    btn_frame = tk.Frame(root, bg=BG, pady=8)
    btn_frame.pack()
    start_btn = tk.Button(
        btn_frame, text="▶  شروع پردازش OCR",
        font=FONT_BTN, bg=ACCENT, fg=BG,
        relief='flat', padx=24, pady=8,
        cursor='hand2', command=start_processing
    )
    start_btn.pack()

    # ─────────────────────────────────────────
    #  Drag & Drop (اختیاری، نیاز به tkinterdnd2)
    # ─────────────────────────────────────────
    try:
        from tkinterdnd2 import DND_FILES, TkinterDnD
        root.drop_target_register(DND_FILES)
        def on_drop(event):
            path = event.data.strip('{}')
            file_var.set(path)
        root.dnd_bind('<<Drop>>', on_drop)
        status_var.set("آماده — می‌توانید فایل را drag & drop کنید")
    except ImportError:
        pass

    root.mainloop()


# ══════════════════════════════════════════════
#  نقطه ورود اصلی
# ══════════════════════════════════════════════

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description='OCR آفلاین — فارسی/انگلیسی',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
مثال‌ها:
  python main.py document.pdf
  python main.py scan.jpg --engine tesseract --lang fa
  python main.py report.pdf --engine easyocr --lang both --output out.txt
  python main.py               ← باز کردن رابط گرافیکی
        """
    )
    parser.add_argument('input', nargs='?', help='مسیر فایل PDF یا تصویر')
    parser.add_argument('--engine', choices=['easyocr', 'tesseract'],
                        default='easyocr', help='موتور OCR (پیش‌فرض: easyocr)')
    parser.add_argument('--lang', choices=['fa', 'en', 'both'],
                        default='both', help='زبان (پیش‌فرض: both)')
    parser.add_argument('--output', '-o', default='',
                        help='مسیر فایل خروجی .txt')
    parser.add_argument('--dpi', type=int, default=300,
                        help='وضوح رندر PDF (پیش‌فرض: 300)')
    parser.add_argument('--no-preprocess', action='store_true',
                        help='غیرفعال کردن پیش‌پردازش تصویر')
    parser.add_argument('--gpu', action='store_true',
                        help='استفاده از GPU (فقط EasyOCR)')
    parser.add_argument('--print', action='store_true',
                        help='نمایش نتیجه در ترمینال')
    parser.add_argument('--gui', action='store_true',
                        help='باز کردن رابط گرافیکی')
    return parser


def main():
    # بدون آرگومان → GUI مستقیم
    if len(sys.argv) == 1:
        run_gui()
        return

    args = build_parser().parse_args()

    # --gui صریح یا بدون فایل ورودی → GUI
    if args.gui or args.input is None:
        run_gui()
    else:
        run_cli(args)


if __name__ == '__main__':
    main()
