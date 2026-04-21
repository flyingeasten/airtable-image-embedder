from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from .pipeline import run_embed_pipeline
from .ui_helpers import (
    build_pipeline_options,
    find_demo_csv_path,
    load_image_columns,
    suggest_output_path,
)

ACCENT = "#F47C2A"
BG_PAGE = "#F6F4F2"
BG_CARD = "#FFFFFF"
FG_MAIN = "#1B1E23"
FG_MUTED = "#6B7280"


class AirtableImageEmbedderUI:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Airtable Image Embedder")
        self.root.geometry("1120x760")
        self.root.minsize(980, 640)
        self.root.configure(bg=BG_PAGE)

        self.input_var = tk.StringVar()
        self.output_var = tk.StringVar()
        self.image_column_var = tk.StringVar()
        self.image_height_var = tk.StringVar(value="100")
        self.preview_column_var = tk.StringVar(value="图片预览")
        self.preview_position_mode_var = tk.StringVar(value="末尾（默认）")
        self.preview_position_custom_var = tk.StringVar(value="")
        self.timeout_var = tk.StringVar(value="15")
        self.status_var = tk.StringVar(value="准备就绪")

        self._current_columns: list[str] = []

        self.column_combo: ttk.Combobox
        self.position_mode_combo: ttk.Combobox
        self.position_custom_entry: ttk.Entry
        self.log_text: tk.Text
        self.run_button: ttk.Button
        self.refresh_button: ttk.Button
        self.progress: ttk.Progressbar

        self._configure_style()
        self._build()

    def _configure_style(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")

        style.configure("Page.TFrame", background=BG_PAGE)
        style.configure("LeftPane.TFrame", background=BG_PAGE)
        style.configure("Card.TFrame", background=BG_CARD, relief="flat")
        style.configure("Card.TLabelframe", background=BG_CARD, borderwidth=1, relief="solid")
        style.configure(
            "Card.TLabelframe.Label",
            background=BG_CARD,
            foreground=FG_MAIN,
            font=("Segoe UI", 11, "bold"),
        )
        style.configure("Title.TLabel", background=BG_PAGE, foreground=FG_MAIN, font=("Segoe UI", 20, "bold"))
        style.configure("Nav.TLabel", background=BG_PAGE, foreground=FG_MAIN, font=("Segoe UI", 11))
        style.configure("Subtle.TLabel", background=BG_PAGE, foreground=FG_MUTED, font=("Segoe UI", 10))
        style.configure("Field.TLabel", background=BG_CARD, foreground=FG_MAIN, font=("Segoe UI", 10, "bold"))
        style.configure("Status.TLabel", background=BG_CARD, foreground=ACCENT, font=("Segoe UI", 10, "bold"))
        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), padding=(14, 8))
        style.configure("Secondary.TButton", font=("Segoe UI", 10), padding=(10, 7))
        style.map(
            "Primary.TButton",
            background=[("!disabled", ACCENT), ("disabled", "#E7BFA5")],
            foreground=[("!disabled", "#FFFFFF"), ("disabled", "#FFFFFF")],
        )

    def _build(self) -> None:
        page = ttk.Frame(self.root, style="Page.TFrame", padding=16)
        page.pack(fill=tk.BOTH, expand=True)
        page.columnconfigure(1, weight=1)
        page.rowconfigure(1, weight=1)

        self._build_header(page)
        self._build_left_brand(page)
        self._build_main_content(page)

    def _build_header(self, page: ttk.Frame) -> None:
        header = ttk.Frame(page, style="Page.TFrame")
        header.grid(row=0, column=0, columnspan=2, sticky=tk.EW, pady=(0, 10))
        header.columnconfigure(0, weight=1)
        header.columnconfigure(1, weight=1)

        left_nav = ttk.Frame(header, style="Page.TFrame")
        left_nav.grid(row=0, column=0, sticky=tk.W)
        ttk.Label(left_nav, text="对话", style="Nav.TLabel", foreground=ACCENT).pack(side=tk.LEFT, padx=(0, 14))
        ttk.Label(left_nav, text="文件", style="Nav.TLabel").pack(side=tk.LEFT, padx=(0, 14))
        ttk.Label(left_nav, text="任务", style="Nav.TLabel").pack(side=tk.LEFT, padx=(0, 14))
        ttk.Label(left_nav, text="心迹", style="Nav.TLabel").pack(side=tk.LEFT)

        right_nav = ttk.Frame(header, style="Page.TFrame")
        right_nav.grid(row=0, column=1, sticky=tk.E)
        ttk.Label(right_nav, text="⚙", style="Nav.TLabel").pack(side=tk.LEFT, padx=(0, 12))
        ttk.Label(right_nav, text="🔔", style="Nav.TLabel").pack(side=tk.LEFT, padx=(0, 12))
        ttk.Label(right_nav, text="◫", style="Nav.TLabel").pack(side=tk.LEFT)

    def _build_left_brand(self, page: ttk.Frame) -> None:
        left = ttk.Frame(page, style="LeftPane.TFrame", padding=(10, 20, 18, 10))
        left.grid(row=1, column=0, sticky=tk.NS)

        logo_canvas = tk.Canvas(left, width=150, height=150, bg=BG_PAGE, highlightthickness=0)
        logo_canvas.pack(pady=(40, 20))
        logo_canvas.create_oval(8, 8, 142, 142, width=20, outline=ACCENT)

        mic_button = tk.Button(
            left,
            text="按住说话",
            font=("Segoe UI", 11, "bold"),
            bg="#FFFFFF",
            fg=FG_MAIN,
            relief=tk.GROOVE,
            padx=20,
            pady=10,
            borderwidth=1,
        )
        mic_button.pack()

    def _build_main_content(self, page: ttk.Frame) -> None:
        main = ttk.Frame(page, style="Page.TFrame")
        main.grid(row=1, column=1, sticky=tk.NSEW)
        main.columnconfigure(0, weight=1)
        main.rowconfigure(3, weight=1)

        title_card = ttk.Frame(main, style="Card.TFrame", padding=14)
        title_card.grid(row=0, column=0, sticky=tk.EW)
        title_card.columnconfigure(0, weight=1)
        ttk.Label(title_card, text="Airtable Image Embedder", style="Title.TLabel").grid(row=0, column=0, sticky=tk.W)
        ttk.Label(
            title_card,
            text="把 Airtable CSV 转成带图片预览的 Excel（适合核对订单和样品）",
            style="Subtle.TLabel",
        ).grid(row=1, column=0, sticky=tk.W, pady=(2, 0))

        settings_card = ttk.LabelFrame(main, text="运行参数", style="Card.TLabelframe", padding=14)
        settings_card.grid(row=1, column=0, sticky=tk.EW, pady=(10, 8))
        settings_card.columnconfigure(1, weight=1)

        ttk.Label(settings_card, text="Input CSV", style="Field.TLabel").grid(row=0, column=0, sticky=tk.W, pady=6)
        ttk.Entry(settings_card, textvariable=self.input_var).grid(row=0, column=1, sticky=tk.EW, pady=6)
        ttk.Button(settings_card, text="Browse", style="Secondary.TButton", command=self._choose_input).grid(
            row=0, column=2, padx=(8, 0), pady=6
        )
        ttk.Button(settings_card, text="Load Demo CSV", style="Secondary.TButton", command=self._load_demo_csv).grid(
            row=0, column=3, padx=(8, 0), pady=6
        )

        ttk.Label(settings_card, text="Image Column", style="Field.TLabel").grid(row=1, column=0, sticky=tk.W, pady=6)
        self.column_combo = ttk.Combobox(settings_card, textvariable=self.image_column_var, state="readonly")
        self.column_combo.grid(row=1, column=1, sticky=tk.EW, pady=6)
        self.refresh_button = ttk.Button(
            settings_card, text="Reload Columns", style="Secondary.TButton", command=self._refresh_columns
        )
        self.refresh_button.grid(row=1, column=2, padx=(8, 0), pady=6)

        ttk.Label(settings_card, text="Output XLSX", style="Field.TLabel").grid(row=2, column=0, sticky=tk.W, pady=6)
        ttk.Entry(settings_card, textvariable=self.output_var).grid(row=2, column=1, sticky=tk.EW, pady=6)
        ttk.Button(settings_card, text="Save As", style="Secondary.TButton", command=self._choose_output).grid(
            row=2, column=2, padx=(8, 0), pady=6
        )

        ttk.Label(settings_card, text="Image Height", style="Field.TLabel").grid(row=3, column=0, sticky=tk.W, pady=6)
        ttk.Entry(settings_card, textvariable=self.image_height_var).grid(row=3, column=1, sticky=tk.EW, pady=6)

        ttk.Label(settings_card, text="Preview Column Name", style="Field.TLabel").grid(
            row=4, column=0, sticky=tk.W, pady=6
        )
        ttk.Entry(settings_card, textvariable=self.preview_column_var).grid(row=4, column=1, sticky=tk.EW, pady=6)

        ttk.Label(settings_card, text="Preview Column Position", style="Field.TLabel").grid(
            row=5, column=0, sticky=tk.W, pady=6
        )
        self.position_mode_combo = ttk.Combobox(
            settings_card,
            textvariable=self.preview_position_mode_var,
            values=[
                "末尾（默认）",
                "最前（第1列）",
                "在图片列后",
                "自定义列号",
            ],
            state="readonly",
        )
        self.position_mode_combo.grid(row=5, column=1, sticky=tk.EW, pady=6)
        self.position_mode_combo.bind("<<ComboboxSelected>>", self._on_position_mode_change)

        self.position_custom_entry = ttk.Entry(settings_card, textvariable=self.preview_position_custom_var, state="disabled")
        self.position_custom_entry.grid(row=5, column=2, sticky=tk.EW, padx=(8, 0), pady=6)
        ttk.Label(settings_card, text="仅“自定义列号”时填写", style="Subtle.TLabel").grid(
            row=5, column=3, sticky=tk.W, padx=(8, 0), pady=6
        )

        ttk.Label(settings_card, text="Request Timeout (s)", style="Field.TLabel").grid(
            row=6, column=0, sticky=tk.W, pady=6
        )
        ttk.Entry(settings_card, textvariable=self.timeout_var).grid(row=6, column=1, sticky=tk.EW, pady=6)

        action_card = ttk.Frame(main, style="Card.TFrame", padding=12)
        action_card.grid(row=2, column=0, sticky=tk.EW, pady=(0, 8))
        action_card.columnconfigure(2, weight=1)

        self.run_button = ttk.Button(action_card, text="Generate Excel", style="Primary.TButton", command=self._run)
        self.run_button.grid(row=0, column=0, sticky=tk.W)
        ttk.Label(action_card, text="Status:", style="Field.TLabel").grid(row=0, column=1, sticky=tk.W, padx=(16, 6))
        ttk.Label(action_card, textvariable=self.status_var, style="Status.TLabel").grid(row=0, column=2, sticky=tk.W)
        self.progress = ttk.Progressbar(action_card, mode="indeterminate")
        self.progress.grid(row=1, column=0, columnspan=3, sticky=tk.EW, pady=(10, 0))

        log_card = ttk.LabelFrame(main, text="Run Log", style="Card.TLabelframe", padding=10)
        log_card.grid(row=3, column=0, sticky=tk.NSEW)
        log_card.columnconfigure(0, weight=1)
        log_card.rowconfigure(0, weight=1)

        self.log_text = tk.Text(
            log_card,
            wrap=tk.WORD,
            bg="#FBFDFF",
            fg=FG_MAIN,
            relief=tk.FLAT,
            font=("Consolas", 10),
            padx=10,
            pady=10,
        )
        self.log_text.grid(row=0, column=0, sticky=tk.NSEW)
        scrollbar = ttk.Scrollbar(log_card, orient=tk.VERTICAL, command=self.log_text.yview)
        scrollbar.grid(row=0, column=1, sticky=tk.NS)
        self.log_text.config(yscrollcommand=scrollbar.set)
        self._set_logs(["[OK] UI ready.", "[OK] Use Load Demo CSV to validate quickly."])

    def _on_position_mode_change(self, _event: object | None = None) -> None:
        mode = self.preview_position_mode_var.get()
        if mode == "自定义列号":
            self.position_custom_entry.state(["!disabled"])
        else:
            self.position_custom_entry.state(["disabled"])
            self.preview_position_custom_var.set("")

    def _set_running_state(self, running: bool) -> None:
        if running:
            self.status_var.set("处理中...")
            self.run_button.state(["disabled"])
            self.refresh_button.state(["disabled"])
            self.progress.start(10)
        else:
            self.run_button.state(["!disabled"])
            self.refresh_button.state(["!disabled"])
            self.progress.stop()

    def _choose_input(self) -> None:
        selected = filedialog.askopenfilename(
            title="Choose Airtable CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )
        if not selected:
            return
        self.input_var.set(selected)
        self.output_var.set(suggest_output_path(selected))
        self._refresh_columns()

    def _choose_output(self) -> None:
        selected = filedialog.asksaveasfilename(
            title="Save Excel As",
            defaultextension=".xlsx",
            initialfile=Path(self.output_var.get()).name if self.output_var.get() else "",
            filetypes=[("Excel files", "*.xlsx")],
        )
        if selected:
            self.output_var.set(selected)

    def _load_demo_csv(self) -> None:
        demo_csv = find_demo_csv_path()
        if demo_csv is None:
            messagebox.showwarning(
                "Demo File Not Found",
                "No demo CSV found.\nExpected:\n- demo-output/sample_airtable_orders_local.csv\n- examples/sample_airtable_orders.csv",
            )
            return
        self.input_var.set(str(demo_csv))
        self.output_var.set(suggest_output_path(str(demo_csv)))
        self._refresh_columns()
        self._set_logs([f"[OK] Loaded demo CSV: {demo_csv}", "[OK] Image columns refreshed."])

    def _refresh_columns(self) -> None:
        input_csv = self.input_var.get().strip()
        if not input_csv:
            messagebox.showwarning("Missing File", "Please choose a CSV file first.")
            return
        try:
            columns = load_image_columns(input_csv)
        except Exception as exc:
            messagebox.showerror("Failed to Read Columns", str(exc))
            return

        self._current_columns = columns
        self.column_combo["values"] = columns
        if columns and self.image_column_var.get() not in columns:
            self.image_column_var.set(columns[0])

    def _parse_preview_position(self) -> int | None:
        mode = self.preview_position_mode_var.get().strip()
        if mode == "末尾（默认）":
            return None
        if mode == "最前（第1列）":
            return 1
        if mode == "在图片列后":
            image_col = self.image_column_var.get().strip()
            if not image_col:
                raise ValueError("Please select Image Column first.")
            if image_col not in self._current_columns:
                raise ValueError("Image Column not in current CSV headers; click Reload Columns.")
            return self._current_columns.index(image_col) + 2
        if mode == "自定义列号":
            raw_value = self.preview_position_custom_var.get().strip()
            if not raw_value:
                raise ValueError("Custom position mode selected; please enter a column number.")
            try:
                parsed = int(raw_value)
            except ValueError as exc:
                raise ValueError("Custom position must be an integer.") from exc
            if parsed < 1:
                raise ValueError("Custom position must be >= 1.")
            return parsed
        return None

    def _run(self) -> None:
        self._set_running_state(True)
        self.root.update_idletasks()
        try:
            options = build_pipeline_options(
                input_csv=self.input_var.get().strip(),
                image_column=self.image_column_var.get().strip(),
                output_xlsx=self.output_var.get().strip(),
                image_height=int(self.image_height_var.get().strip()),
                preview_column_name=self.preview_column_var.get().strip() or "图片预览",
                preview_column_position=self._parse_preview_position(),
                timeout=float(self.timeout_var.get().strip()),
            )
            summary = run_embed_pipeline(options)
        except Exception as exc:
            self._set_logs([f"[ERROR] {exc}"])
            self.status_var.set("失败")
            messagebox.showerror("Run Failed", str(exc))
            self._set_running_state(False)
            return

        self._set_logs(summary.logs)
        self.status_var.set("完成")
        self._set_running_state(False)
        messagebox.showinfo("Completed", f"Excel generated:\n{summary.output_path}")

    def _set_logs(self, lines: list[str]) -> None:
        self.log_text.delete("1.0", tk.END)
        self.log_text.insert(tk.END, "\n".join(lines))
        self.log_text.see(tk.END)


def launch() -> None:
    root = tk.Tk()
    AirtableImageEmbedderUI(root)
    root.mainloop()


def main() -> None:
    launch()

