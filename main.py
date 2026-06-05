"""
main.py — emagereader entry point

Modes:
  GUI : python main.py
  CLI : python main.py <file> [options]

CLI examples:
  python main.py doc.pdf --engine easyocr --lang both --output result.txt
  python main.py photo.jpg --engine tesseract --lang fa
"""

import sys
import os
import argparse
import logging
from pathlib import Path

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
        print(f"Error: file not found → {filepath}")
        sys.exit(1)
    if not is_supported(filepath):
        print(f"Error: unsupported format → {filepath}")
        sys.exit(1)

    engine = OCREngine(engine=args.engine, lang=args.lang, gpu=args.gpu)

    ok, msg = engine.is_available()
    if not ok:
        print(f"Error: {msg}")
        sys.exit(1)

    total_pages = get_page_count(filepath)
    print(f"\nFile   : {filepath}")
    print(f"Engine : {args.engine.upper()}  |  Language: {args.lang}  |  Pages: {total_pages}\n")

    all_text = []
    for page_num, img in load_pages(filepath, dpi=args.dpi,
                                    preprocess=not args.no_preprocess):
        print(f"  Processing page {page_num}/{total_pages} …", end='\r')
        text = engine.process_image(img)
        if text.strip():
            sep = '─' * 50
            all_text.append(f"{sep}\n  Page {page_num}\n{sep}\n{text}")

    print("\n")
    final_text = '\n\n'.join(all_text) if all_text else "(No text detected)"

    if args.output:
        out_path = args.output
    else:
        stem = Path(filepath).stem
        out_path = str(Path(filepath).parent / f"{stem}_ocr.txt")

    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(final_text)

    print(f"Saved  : {out_path}")
    print(f"Length : {len(final_text):,} characters")

    if args.print:
        print("\n" + "═" * 60)
        print(final_text)


# ══════════════════════════════════════════════
#  GUI
# ══════════════════════════════════════════════

def run_gui():
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox, scrolledtext
    import threading
    import queue

    # ── Palette ──────────────────────────────
    BG       = "#1a1b26"
    CARD     = "#24283b"
    INPUT    = "#2f3349"
    FG       = "#c0caf5"
    FG_DIM   = "#565f89"
    ACCENT   = "#7aa2f7"
    GREEN    = "#9ece6a"
    RED      = "#f7768e"
    YELLOW   = "#e0af68"
    BORDER   = "#3b4261"

    # ── Fonts ─────────────────────────────────
    F_TITLE  = ("Segoe UI", 15, "bold")
    F_SUB    = ("Segoe UI", 10)
    F_LABEL  = ("Segoe UI", 11)
    F_BTN    = ("Segoe UI", 11, "bold")
    F_MONO   = ("Consolas", 11)
    F_SMALL  = ("Segoe UI", 9)

    q = queue.Queue()

    # ── Root window ───────────────────────────
    root = tk.Tk()
    root.title("emagereader  ·  Offline OCR")
    root.geometry("860x700")
    root.configure(bg=BG)
    root.resizable(True, True)
    root.minsize(680, 540)

    # ── ttk style tweaks ──────────────────────
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("TProgressbar", troughcolor=INPUT,
                    background=ACCENT, thickness=4)
    style.configure("TSeparator", background=BORDER)

    # ═══════════════════════════════════════════
    #  HEADER
    # ═══════════════════════════════════════════
    hdr = tk.Frame(root, bg=BG, pady=14)
    hdr.pack(fill="x", padx=24)

    tk.Label(hdr, text="emagereader", font=F_TITLE,
             bg=BG, fg=ACCENT).pack(side="left")
    tk.Label(hdr, text="  ·  Offline OCR  —  Persian · English · Mixed",
             font=F_SUB, bg=BG, fg=FG_DIM).pack(side="left")

    ttk.Separator(root, orient="horizontal").pack(fill="x", padx=24)

    # ═══════════════════════════════════════════
    #  SETTINGS CARD
    # ═══════════════════════════════════════════
    card = tk.Frame(root, bg=CARD,
                    highlightbackground=BORDER, highlightthickness=1)
    card.pack(fill="x", padx=24, pady=14)

    def card_row(pady=6):
        f = tk.Frame(card, bg=CARD, pady=pady)
        f.pack(fill="x", padx=16)
        return f

    # ── File row ──────────────────────────────
    file_row = card_row(8)

    tk.Label(file_row, text="Input File", font=F_LABEL,
             bg=CARD, fg=FG_DIM, width=11, anchor="w").pack(side="left")

    file_var = tk.StringVar()
    file_entry = tk.Entry(file_row, textvariable=file_var,
                          font=F_SMALL, bg=INPUT, fg=FG,
                          insertbackground=FG, relief="flat",
                          bd=0, highlightthickness=1,
                          highlightbackground=BORDER,
                          highlightcolor=ACCENT)
    file_entry.pack(side="left", fill="x", expand=True, ipady=5, padx=(0, 8))

    def browse():
        p = filedialog.askopenfilename(
            title="Select file",
            filetypes=[
                ("Supported files", "*.pdf *.png *.jpg *.jpeg *.bmp *.tiff *.tif *.webp"),
                ("PDF",   "*.pdf"),
                ("Image", "*.png *.jpg *.jpeg *.bmp *.tiff *.tif *.webp"),
            ]
        )
        if p:
            file_var.set(p)

    tk.Button(file_row, text="Browse…", font=F_SMALL,
              bg=ACCENT, fg=BG, relief="flat", padx=12, pady=4,
              cursor="hand2", activebackground="#5d87e0",
              command=browse).pack(side="left")

    ttk.Separator(card, orient="horizontal").pack(fill="x", padx=16, pady=2)

    # ── Engine + Language row ─────────────────
    opts_row = card_row(8)

    # Engine
    tk.Label(opts_row, text="Engine", font=F_LABEL,
             bg=CARD, fg=FG_DIM, width=11, anchor="w").pack(side="left")

    engine_var = tk.StringVar(value="easyocr")
    for val, lbl in [("easyocr", "EasyOCR"), ("tesseract", "Tesseract")]:
        tk.Radiobutton(opts_row, text=lbl, variable=engine_var, value=val,
                       font=F_LABEL, bg=CARD, fg=FG,
                       selectcolor=INPUT, activebackground=CARD,
                       activeforeground=ACCENT,
                       cursor="hand2").pack(side="left", padx=(0, 14))

    # Divider
    tk.Frame(opts_row, bg=BORDER, width=1, height=20).pack(
        side="left", padx=16, fill="y")

    # Language
    tk.Label(opts_row, text="Language", font=F_LABEL,
             bg=CARD, fg=FG_DIM).pack(side="left", padx=(0, 8))

    lang_var = tk.StringVar(value="both")
    for val, lbl in [("both", "Both"), ("fa", "Persian"), ("en", "English")]:
        tk.Radiobutton(opts_row, text=lbl, variable=lang_var, value=val,
                       font=F_LABEL, bg=CARD, fg=FG,
                       selectcolor=INPUT, activebackground=CARD,
                       activeforeground=ACCENT,
                       cursor="hand2").pack(side="left", padx=(0, 14))

    ttk.Separator(card, orient="horizontal").pack(fill="x", padx=16, pady=2)

    # ── Options row ───────────────────────────
    extra_row = card_row(8)

    tk.Label(extra_row, text="Options", font=F_LABEL,
             bg=CARD, fg=FG_DIM, width=11, anchor="w").pack(side="left")

    preprocess_var = tk.BooleanVar(value=True)
    tk.Checkbutton(extra_row, text="Preprocess image",
                   variable=preprocess_var, font=F_LABEL,
                   bg=CARD, fg=FG, selectcolor=INPUT,
                   activebackground=CARD, activeforeground=ACCENT,
                   cursor="hand2").pack(side="left", padx=(0, 20))

    gpu_var = tk.BooleanVar(value=False)
    tk.Checkbutton(extra_row, text="Use GPU  (EasyOCR)",
                   variable=gpu_var, font=F_LABEL,
                   bg=CARD, fg=FG, selectcolor=INPUT,
                   activebackground=CARD, activeforeground=ACCENT,
                   cursor="hand2").pack(side="left")

    # ── Action buttons row ───────────────────
    act_row = card_row(10)

    def run_ocr():
        filepath = file_var.get().strip()
        if not filepath:
            messagebox.showwarning("No file", "Please select a PDF or image file first.")
            return
        if not os.path.isfile(filepath):
            messagebox.showerror("File not found", f"Cannot find:\n{filepath}")
            return

        eng_name   = engine_var.get()
        lang       = lang_var.get()
        use_gpu    = gpu_var.get()
        do_preproc = preprocess_var.get()

        result_box.config(state="normal")
        result_box.delete("1.0", "end")
        set_status("Processing…", YELLOW)
        run_btn.config(state="disabled")
        prog.pack(fill="x", padx=24, pady=(0, 6))
        prog.start(12)

        def worker():
            try:
                from ocr_engine import OCREngine
                from pdf_handler import load_pages, get_page_count, is_supported

                if not is_supported(filepath):
                    q.put(("error", "File format not supported."))
                    return

                engine = OCREngine(engine=eng_name, lang=lang, gpu=use_gpu)
                ok, msg = engine.is_available()
                if not ok:
                    q.put(("error", msg))
                    return

                total = get_page_count(filepath)
                texts = []
                for page_num, img in load_pages(filepath, preprocess=do_preproc):
                    q.put(("status", f"Processing page {page_num} of {total}…"))
                    text = engine.process_image(img)
                    if text.strip():
                        sep = "─" * 44
                        texts.append(f"{sep}\n  Page {page_num}\n{sep}\n{text.strip()}")

                if texts:
                    q.put(("done", "\n\n".join(texts)))
                else:
                    q.put(("done", "(No text detected)"))

            except Exception as ex:
                q.put(("error", str(ex)))

        threading.Thread(target=worker, daemon=True).start()

        def poll():
            try:
                while True:
                    kind, payload = q.get_nowait()
                    if kind == "status":
                        set_status(payload, YELLOW)
                    elif kind == "done":
                        prog.stop()
                        prog.pack_forget()
                        run_btn.config(state="normal")
                        result_box.insert("end", payload)
                        chars = len(payload)
                        set_status(f"Done  ·  {chars:,} characters extracted", GREEN)
                        return
                    elif kind == "error":
                        prog.stop()
                        prog.pack_forget()
                        run_btn.config(state="normal")
                        set_status("Error — see dialog", RED)
                        messagebox.showerror("OCR Error", payload)
                        return
            except Exception:
                pass
            root.after(120, poll)

        root.after(120, poll)

    run_btn = tk.Button(act_row, text="▶  Run OCR",
                        font=F_BTN, bg=ACCENT, fg=BG,
                        relief="flat", padx=20, pady=6,
                        cursor="hand2", activebackground="#5d87e0",
                        command=run_ocr)
    run_btn.pack(side="left", padx=(0, 10))

    def check_engine():
        from ocr_engine import OCREngine
        try:
            eng = OCREngine(engine=engine_var.get(),
                            lang=lang_var.get(),
                            gpu=gpu_var.get())
            ok, msg = eng.is_available()
            if ok:
                messagebox.showinfo("Engine check",
                                    f"{engine_var.get().upper()} is ready ✓")
            else:
                messagebox.showwarning("Engine check", msg)
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    tk.Button(act_row, text="Check engine",
              font=F_SMALL, bg=INPUT, fg=YELLOW,
              relief="flat", padx=12, pady=6,
              cursor="hand2", activebackground=CARD,
              command=check_engine).pack(side="left")

    # ═══════════════════════════════════════════
    #  PROGRESS BAR  (hidden until processing)
    # ═══════════════════════════════════════════
    prog = ttk.Progressbar(root, mode="indeterminate")
    # Not packed yet — shown only during OCR

    # ═══════════════════════════════════════════
    #  STATUS BAR
    # ═══════════════════════════════════════════
    status_frame = tk.Frame(root, bg=BG)
    status_frame.pack(fill="x", padx=24, pady=(0, 4))

    status_dot = tk.Label(status_frame, text="●", font=F_SMALL,
                          bg=BG, fg=GREEN)
    status_dot.pack(side="left")

    status_var = tk.StringVar(value="Ready")
    tk.Label(status_frame, textvariable=status_var,
             font=F_SMALL, bg=BG, fg=FG_DIM,
             anchor="w").pack(side="left", padx=(4, 0))

    def set_status(msg, color=None):
        status_var.set(msg)
        if color:
            status_dot.config(fg=color)

    # ═══════════════════════════════════════════
    #  RESULT AREA
    # ═══════════════════════════════════════════
    result_frame = tk.Frame(root, bg=BG)
    result_frame.pack(fill="both", expand=True, padx=24, pady=(0, 4))

    # Toolbar
    tb = tk.Frame(result_frame, bg=BG, pady=4)
    tb.pack(fill="x")

    tk.Label(tb, text="Extracted Text", font=F_LABEL,
             bg=BG, fg=FG).pack(side="left")

    def do_copy():
        txt = result_box.get("1.0", "end").strip()
        if txt:
            root.clipboard_clear()
            root.clipboard_append(txt)
            set_status("Copied to clipboard", GREEN)

    def do_save():
        txt = result_box.get("1.0", "end").strip()
        if not txt:
            messagebox.showwarning("Nothing to save", "Run OCR first.")
            return
        p = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text file", "*.txt"), ("All files", "*.*")],
            title="Save extracted text"
        )
        if p:
            with open(p, "w", encoding="utf-8") as f:
                f.write(txt)
            set_status(f"Saved → {p}", GREEN)

    def do_clear():
        result_box.config(state="normal")
        result_box.delete("1.0", "end")
        set_status("Cleared", FG_DIM)

    for label, color, cmd in [
        ("Copy",  ACCENT, do_copy),
        ("Save",  GREEN,  do_save),
        ("Clear", FG_DIM, do_clear),
    ]:
        tk.Button(tb, text=label, font=F_SMALL,
                  bg=INPUT, fg=color, relief="flat",
                  padx=10, pady=3, cursor="hand2",
                  activebackground=CARD,
                  command=cmd).pack(side="right", padx=2)

    result_box = scrolledtext.ScrolledText(
        result_frame, font=F_MONO,
        bg=INPUT, fg=FG, insertbackground=FG,
        relief="flat", bd=0,
        highlightthickness=1,
        highlightbackground=BORDER,
        wrap="word", undo=True,
        padx=10, pady=10,
    )
    result_box.pack(fill="both", expand=True)

    # ═══════════════════════════════════════════
    #  FOOTER / STATUS BOTTOM
    # ═══════════════════════════════════════════
    footer = tk.Frame(root, bg=CARD, pady=5)
    footer.pack(fill="x", side="bottom")
    tk.Label(footer,
             text="EasyOCR · Tesseract · PyMuPDF  |  Persian · English · Offline",
             font=F_SMALL, bg=CARD, fg=FG_DIM).pack()

    root.mainloop()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description='emagereader — Offline OCR for Persian, English & mixed documents',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  python main.py document.pdf
  python main.py scan.jpg --engine tesseract --lang fa
  python main.py report.pdf --engine easyocr --lang both --output result.txt
  python main.py                   (open GUI)
        """
    )
    parser.add_argument('input', nargs='?',
                        help='Path to PDF or image file')
    parser.add_argument('--engine', choices=['easyocr', 'tesseract'],
                        default='easyocr',
                        help='OCR engine (default: easyocr)')
    parser.add_argument('--lang', choices=['fa', 'en', 'both'],
                        default='both',
                        help='Language (default: both)')
    parser.add_argument('--output', '-o', default='',
                        help='Output .txt file path')
    parser.add_argument('--dpi', type=int, default=300,
                        help='PDF render DPI (default: 300)')
    parser.add_argument('--no-preprocess', action='store_true',
                        help='Skip image preprocessing')
    parser.add_argument('--gpu', action='store_true',
                        help='Use GPU acceleration (EasyOCR only)')
    parser.add_argument('--print', action='store_true',
                        help='Print result to terminal')
    parser.add_argument('--gui', action='store_true',
                        help='Open the GUI')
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
