from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from .pipeline import run_embed_pipeline
from .ui_helpers import (
    POSITION_APPEND,
    POSITION_AFTER_IMAGE,
    POSITION_CUSTOM,
    POSITION_MODE_VALUES,
    build_pipeline_options,
    describe_preview_layout,
    find_demo_csv_path,
    load_image_columns,
    parse_preview_position,
    suggest_output_path,
)

BG_PAGE = "#F5F7FB"
BG_CARD = "#FFFFFF"
FG_MAIN = "#1F2937"
FG_SUB = "#667085"
FG_MUTED = "#98A2B3"
ACCENT = "#F47C2A"
BTN_PRIMARY_BG = "#344054"
BTN_PRIMARY_BG_DISABLED = "#C9D1DB"
ENTRY_BG = "#FCFDFE"
BORDER = "#D9E1EC"


class AirtableImageEmbedderUI:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Airtable Image Embedder")
        self.root.geometry("1024x760")
        self.root.minsize(940, 640)
        self.root.configure(bg=BG_PAGE)

        self.input_var = tk.StringVar()
        self.output_var = tk.StringVar()
        self.image_column_var = tk.StringVar()
        self.image_height_var = tk.StringVar(value="100")
        self.max_images_var = tk.StringVar(value="3")
        self.preview_column_var = tk.StringVar(value="图片预览")
        self.preview_position_mode_var = tk.StringVar(value=POSITION_APPEND)
        self.preview_position_custom_var = tk.StringVar(value="")
        self.timeout_var = tk.StringVar(value="15")
        self.status_var = tk.StringVar(value="Ready")
        self.preview_effect_var = tk.StringVar(
            value="预计效果：会生成 图片预览1 ~ 图片预览3，加载列名后会显示准确插入位置。"
        )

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
        self._bind_live_updates()
        self._on_position_mode_change()
        self._update_preview_effect()

    def _configure_style(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")

        style.configure("Page.TFrame", background=BG_PAGE)
        style.configure("Card.TFrame", background=BG_CARD)
        style.configure(
            "Card.TLabelframe",
            background=BG_CARD,
            borderwidth=1,
            relief="solid",
            bordercolor=BORDER,
        )
        style.configure(
            "Card.TLabelframe.Label",
            background=BG_CARD,
            foreground=FG_MAIN,
            font=("Segoe UI", 11, "bold"),
        )
        style.configure("Title.TLabel", background=BG_PAGE, foreground=FG_MAIN, font=("Segoe UI", 24, "bold"))
        style.configure("SubTitle.TLabel", background=BG_PAGE, foreground=FG_SUB, font=("Segoe UI", 10))
        style.configure("Field.TLabel", background=BG_CARD, foreground=FG_MAIN, font=("Segoe UI", 10, "bold"))
        style.configure("Hint.TLabel", background=BG_CARD, foreground=FG_SUB, font=("Segoe UI", 9))
        style.configure("Effect.TLabel", background=BG_CARD, foreground=ACCENT, font=("Segoe UI", 9, "bold"))
        style.configure("StatusLabel.TLabel", background=BG_CARD, foreground=FG_SUB, font=("Segoe UI", 10))
        style.configure("StatusValue.TLabel", background=BG_CARD, foreground=FG_MAIN, font=("Segoe UI", 10, "bold"))
        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), padding=(18, 9))
        style.configure("Secondary.TButton", font=("Segoe UI", 10), padding=(12, 8))
        style.configure("TEntry", fieldbackground=ENTRY_BG, bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER)
        style.configure(
            "TCombobox",
            fieldbackground=ENTRY_BG,
            bordercolor=BORDER,
            lightcolor=BORDER,
            darkcolor=BORDER,
            arrowsize=14,
        )
        style.configure(
            "Horizontal.TProgressbar",
            background=ACCENT,
            troughcolor="#E9EEF5",
            bordercolor="#E9EEF5",
            lightcolor=ACCENT,
            darkcolor=ACCENT,
        )
        style.map(
            "Primary.TButton",
            background=[("!disabled", BTN_PRIMARY_BG), ("disabled", BTN_PRIMARY_BG_DISABLED)],
            foreground=[("!disabled", "#FFFFFF"), ("disabled", "#FFFFFF")],
        )
        style.map(
            "Secondary.TButton",
            background=[("active", "#EEF2F7")],
        )

    def _build(self) -> None:
        page = ttk.Frame(self.root, style="Page.TFrame", padding=20)
        page.pack(fill=tk.BOTH, expand=True)
        page.columnconfigure(0, weight=1)
        page.columnconfigure(1, weight=2)
        page.rowconfigure(1, weight=1)

        brand_card = ttk.Frame(page, style="Card.TFrame", padding=(22, 24))
        brand_card.grid(row=0, column=0, rowspan=2, sticky=tk.NS, padx=(0, 16))
        brand_card.configure(width=220)
        brand_card.grid_propagate(False)

        brand_canvas = tk.Canvas(
            brand_card,
            width=144,
            height=144,
            bg=BG_CARD,
            highlightthickness=0,
        )
        brand_canvas.grid(row=0, column=0, pady=(20, 16))
        brand_canvas.create_oval(18, 18, 126, 126, width=18, outline=ACCENT)

        tk.Label(brand_card, text="Airtable Image Embedder", font=("Segoe UI", 14, "bold"), bg=BG_CARD, fg=FG_MAIN).grid(
            row=1, column=0, sticky=tk.W
        )
        tk.Label(
            brand_card,
            text="把 Airtable CSV 转成带图片预览的 Excel。\n适合订单、款式、样品等表格。",
            bg=BG_CARD,
            fg=FG_SUB,
            font=("Segoe UI", 10),
            justify=tk.LEFT,
        ).grid(row=2, column=0, sticky=tk.W, pady=(8, 0))

        tk.Label(
            brand_card,
            text="建议流程",
            bg=BG_CARD,
            fg=FG_MAIN,
            font=("Segoe UI", 10, "bold"),
        ).grid(row=3, column=0, sticky=tk.W, pady=(28, 6))
        tk.Label(
            brand_card,
            text="1. 选择 CSV\n2. 选择图片列\n3. 点 Generate Excel",
            bg=BG_CARD,
            fg=FG_SUB,
            font=("Segoe UI", 10),
            justify=tk.LEFT,
        ).grid(row=4, column=0, sticky=tk.W)

        content = ttk.Frame(page, style="Page.TFrame")
        content.grid(row=0, column=1, rowspan=2, sticky=tk.NSEW)
        content.columnconfigure(0, weight=1)
        content.rowconfigure(3, weight=1)

        header = ttk.Frame(content, style="Page.TFrame")
        header.grid(row=0, column=0, sticky=tk.EW)
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="Airtable Image Embedder", style="Title.TLabel").grid(row=0, column=0, sticky=tk.W)
        ttk.Label(
            header,
            text="清爽的桌面工具界面，专注 CSV 转 Excel 图片预览这件事。",
            style="SubTitle.TLabel",
        ).grid(row=1, column=0, sticky=tk.W, pady=(4, 0))

        settings_card = ttk.LabelFrame(content, text="Run Settings", style="Card.TLabelframe", padding=16)
        settings_card.grid(row=1, column=0, sticky=tk.EW, pady=(14, 8))
        settings_card.columnconfigure(1, weight=1)
        settings_card.columnconfigure(2, weight=0)
        settings_card.columnconfigure(3, weight=0)

        ttk.Label(settings_card, text="Input CSV", style="Field.TLabel").grid(row=0, column=0, sticky=tk.W, pady=7)
        ttk.Entry(settings_card, textvariable=self.input_var).grid(row=0, column=1, sticky=tk.EW, pady=7)
        ttk.Button(settings_card, text="Browse", style="Secondary.TButton", command=self._choose_input).grid(
            row=0, column=2, padx=(10, 0), pady=7
        )
        ttk.Button(settings_card, text="Load Demo CSV", style="Secondary.TButton", command=self._load_demo_csv).grid(
            row=0, column=3, padx=(10, 0), pady=7
        )

        ttk.Label(settings_card, text="Image Column", style="Field.TLabel").grid(row=1, column=0, sticky=tk.W, pady=7)
        self.column_combo = ttk.Combobox(settings_card, textvariable=self.image_column_var, state="readonly")
        self.column_combo.grid(row=1, column=1, sticky=tk.EW, pady=7)
        self.refresh_button = ttk.Button(
            settings_card, text="Reload Columns", style="Secondary.TButton", command=self._refresh_columns
        )
        self.refresh_button.grid(row=1, column=2, padx=(10, 0), pady=7)

        ttk.Label(settings_card, text="Output XLSX", style="Field.TLabel").grid(row=2, column=0, sticky=tk.W, pady=7)
        ttk.Entry(settings_card, textvariable=self.output_var).grid(row=2, column=1, sticky=tk.EW, pady=7)
        ttk.Button(settings_card, text="Save As", style="Secondary.TButton", command=self._choose_output).grid(
            row=2, column=2, padx=(10, 0), pady=7
        )

        ttk.Label(settings_card, text="Image Height", style="Field.TLabel").grid(row=3, column=0, sticky=tk.W, pady=7)
        ttk.Entry(settings_card, textvariable=self.image_height_var).grid(row=3, column=1, sticky=tk.EW, pady=7)

        ttk.Label(settings_card, text="Max Images Per Row", style="Field.TLabel").grid(
            row=3, column=2, sticky=tk.W, pady=7, padx=(10, 0)
        )
        ttk.Entry(settings_card, textvariable=self.max_images_var, width=10).grid(row=3, column=3, sticky=tk.W, pady=7)

        ttk.Label(settings_card, text="Preview Column Name", style="Field.TLabel").grid(
            row=4, column=0, sticky=tk.W, pady=7
        )
        ttk.Entry(settings_card, textvariable=self.preview_column_var).grid(row=4, column=1, sticky=tk.EW, pady=7)

        ttk.Label(settings_card, text="Preview Column Position", style="Field.TLabel").grid(
            row=5, column=0, sticky=tk.W, pady=7
        )
        self.position_mode_combo = ttk.Combobox(
            settings_card,
            textvariable=self.preview_position_mode_var,
            values=POSITION_MODE_VALUES,
            state="readonly",
        )
        self.position_mode_combo.grid(row=5, column=1, sticky=tk.EW, pady=7)
        self.position_mode_combo.bind("<<ComboboxSelected>>", self._on_position_mode_change)

        self.position_custom_entry = ttk.Entry(
            settings_card,
            textvariable=self.preview_position_custom_var,
            state="disabled",
            width=10,
        )
        self.position_custom_entry.grid(row=5, column=2, sticky=tk.W, padx=(10, 0), pady=7)
        ttk.Label(settings_card, text="只有选择“自定义列号”时才需要填写。", style="Hint.TLabel").grid(
            row=5, column=3, sticky=tk.W, padx=(10, 0), pady=7
        )

        ttk.Label(
            settings_card,
            text="示例：选择“在图片列后”时，会自动放在你当前选择的 Image Column 后面。",
            style="Hint.TLabel",
        ).grid(row=6, column=1, columnspan=3, sticky=tk.W, pady=(0, 4))
        ttk.Label(settings_card, textvariable=self.preview_effect_var, style="Effect.TLabel", wraplength=660).grid(
            row=7, column=1, columnspan=3, sticky=tk.W, pady=(0, 8)
        )

        ttk.Label(settings_card, text="Request Timeout (s)", style="Field.TLabel").grid(
            row=8, column=0, sticky=tk.W, pady=7
        )
        ttk.Entry(settings_card, textvariable=self.timeout_var).grid(row=8, column=1, sticky=tk.EW, pady=7)

        action_card = ttk.Frame(content, style="Card.TFrame", padding=14)
        action_card.grid(row=2, column=0, sticky=tk.EW, pady=(0, 8))
        action_card.columnconfigure(2, weight=1)

        self.run_button = ttk.Button(action_card, text="Generate Excel", style="Primary.TButton", command=self._run)
        self.run_button.grid(row=0, column=0, sticky=tk.W)
        ttk.Label(action_card, text="Status", style="StatusLabel.TLabel").grid(row=0, column=1, sticky=tk.W, padx=(16, 8))
        ttk.Label(action_card, textvariable=self.status_var, style="StatusValue.TLabel").grid(row=0, column=2, sticky=tk.W)
        self.progress = ttk.Progressbar(action_card, mode="indeterminate")
        self.progress.grid(row=1, column=0, columnspan=3, sticky=tk.EW, pady=(10, 0))

        log_card = ttk.LabelFrame(content, text="Run Log", style="Card.TLabelframe", padding=10)
        log_card.grid(row=3, column=0, sticky=tk.NSEW)
        log_card.columnconfigure(0, weight=1)
        log_card.rowconfigure(0, weight=1)

        self.log_text = tk.Text(
            log_card,
            wrap=tk.WORD,
            bg="#FBFCFF",
            fg=FG_MAIN,
            relief=tk.FLAT,
            font=("Consolas", 10),
            padx=12,
            pady=12,
            insertbackground=FG_MAIN,
        )
        self.log_text.grid(row=0, column=0, sticky=tk.NSEW)
        scrollbar = ttk.Scrollbar(log_card, orient=tk.VERTICAL, command=self.log_text.yview)
        scrollbar.grid(row=0, column=1, sticky=tk.NS)
        self.log_text.config(yscrollcommand=scrollbar.set)

        self._set_logs(
            [
                "[OK] UI ready.",
                "[OK] 先选择 CSV，然后点 Generate Excel。",
                "[OK] 也可以直接点 Load Demo CSV 快速验证。",
            ]
        )

    def _bind_live_updates(self) -> None:
        watched_vars = [
            self.image_column_var,
            self.max_images_var,
            self.preview_column_var,
            self.preview_position_mode_var,
            self.preview_position_custom_var,
        ]
        for variable in watched_vars:
            variable.trace_add("write", self._on_live_values_changed)

    def _on_live_values_changed(self, *_args: object) -> None:
        self._update_preview_effect()

    def _on_position_mode_change(self, _event: object | None = None) -> None:
        if self.preview_position_mode_var.get() == POSITION_CUSTOM:
            self.position_custom_entry.state(["!disabled"])
        else:
            self.position_custom_entry.state(["disabled"])
            self.preview_position_custom_var.set("")
        self._update_preview_effect()

    def _set_running_state(self, running: bool) -> None:
        if running:
            self.status_var.set("Processing...")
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
        self._update_preview_effect()

    def _parse_preview_position(self) -> int | None:
        return parse_preview_position(
            mode=self.preview_position_mode_var.get(),
            current_columns=self._current_columns,
            image_column=self.image_column_var.get().strip(),
            custom_value=self.preview_position_custom_var.get(),
        )

    def _update_preview_effect(self) -> None:
        try:
            max_images = max(1, int(self.max_images_var.get().strip() or "1"))
        except ValueError:
            max_images = 1

        preview_name = self.preview_column_var.get().strip() or "图片预览"
        try:
            preview_position = parse_preview_position(
                mode=self.preview_position_mode_var.get(),
                current_columns=self._current_columns,
                image_column=self.image_column_var.get().strip(),
                custom_value=self.preview_position_custom_var.get(),
            )
            preview_text = describe_preview_layout(
                current_columns=self._current_columns,
                image_column=self.image_column_var.get().strip(),
                preview_column_name=preview_name,
                max_images_per_row=max_images,
                preview_column_position=preview_position,
            )
        except ValueError as exc:
            preview_text = f"预计效果：{exc}"
        self.preview_effect_var.set(preview_text)

    def _run(self) -> None:
        self._set_running_state(True)
        self.root.update_idletasks()
        try:
            options = build_pipeline_options(
                input_csv=self.input_var.get().strip(),
                image_column=self.image_column_var.get().strip(),
                output_xlsx=self.output_var.get().strip(),
                image_height=int(self.image_height_var.get().strip()),
                max_images_per_row=int(self.max_images_var.get().strip()),
                preview_column_name=self.preview_column_var.get().strip() or "图片预览",
                preview_column_position=self._parse_preview_position(),
                timeout=float(self.timeout_var.get().strip()),
            )
            summary = run_embed_pipeline(options)
        except Exception as exc:
            self._set_logs([f"[ERROR] {exc}"])
            self.status_var.set("Failed")
            messagebox.showerror("Run Failed", str(exc))
            self._set_running_state(False)
            return

        self._set_logs(summary.logs)
        self.status_var.set("Completed")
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
